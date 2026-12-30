using System.Threading;
using System.Threading.Tasks;

namespace InteropProbe
{
    /// <summary>
    /// Step 27 already-completed successor of the Step 24 fixture.
    /// Exact same declaration metadata as Step 24 (public static
    /// Task&lt;int&gt; ReadAsync(), no parameters, no generic parameters;
    /// verified by the metadata inspector), but with invocation tracking
    /// (count, last task identity) of the kind the Step 26 pending fixture
    /// introduced, so a run can prove the task extracted in native code is
    /// the very task this fixture returned. The body returns
    /// Task.FromResult(35): already successfully completed at return.
    /// The Step 24 artifact itself is preserved unchanged.
    /// </summary>
    public static class Reader
    {
        private static int _invocations;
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

        public static bool LastTaskIsCompleted
        {
            get
            {
                Task<int> t = Volatile.Read(ref _lastTask);
                return t != null && t.IsCompleted;
            }
        }

        public static Task<int> ReadAsync()
        {
            int id = Interlocked.Increment(ref _invocations);
            Task<int> task = Task.FromResult(35);
            Volatile.Write(ref _lastTask, task);
            System.Diagnostics.Debug.Assert(id == LastInvocationId);
            return task;
        }
    }
}
