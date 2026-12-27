using System.Threading;
using System.Threading.Tasks;

namespace InteropProbe
{
    /// <summary>
    /// Step 37 multi-operation fixture: same declaration metadata as
    /// every accepted fixture (public static Task&lt;int&gt; ReadAsync(),
    /// no parameters, no generic parameters) so the resolved identity
    /// is unchanged. Each ReadAsync() call returns a DISTINCT pending
    /// Task&lt;int&gt; backed by its own TaskCompletionSource&lt;int&gt;
    /// (RunContinuationsAsynchronously), held in invocation order:
    /// first call -> slot 0, second call -> slot 1. The host completes
    /// each slot exactly once with a distinguishable value
    /// (CompleteSlot) so a swapped delivery is observable. Legacy
    /// single-slot control surface (CompletePending / FaultPending /
    /// RequestCancelPending) retained for compilation compatibility
    /// of the shared host source; the multi host uses only
    /// CompleteSlot.
    /// </summary>
    public static class Reader
    {
        private static int _invocations;
        private static TaskCompletionSource<int> _pending;
        private static CancellationTokenSource _cancelSource;
        private static Task<int> _lastTask;
        private static readonly TaskCompletionSource<int>[] _slots = new TaskCompletionSource<int>[2];
        private static readonly Task<int>[] _slotTasks = new Task<int>[2];
        private static readonly CancellationTokenSource[] _slotCancel = new CancellationTokenSource[2];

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

        public static Task<int> TaskAt(int slot)
        {
            return Volatile.Read(ref _slotTasks[slot]);
        }

        public static int SlotPendingCount
        {
            get
            {
                int n = 0;
                for (int i = 0; i < _slotTasks.Length; i++)
                {
                    Task<int> t = Volatile.Read(ref _slotTasks[i]);
                    if (t != null && !t.IsCompleted)
                    {
                        n++;
                    }
                }
                return n;
            }
        }

        public static Task<int> ReadAsync()
        {
            int id = Interlocked.Increment(ref _invocations);
            int slot = id - 1;
            var cts = new CancellationTokenSource();
            var tcs = new TaskCompletionSource<int>(
                TaskCreationOptions.RunContinuationsAsynchronously);
            cts.Token.Register(() => tcs.TrySetCanceled(cts.Token));
            if (slot >= 0 && slot < _slots.Length)
            {
                Volatile.Write(ref _slotCancel[slot], cts);
                Volatile.Write(ref _slots[slot], tcs);
                Volatile.Write(ref _slotTasks[slot], tcs.Task);
            }
            Volatile.Write(ref _cancelSource, cts);
            Volatile.Write(ref _pending, tcs);
            Volatile.Write(ref _lastTask, tcs.Task);
            System.Diagnostics.Debug.Assert(id == LastInvocationId);
            return tcs.Task;
        }

        /// <summary>Fixture control surface (not the Kolt path):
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

        /// <summary>Step 37 control surface (not the Kolt path):
        /// completes the task held in the given invocation slot
        /// exactly once with the given distinguishable value.</summary>
        public static int CompleteSlot(int slot, int value)
        {
            if (slot < 0 || slot >= _slots.Length)
            {
                return 0;
            }
            TaskCompletionSource<int> tcs = Volatile.Read(ref _slots[slot]);
            if (tcs == null)
            {
                return 0;
            }
            return tcs.TrySetResult(value) ? 1 : 0;
        }

        /// <summary>Retained fault control surface (not the Kolt
        /// path): faults the held pending task exactly once.</summary>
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

        /// <summary>Retained cancellation control surface (not the
        /// Kolt path): requests cancellation of the held pending
        /// task; returns 1 only when observed terminally Canceled.</summary>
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
    }
}
