using System.Threading;
using System.Threading.Tasks;

namespace InteropProbe
{
    /// <summary>
    /// Step 30 inline fixture: exact same declaration metadata as the
    /// accepted pending fixture (public static Task<int> ReadAsync(), no
    /// parameters, no generic parameters; verified by the metadata
    /// inspector), but the TaskCompletionSource is created WITHOUT
    /// RunContinuationsAsynchronously. A continuation registered with
    /// ExecuteSynchronously on a task that is already completed at
    /// registration time therefore runs inline on the registering thread
    /// during the ContinueWith call. The controlled gate
    /// CompletePending is invoked from inside the (still unreturned)
    /// registration callback by the step-30 host in inline mode, after
    /// the generated code observed the task pending at its is_completed
    /// query and selected the pending branch.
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
            var tcs = new TaskCompletionSource<int>();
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
    }
}
