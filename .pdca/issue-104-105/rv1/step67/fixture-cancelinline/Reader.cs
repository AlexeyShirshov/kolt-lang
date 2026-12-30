using System.Threading;
using System.Threading.Tasks;

namespace InteropProbe
{
    /// <summary>
    /// Step 67 inline cancellation fixture (derived from the accepted step 32/66 fixture): same declaration metadata as the
    /// accepted pending fixture (public static Task&lt;int&gt; ReadAsync(),
    /// no parameters, no generic parameters) so the resolved identity
    /// is unchanged. The returned task is backed by a
    /// TaskCompletionSource&lt;int&gt; created WITHOUT
    /// RunContinuationsAsynchronously (step 67 inline ordering: an
    /// ExecuteSynchronously continuation registered on the already-
    /// canceled task runs inline on the registering thread during
    /// ContinueWith) plus a CancellationTokenSource whose token is
    /// registered to
    /// transition that same TCS to Canceled (TrySetCanceled(token)).
    /// The task stays pending until one control surface completes it:
    /// CompletePending (success regression), FaultPending (retained
    /// fault regression), or RequestCancelPending (cancellation).
    /// </summary>
    public static class Reader
    {
        private static int _invocations;
        private static TaskCompletionSource<int> _pending;
        private static CancellationTokenSource _cancelSource;
        private static Task<int> _lastTask;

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
            var tcs = new TaskCompletionSource<int>();
            // Controlled cancellation: when the token source fires,
            // this callback transitions the SAME TCS (and therefore
            // the task returned here) to the terminal Canceled state
            // with that token stored. CancellationToken callbacks run
            // synchronously inside CancellationTokenSource.Cancel(),
            // so by the time RequestCancelPending returns the task
            // observes Status=Canceled; with no continuation registered
            // yet (the host registration callback cancels BEFORE
            // ContinueWith), the ExecuteSynchronously continuation
            // registered immediately afterwards runs inline on this
            // same thread during the registration call.
            cts.Token.Register(() => tcs.TrySetCanceled(cts.Token));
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

        /// <summary>Retained fault control surface (not the Kolt
        /// path): faults the held pending task exactly once with the
        /// controlled fixture exception (the host maps this exact
        /// type+message pair to fault code 31031, as in step 31).</summary>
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

        /// <summary>Step 32 fixture control surface (not the Kolt
        /// path): REQUESTS cancellation of the held pending task by
        /// cancelling its CancellationTokenSource. The request alone
        /// is not the credited outcome: this method returns 1 only
        /// when the same task is observed terminally Canceled
        /// (IsCanceled) after Cancel() returns -- the token callback
        /// above runs synchronously inside Cancel() and transitions
        /// the TCS to Canceled. It performs no handle/token/frame
        /// cleanup; releasing resources is exclusively the generated
        /// resume segment's job after the continuation claims it.</summary>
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
