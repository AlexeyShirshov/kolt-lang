using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace DiagProbe
{
    /// <summary>
    /// Step 58 evidence-round1 diagnostic fixture (evidence-only; NOT part of
    /// the frozen candidate). Adjust mirrors the candidate fixture shape
    /// (value*3+1 unchecked wrap) except seed 41, where the body prints
    /// DIAG_FIXTURE_THROW and actually throws BadMessageException -- an
    /// ordinary managed exception whose overridden Message getter, when
    /// read, prints DIAG_MESSAGE_GETTER_ATTEMPT and throws a second
    /// distinguishable ordinary exception
    /// (System.InvalidOperationException, message
    /// "second-exception-from-Message-getter-step58-diag").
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
                    "secondThrowMessage=second-exception-from-Message-getter-step58-diag");
                Console.Out.Flush();
                throw new InvalidOperationException("second-exception-from-Message-getter-step58-diag");
            }
        }
    }

    public static class BadMessageAdjust
    {
        public const int BadMessageSeed = 41;

        private static int _adjustInvocations;

        [DllImport("libc", SetLastError = true)]
        private static extern int gettid();

        public static int AdjustInvocationCount
        {
            get { return Volatile.Read(ref _adjustInvocations); }
        }

        public static int Adjust(int value)
        {
            int id = Interlocked.Increment(ref _adjustInvocations);
            int tid;
            try { tid = gettid(); } catch { tid = -1; }
            Console.WriteLine(
                $"DIAG_FIXTURE_ENTER invocation={id} arg={value} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
            Console.Out.Flush();
            if (value == BadMessageSeed)
            {
                Console.WriteLine(
                    $"DIAG_FIXTURE_THROW invocation={id} arg={value} " +
                    $"exceptionType={typeof(BadMessageException).FullName} " +
                    $"note=Message-getter-throws-on-read thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
                Console.Out.Flush();
                throw new BadMessageException();
            }
            int result = value * 3 + 1;
            Console.WriteLine(
                $"DIAG_FIXTURE_RETURN invocation={id} arg={value} result={result} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
            Console.Out.Flush();
            return result;
        }
    }
}
