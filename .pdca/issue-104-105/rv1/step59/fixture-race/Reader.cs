using System;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;

namespace InteropProbe
{
    /// <summary>
    /// Step 33 race fixture: same declaration metadata as the accepted
    /// fixtures (public static Task&lt;int&gt; ReadAsync(), no parameters,
    /// no generic parameters) so the resolved identity is unchanged.
    /// The returned task is backed by a TaskCompletionSource&lt;int&gt;
    /// (RunContinuationsAsynchronously) plus a CancellationTokenSource
    /// whose token callback transitions that same TCS. Two controlled
    /// race attempts then overlap AFTER the host has confirmed the
    /// generated coroutine yield acknowledgement:
    ///
    ///  - RaceCompletePending(value): the success attempt. It records
    ///    RACE_ATTEMPT_ENTER on its own OS thread, then (mode dependent)
    ///    blocks *inside* the attempt or waits for the cancellation
    ///    callback to be active, and only then calls TrySetResult.
    ///  - RaceCancelPending(): the cancellation attempt. It records
    ///    RACE_ATTEMPT_ENTER on a distinct OS thread and calls
    ///    CancellationTokenSource.Cancel(), whose registered callback
    ///    runs synchronously on that same thread.
    ///
    /// Deterministic overlap (no reliance on which thread the OS
    /// happens to schedule first after a barrier):
    ///  - mode RACE_SUCCESS (1): the cancellation callback signals
    ///    RACE_CANCEL_CALLBACK_ENTER and blocks inside Cancel() on a
    ///    gate BEFORE TrySetCanceled. The success thread waits for
    ///    that signal, so its TrySetResult executes while the cancel
    ///    attempt is active and blocked mid-transition; success wins,
    ///    then the gate is released and the callback's TrySetCanceled
    ///    returns false (no state change).
    ///  - mode RACE_CANCEL (2): the success thread records ENTER and
    ///    blocks inside its attempt on a gate BEFORE TrySetResult.
    ///    The cancel thread waits for the success ENTER signal, then
    ///    Cancel()'s callback TrySetCanceled wins while the success
    ///    attempt is active and blocked mid-attempt; only then is the
    ///    success gate released and its TrySetResult returns false.
    ///
    /// Both attempts therefore ENTER (and are concurrently active)
    /// before the winner's terminal transition returns, on distinct
    /// OS threads. The loser attempt began before the terminal state
    /// was fixed; it is not a call that begins after termination.
    /// TrySetResult/TrySetCanceled return false on an already-final
    /// task, so exactly one attempt wins and the other changes no
    /// state. Every race event carries a global Interlocked sequence
    /// number plus managed id and OS tid so attempt intervals can be
    /// checked from the trace: both ENTER seqs precede the winner's
    /// TRY_RETURN seq, and the loser's TRY_RETURN follows it.
    /// No fixture method here touches handles, tokens or frames.
    /// </summary>
    public static class Reader
    {
        public const int RaceModeNone = 0;
        public const int RaceModeSuccess = 1;
        public const int RaceModeCancel = 2;

        private static int _invocations;
        private static TaskCompletionSource<int> _pending;
        private static CancellationTokenSource _cancelSource;
        private static Task<int> _lastTask;

        private static int _raceSeq;
        private static int _raceMode;
        private static ManualResetEventSlim _successEntered;
        private static ManualResetEventSlim _cancelCallbackEntered;
        private static ManualResetEventSlim _cancelCallbackRelease;
        private static ManualResetEventSlim _successGateRelease;

        [DllImport("libc", SetLastError = true)]
        private static extern int gettid();

        private static int OsTid()
        {
            try { return gettid(); } catch { return -1; }
        }

        private static int NextSeq()
        {
            return Interlocked.Increment(ref _raceSeq);
        }

        private static void RaceLine(string tag, string who, int seq, string extra)
        {
            Console.WriteLine(
                $"{tag} who={who} seq={seq} taskId={LastInvocationId} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} {extra}".TrimEnd());
            Console.Out.Flush();
        }

        /// <summary>Fixture setup for one race run (called by the host
        /// before the generated coroutine creates the task): creates
        /// fresh gates for exactly this run's attempts.</summary>
        public static void ArmRace(int mode)
        {
            Volatile.Write(ref _raceMode, mode);
            Interlocked.Exchange(ref _raceSeq, 0);
            _successEntered = new ManualResetEventSlim(false);
            _cancelCallbackEntered = new ManualResetEventSlim(false);
            _cancelCallbackRelease = new ManualResetEventSlim(false);
            _successGateRelease = new ManualResetEventSlim(false);
            Console.WriteLine($"RACE_ARMED mode={mode} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()}");
            Console.Out.Flush();
        }

