using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace InteropProbe
{
    /// <summary>
    /// Step 58 managed environment fixture (successor of the Step 57 fixture; not the Kolt kernel path).
    /// Two exact declarations exist in this assembly:
    ///   - Adjust(int): int — the ONE declaration bound as the explicit
    ///     adapter (metadata blob 00010808). Returns value*3+1 (unchecked
    ///     wrap, as in Steps 40/47/49/52/57), except for two fault seeds where
    ///     the body prints FIXTURE_ADJUST_THROW and actually throws a
    ///     controlled ordinary application exception: FormatFaultSeed (29)
    ///     throws FormatException, InvalidOperationFaultSeed (30) throws
    ///     InvalidOperationException -- both on the SAME build. The generated
    ///     adapter has ONE common handler (catch System.Exception) and
    ///     converts either escape to fault outcome 1 on the separate outcome
    ///     channel before returning through the C ABI, without matching
    ///     either fixture type name. The wrap is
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
        public const int FormatFaultSeed = 29;
        public const string FormatFaultMessage = "controlled-unified-fault-step58-format";
        public const int InvalidOperationFaultSeed = 30;
        public const string InvalidOperationFaultMessage = "controlled-unified-fault-step58-invalidoperation";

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
            if (value == FormatFaultSeed)
            {
                Console.WriteLine(
                    $"FIXTURE_ADJUST_THROW invocation={id} arg={value} " +
                    $"exceptionType={typeof(FormatException).FullName} " +
                    $"exceptionMessage={FormatFaultMessage} " +
                    $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
                Console.Out.Flush();
                throw new FormatException(FormatFaultMessage);
            }
            if (value == InvalidOperationFaultSeed)
            {
                Console.WriteLine(
                    $"FIXTURE_ADJUST_THROW invocation={id} arg={value} " +
                    $"exceptionType={typeof(InvalidOperationException).FullName} " +
                    $"exceptionMessage={InvalidOperationFaultMessage} " +
                    $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
                Console.Out.Flush();
                throw new InvalidOperationException(InvalidOperationFaultMessage);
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
