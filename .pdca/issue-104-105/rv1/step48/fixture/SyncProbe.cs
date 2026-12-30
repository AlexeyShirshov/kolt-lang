using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace InteropProbe
{
    /// <summary>
    /// Step 48 managed environment fixture (not the Kolt kernel path).
    /// Two exact declarations exist in this assembly:
    ///   - Adjust(int): int — the ONE declaration bound as the explicit
    ///     adapter by the Step 48 eligibility compiler (metadata blob
    ///     00010808). Returns value*3+1.
    ///   - Triple(int): int — a real CLR declaration with NO authorized
    ///     adapter. It exists so the rejected variant
    ///     (SyncProbe.Triple(seed) inside an @native region) is a
    ///     semantically well-formed managed call that must reach the
    ///     eligibility boundary and be rejected there; it is never
    ///     executed by any accepted Step 48 path.
    /// Neither method computes the kernels' final results; those are
    /// generated native code.
    /// </summary>
    public static class SyncProbe
    {
        private static int _adjustInvocations;
        private static int _tripleInvocations;

        [DllImport("libc", SetLastError = true)]
        private static extern int gettid();

        public static int AdjustInvocationCount
        {
            get { return Volatile.Read(ref _adjustInvocations); }
        }

        public static int TripleInvocationCount
        {
            get { return Volatile.Read(ref _tripleInvocations); }
        }

        public static int Adjust(int value)
        {
            int id = Interlocked.Increment(ref _adjustInvocations);
            int tid;
            try { tid = gettid(); } catch { tid = -1; }
            Console.WriteLine(
                $"FIXTURE_ADJUST_ENTER invocation={id} arg={value} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
            Console.Out.Flush();
            int result = value * 3 + 1;
            Console.WriteLine(
                $"FIXTURE_ADJUST_RETURN invocation={id} arg={value} result={result} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
            Console.Out.Flush();
            return result;
        }

        public static int Triple(int value)
        {
            int id = Interlocked.Increment(ref _tripleInvocations);
            int tid;
            try { tid = gettid(); } catch { tid = -1; }
            Console.WriteLine(
                $"FIXTURE_TRIPLE_ENTER invocation={id} arg={value} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
            Console.Out.Flush();
            int result = value * 10 + 9;
            Console.WriteLine(
                $"FIXTURE_TRIPLE_RETURN invocation={id} arg={value} result={result} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
            Console.Out.Flush();
            return result;
        }
    }
}