        public static int InvocationCount
        {
            get { return Volatile.Read(ref _invocations); }
        }

        public static int LastInvocationId
        {
            get { return Volatile.Read(ref _invocations); }
        }

        public static Task<int> LastTask
        {
            get { return Volatile.Read(ref _lastTask); }
        }

        public static bool LastTaskIsPending
        {
            get
            {
                Task<int> t = Volatile.Read(ref _lastTask);
                return t != null && !t.IsCompleted;
            }
        }

        public static Task<int> ReadAsync()
        {
            int id = Interlocked.Increment(ref _invocations);
            var cts = new CancellationTokenSource();
            var tcs = new TaskCompletionSource<int>(
                TaskCreationOptions.RunContinuationsAsynchronously);
            // Controlled cancellation: when the token source fires,
            // this callback is the terminal transition attempt of the
            // cancellation side. In success-intended race mode it
            // first signals that the cancel attempt is active inside
            // Cancel() and blocks on a gate BEFORE TrySetCanceled, so
            // the success attempt can win while this attempt is
            // concurrently active. In every other mode it transitions
            // the TCS immediately. CancellationToken callbacks run
            // synchronously inside CancellationTokenSource.Cancel(),
            // on the thread that called Cancel().
            cts.Token.Register(() =>
            {
                int mode = Volatile.Read(ref _raceMode);
                if (mode == RaceModeSuccess)
                {
                    int seqEnter = NextSeq();
                    RaceLine("RACE_CANCEL_CALLBACK_ENTER", "cancel", seqEnter, "gate=blocked_before_try");
                    _cancelCallbackEntered?.Set();
                    bool released = _cancelCallbackRelease != null
                        && _cancelCallbackRelease.Wait(TimeSpan.FromSeconds(15));
                    int seqTry = NextSeq();
                    RaceLine("RACE_CANCEL_TRY_ENTER", "cancel", seqTry, $"callbackReleased={released}");
                    bool ok = tcs.TrySetCanceled(cts.Token);
                    int seqRet = NextSeq();
                    RaceLine("RACE_CANCEL_TRY_RETURN", "cancel", seqRet, $"tryOk={ok} callbackReleased={released} taskStatus={tcs.Task.Status}");
                }
                else
                {
                    int seqTry = NextSeq();
                    RaceLine("RACE_CANCEL_TRY_ENTER", "cancel", seqTry, "gate=none");
                    bool ok = tcs.TrySetCanceled(cts.Token);
                    int seqRet = NextSeq();
                    RaceLine("RACE_CANCEL_TRY_RETURN", "cancel", seqRet, $"tryOk={ok} taskStatus={tcs.Task.Status}");
                }
            });
            Volatile.Write(ref _cancelSource, cts);
            Volatile.Write(ref _pending, tcs);
            Volatile.Write(ref _lastTask, tcs.Task);
            System.Diagnostics.Debug.Assert(id == LastInvocationId);
            return tcs.Task;
        }

        /// <summary>Retained sequential controls (step 32 surface):
        /// completes the held pending task exactly once.</summary>
        public static int CompletePending(int value)
        {
            TaskCompletionSource<int> tcs = Volatile.Read(ref _pending);
            if (tcs == null)
            {
                return 0;
            }
            return tcs.TrySetResult(value) ? 1 : 0;
        }

        /// <summary>Retained fault control surface.</summary>
        public static int FaultPending()
        {
            TaskCompletionSource<int> tcs = Volatile.Read(ref _pending);
            if (tcs == null)
            {
                return 0;
            }
            return tcs.TrySetException(
                new System.InvalidOperationException("kolt-step31-fixture-fault")) ? 1 : 0;
        }

        /// <summary>Retained sequential cancellation (step 32): cancels
        /// the token source; returns 1 only if the same task is then
        /// observed terminally Canceled.</summary>
        public static int RequestCancelPending()
        {
            CancellationTokenSource cts = Volatile.Read(ref _cancelSource);
            Task<int> t = Volatile.Read(ref _lastTask);
            if (cts == null || t == null)
            {
                return 0;
            }
            cts.Cancel();
            return t.IsCanceled ? 1 : 0;
        }

