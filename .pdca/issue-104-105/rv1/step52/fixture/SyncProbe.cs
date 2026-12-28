using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace InteropProbe
{
    /// <summary>
    /// Step 52 managed environment fixture (not the Kolt kernel path).
    /// Two exact declarations exist in this assembly:
    ///   - Adjust(int): int — the ONE declaration bound as the explicit
    ///     adapter (metadata blob 00010808). Returns value*3+1 (unchecked
    ///     wrap, as in Steps 40/47/49), except for FaultSeed (13) where
    ///     the body prints FIXTURE_ADJUST_THROW and actually throws a
    ///     controlled InvalidOperationException (the generated adapter
    ///     catches it and reports the fault outcome code). The wrap is
    ///     load-bearing for Step 52: seed -2147483648 yields payload
    ///     -2147483647 and seed -715827883 yields payload -2147483648,
    ///     the two former payload-sentinel values, now exercised as
    ///     ordinary successful data. In the missing-callback scenario
    ///     this body must never execute (invocation count 0).
    ///   - Triple(int): int — a real CLR declaration with NO authorized
    ///     adapter, existing so the rejected eligibility variant is a
    ///     semantically well-formed managed call; never executed here.
    /// Neither method computes the kernel's final result mid*2+5;
    /// that is generated native code.
    /// </summary>
    public static class SyncProbe
    {
        public const int FaultSeed = 13;
        public const string FaultMessage = "controlled-fault-step52";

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
