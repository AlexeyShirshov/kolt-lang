using System;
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
    /// <summary>
    /// Step 63 inline diagnostic exception (fixture control surface only):
    /// an ordinary managed exception whose overridden Message getter,
    /// when actually read, prints DIAG_MESSAGE_GETTER_ATTEMPT and
    /// throws a second distinguishable ordinary exception
    /// (System.InvalidOperationException,
    /// "second-exception-from-Message-getter-step63-diag").
    /// The fixture itself never reads Message.
    /// </summary>
    public sealed class BadMessageException : Exception
    {
        public override string Message
        {
            get
            {
                Console.WriteLine(
                    "DIAG_MESSAGE_GETTER_ATTEMPT secondThrowType=System.InvalidOperationException " +
                    "secondThrowMessage=second-exception-from-Message-getter-step63-diag " +
                    $"thread={Thread.CurrentThread.ManagedThreadId}");
                Console.Out.Flush();
                throw new InvalidOperationException("second-exception-from-Message-getter-step63-diag");
            }
        }
    }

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

        /// <summary>Step 61 fixture control surface (not the Kolt path):
        /// faults the held pending task exactly once with
        /// BadMessageException, whose Message getter throws on read.
        /// TrySetException transitions the same task to Faulted.
        /// This TCS is created WITHOUT RunContinuationsAsynchronously, so a
        /// continuation registered with ExecuteSynchronously on the
        /// already-faulted task runs inline on the registering thread
        /// during ContinueWith. The host's
        /// protected fault-code extraction must observe the getter
        /// throwing without substituting the fault outcome.</summary>
        public static int FaultPendingBadMessage()
        {
            TaskCompletionSource<int> tcs = Volatile.Read(ref _pending);
            if (tcs == null)
            {
                return 0;
            }
            return tcs.TrySetException(new BadMessageException()) ? 1 : 0;
        }
    }
}