        /// <summary>Step 33 success-side race attempt. ENTER is
        /// recorded on the calling OS thread before any gate. In
        /// cancel-intended mode the attempt then blocks inside this
        /// method (success attempt active) until the cancel side has
        /// transitioned the task; in success-intended mode it waits
        /// until the cancel callback is active inside Cancel(), then
        /// TrySetResult wins. Returns 1 iff this attempt won.</summary>
        public static int RaceCompletePending(int value)
        {
            TaskCompletionSource<int> tcs = Volatile.Read(ref _pending);
            if (tcs == null)
            {
                return 0;
            }
            int mode = Volatile.Read(ref _raceMode);
            int seqEnter = NextSeq();
            RaceLine("RACE_ATTEMPT_ENTER", "success", seqEnter, $"mode={mode} value={value} taskStatus={tcs.Task.Status}");
            _successEntered?.Set();
            bool gateReleased;
            if (mode == RaceModeCancel)
            {
                gateReleased = _successGateRelease != null
                    && _successGateRelease.Wait(TimeSpan.FromSeconds(15));
                int seqGate = NextSeq();
                RaceLine("RACE_SUCCESS_GATE_RELEASED", "success", seqGate, $"gateReleased={gateReleased} taskStatus={tcs.Task.Status}");
            }
            else if (mode == RaceModeSuccess)
            {
                gateReleased = _cancelCallbackEntered != null
                    && _cancelCallbackEntered.Wait(TimeSpan.FromSeconds(15));
                int seqGate = NextSeq();
                RaceLine("RACE_SUCCESS_GATE_RELEASED", "success", seqGate, $"gateReleased={gateReleased} cancelCallbackEntered=True taskStatus={tcs.Task.Status}");
            }
            else
            {
                gateReleased = true;
            }
            int seqTry = NextSeq();
            RaceLine("RACE_SUCCESS_TRY_ENTER", "success", seqTry, $"gateReleased={gateReleased} taskStatus={tcs.Task.Status}");
            bool ok = tcs.TrySetResult(value);
            int seqRet = NextSeq();
            RaceLine("RACE_SUCCESS_TRY_RETURN", "success", seqRet, $"tryOk={ok} taskStatus={tcs.Task.Status}");
            if (mode == RaceModeSuccess)
            {
                // Success terminal transition has returned; release
                // the cancel callback blocked inside Cancel() so its
                // TrySetCanceled runs and returns false.
                _cancelCallbackRelease?.Set();
            }
            int seqDone = NextSeq();
            RaceLine("RACE_ATTEMPT_RETURN", "success", seqDone, $"ret={(ok ? 1 : 0)} tryOk={ok} taskStatus={tcs.Task.Status}");
            return ok ? 1 : 0;
        }

        /// <summary>Step 33 cancel-side race attempt. ENTER is recorded
        /// on the calling OS thread, the attempt waits until the
        /// success attempt has ENTERED (so both attempts are active
        /// before either terminal transition), then calls Cancel().
        /// In cancel-intended mode the callback transitions the task
        /// while the success attempt is blocked; only afterwards is
        /// the success gate released. Returns 1 iff the task is
        /// observed terminally Canceled when Cancel() returns (the
        /// callback runs synchronously inside Cancel()).</summary>
        public static int RaceCancelPending()
        {
            CancellationTokenSource cts = Volatile.Read(ref _cancelSource);
            Task<int> t = Volatile.Read(ref _lastTask);
            if (cts == null || t == null)
            {
                return 0;
            }
            int mode = Volatile.Read(ref _raceMode);
            int seqEnter = NextSeq();
            RaceLine("RACE_ATTEMPT_ENTER", "cancel", seqEnter, $"mode={mode} taskStatus={t.Status}");
            bool successEntered = _successEntered != null
                && _successEntered.Wait(TimeSpan.FromSeconds(15));
            int seqGate = NextSeq();
            RaceLine("RACE_CANCEL_GATE_RELEASED", "cancel", seqGate, $"successEntered={successEntered} taskStatus={t.Status}");
            cts.Cancel();
            int seqAfterCancel = NextSeq();
            RaceLine("RACE_CANCEL_AFTER_CANCEL", "cancel", seqAfterCancel, $"taskStatus={t.Status} isCanceled={t.IsCanceled}");
            if (mode == RaceModeCancel)
            {
                // Cancel terminal transition has returned on this
                // thread; release the success attempt blocked inside
                // RaceCompletePending so its TrySetResult runs and
                // returns false.
                _successGateRelease?.Set();
            }
            int ret = t.IsCanceled ? 1 : 0;
            int seqDone = NextSeq();
            RaceLine("RACE_ATTEMPT_RETURN", "cancel", seqDone, $"ret={ret} taskStatus={t.Status}");
            return ret;
        }
    }
}
