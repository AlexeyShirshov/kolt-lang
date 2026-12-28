using System.Threading;
using System.Threading.Tasks;

namespace InteropProbe
{
    /// <summary>
    /// Step 27 pending-control copy of the Step 26 controllable-completion
    /// fixture (body identical to step26/fixture-pending/Reader.cs).
    /// Exact same declaration metadata (public static Task&lt;int&gt;
    /// ReadAsync(), no parameters, no generic parameters); the returned
    /// task stays pending until CompletePending is called. Used only as
    /// the explicit-unsupported control: the generated fast-path await
    /// must trap on the not-completed branch instead of waiting.
    /// </summary>
    public static class Reader
    {
        private static int _invocations;
        private static TaskCompletionSource<int> _pending;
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
            var tcs = new TaskCompletionSource<int>(
                TaskCreationOptions.RunContinuationsAsynchronously);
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

        /// <summary>Step 31 fixture control surface (not the Kolt path):
        /// faults the held pending task exactly once with the controlled
        /// fixture exception InvalidOperationException
        /// "kolt-step31-fixture-fault" (the host maps exactly this
        /// type+message pair to fault code 31031). TrySetException
        /// transitions the same task to Faulted; continuations run
        /// asynchronously (RunContinuationsAsynchronously TCS above).</summary>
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
    }
}
