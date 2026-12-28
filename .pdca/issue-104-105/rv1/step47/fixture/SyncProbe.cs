using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace InteropProbe
{
    /// <summary>
    /// Step 47 managed environment fixture (not the Kolt kernel path):
    /// the exact declaration bound by the isolated compiler metadata
    /// descriptor, InteropProbe.SyncProbe.Adjust(int): int. For every
    /// argument except FaultSeed it returns value*3+1 as in Step 40 (it
    /// does NOT compute the kernel's final result mid*2+5, which is
    /// generated native code). For FaultSeed (13) the body prints
    /// FIXTURE_ADJUST_THROW and actually throws a controlled
    /// InvalidOperationException; containment is the generated
    /// CallbackAdapter's job, not this fixture's.
    /// </summary>
    public static class SyncProbe
    {
        public const int FaultSeed = 13;
        public const string FaultMessage = "controlled-fault-step47";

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
            if (value == FaultSeed)
            {
                Console.WriteLine(
                    $"FIXTURE_ADJUST_THROW invocation={id} arg={value} " +
                    $"exceptionType={typeof(InvalidOperationException).FullName} " +
                    $"exceptionMessage={FaultMessage} " +
                    $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
                Console.Out.Flush();
                throw new InvalidOperationException(FaultMessage);
            }
            int result = value * 3 + 1;
            Console.WriteLine(
                $"FIXTURE_ADJUST_RETURN invocation={id} arg={value} result={result} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
            Console.Out.Flush();
            return result;
        }
    }
}
