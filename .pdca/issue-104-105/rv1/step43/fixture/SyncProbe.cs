using System;
using System.Threading;

namespace InteropProbe
{
    /// <summary>
    /// Step 43 quiet managed environment fixture (copy of the accepted
    /// Step 40 fixture computation with Console removed, so repeated
    /// measured calls carry no IO/allocation in the callback body; the
    /// entry timestamp is taken by the host callback delegate before
    /// this call). The exact declaration bound by the isolated compiler
    /// metadata descriptor, InteropProbe.SyncProbe.Adjust(int): int.
    /// Returns value*3+1; does NOT compute the kernel final result
    /// (mid*2+5 is native code).
    /// </summary>
    public static class SyncProbe
    {
        private static int _invocations;

        public static int InvocationCount
        {
            get { return Volatile.Read(ref _invocations); }
        }

        public static int Adjust(int value)
        {
            Interlocked.Increment(ref _invocations);
            return value * 3 + 1;
        }
    }
}
