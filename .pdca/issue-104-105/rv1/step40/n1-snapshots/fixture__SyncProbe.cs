using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace InteropProbe
{
    /// <summary>
    /// Step 40 managed environment fixture (not the Kolt kernel path):
    /// the exact declaration bound by the isolated compiler metadata
    /// descriptor, InteropProbe.SyncProbe.Adjust(int): int. It is the
    /// managed operation that the sample's admissible native region
    /// cannot perform directly; the native kernel reaches it only
    /// through the explicit adapter (host callback registered with the
    /// generated transition stub). It returns value*3+1 and does NOT
    /// compute the kernel's final result (mid*2+5 is native code).
    /// </summary>
    public static class SyncProbe
    {
        private static int _invocations;

        [DllImport("libc", SetLastError = true)]
        private static extern int gettid();

        public static int InvocationCount
        {
            get { return Volatile.Read(ref _invocations); }
        }

        public static int Adjust(int value)
        {
            int id = Interlocked.Increment(ref _invocations);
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
    }
}
