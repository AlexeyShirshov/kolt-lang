// Step 46 loader/owner host (handwritten loader only, like Step 40 host):
// allocates the stable unmanaged buffer, fills the owner pattern, calls the
// GENERATED Kolt-derived managed callers/probes (LendGen.LendGenerated),
// snapshots the same buffer address after each scenario, reuses the storage
// after all lends close, then frees it. No access is attempted after free;
// after-scope denial probes run while the buffer is still allocated but the
// token is closed, so they never touch freed memory.
// No managed reference crosses the ABI: only the i64 buffer address and
// i32 token/len values. Stable unmanaged storage needs no pinning.
using System;
using System.Runtime.InteropServices;
using LendGen;

internal static class Program
{
    private const int Len = 8;
    private static readonly int[] Initial = { 10, 20, 30, 40, 50, 60, 70, 80 };
    private static IntPtr Buf;
    private static long Addr;

    private static void Check(bool cond, string label)
    {
        Console.WriteLine((cond ? "CHECK " : "FAIL ") + label + (cond ? " PASS" : " FAIL"));
        if (!cond) throw new InvalidOperationException(label);
    }

    private static int[] Snapshot(string label)
    {
        var vals = new int[Len];
        long sum = 0;
        for (int i = 0; i < Len; i++)
        {
            vals[i] = Marshal.ReadInt32(Buf, i * 4);
            sum += vals[i];
        }
        Console.WriteLine($"SNAPSHOT {label} addr=0x{Addr:X} values=[{string.Join(",", vals)}] sum={sum}");
        return vals;
    }

    private static bool Eq(int[] a, int[] b)
    {
        if (a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
        return true;
    }

    private static int[] Plus(int[] a, int d)
    {
        var r = new int[a.Length];
        for (int i = 0; i < a.Length; i++) r[i] = unchecked(a[i] + d);
        return r;
    }

    private static int Main(string[] args)
    {
        if (args.Length != 0)
        {
            Console.Error.WriteLine("usage: LendHost (no arguments)");
            return 2;
        }
        try
        {
            Console.WriteLine($"RUN pid={System.Diagnostics.Process.GetCurrentProcess().Id} tid={Environment.CurrentManagedThreadId}");
            Buf = Marshal.AllocHGlobal(Len * 4);
            Addr = Buf.ToInt64();
            Console.WriteLine($"OWNER_ALLOC addr=0x{Addr:X}");
            for (int i = 0; i < Len; i++) Marshal.WriteInt32(Buf, i * 4, Initial[i]);
            int[] init = Snapshot("init");

            // 105-LEND-1 shared path: generated lend(shared) caller reads, no change.
            int sharedSum = LendGenerated.sharedCaller(Addr, Len);
            Console.WriteLine($"RESULT shared_sum={sharedSum}");
            Check(sharedSum == 360, "shared_sum==360");
            int[] afterShared = Snapshot("shared_after");
            Check(Eq(afterShared, init), "shared_after==init");

            // Shared token held by owner: write through it must be denied by
            // generated-code guard check before any store; read still allowed.
            int tokS = LendGenerated.probeAcquireShared(Addr, Len);
            Console.WriteLine($"RESULT token_shared={tokS}");
            Check(tokS > 0, "shared_token>0");
            int wShared = LendGenerated.probeWrite(Addr, Len, tokS, 7);
            Console.WriteLine($"RESULT probe_write_shared_token={wShared}");
            Check(wShared == -12, "probe_write_shared_token==-12");
            int[] afterWriteDeny = Snapshot("write_deny_shared");
            Check(Eq(afterWriteDeny, init), "write_deny_shared==init");
            int rShared = LendGenerated.probeRead(Addr, Len, tokS);
            Console.WriteLine($"RESULT probe_read_shared_token={rShared}");
            Check(rShared == 360, "probe_read_shared_token==360");
            int acqMutDuringShared = LendGenerated.probeAcquireMutable(Addr, Len);
            Console.WriteLine($"RESULT acquire_mutable_during_shared={acqMutDuringShared}");
            Check(acqMutDuringShared == 0, "acquire_mutable_during_shared==0");
            int relS = LendGenerated.probeRelease(tokS);
            Console.WriteLine($"RESULT release_shared={relS}");
            Check(relS == 1, "release_shared==1");
            // Stale token probes (buffer still allocated, token closed).
            int wStale = LendGenerated.probeWrite(Addr, Len, tokS, 7);
            Console.WriteLine($"RESULT probe_write_stale_shared={wStale}");
            Check(wStale == -12, "probe_write_stale_shared==-12");
            int rStale = LendGenerated.probeRead(Addr, Len, tokS);
            Console.WriteLine($"RESULT probe_read_stale_shared={rStale}");
            Check(rStale == -11, "probe_read_stale_shared==-11");
            int[] afterStale = Snapshot("stale_shared_after");
            Check(Eq(afterStale, init), "stale_shared_after==init");

            // 105-LEND-2 exclusivity while a mutable token is held: both a
            // new shared acquire and a second mutable acquire are denied;
            // the held mutable token writes in place.
            int tokM = LendGenerated.probeAcquireMutable(Addr, Len);
            Console.WriteLine($"RESULT token_mutable={tokM}");
            Check(tokM > 0 && tokM != tokS, "mutable_token>0_and_fresh");
            int acqSharedDuringMutable = LendGenerated.probeAcquireShared(Addr, Len);
            Console.WriteLine($"RESULT acquire_shared_during_mutable={acqSharedDuringMutable}");
            Check(acqSharedDuringMutable == 0, "acquire_shared_during_mutable==0");
            int acqMutableDuringMutable = LendGenerated.probeAcquireMutable(Addr, Len);
            Console.WriteLine($"RESULT acquire_mutable_during_mutable={acqMutableDuringMutable}");
            Check(acqMutableDuringMutable == 0, "acquire_mutable_during_mutable==0");
            int wMut = LendGenerated.probeWrite(Addr, Len, tokM, 7);
            Console.WriteLine($"RESULT probe_write_mutable_token={wMut}");
            Check(wMut == 8, "probe_write_mutable_token==8");
            int[] afterMut = Snapshot("mutable_held_after");
            int[] expectPlus7 = Plus(Initial, 7);
            Check(Eq(afterMut, expectPlus7), "mutable_held_after==init+7");
            int relM = LendGenerated.probeRelease(tokM);
            Console.WriteLine($"RESULT release_mutable={relM}");
            Check(relM == 1, "release_mutable==1");
            int wStaleM = LendGenerated.probeWrite(Addr, Len, tokM, 7);
            Console.WriteLine($"RESULT probe_write_stale_mutable={wStaleM}");
            Check(wStaleM == -12, "probe_write_stale_mutable==-12");
            int[] afterStaleM = Snapshot("stale_mutable_after");
            Check(Eq(afterStaleM, expectPlus7), "stale_mutable_after==init+7");

            // Generated lend(mutable) caller path: +100 in place at same addr.
            int mutRet = LendGenerated.mutableCaller(Addr, Len, 100);
            Console.WriteLine($"RESULT mutable_caller={mutRet}");
            Check(mutRet == 8, "mutable_caller==8");
            int[] afterCaller = Snapshot("mutable_caller_after");
            int[] expectPlus107 = Plus(Initial, 107);
            Check(Eq(afterCaller, expectPlus107), "mutable_caller_after==init+107");
            int sharedSum2 = LendGenerated.sharedCaller(Addr, Len);
            Console.WriteLine($"RESULT shared_sum_after_mutable={sharedSum2}");
            Check(sharedSum2 == 1216, "shared_sum_after_mutable==1216");

            // 105-LEND-3 owner reuse after all scopes closed, then free.
            Marshal.WriteInt32(Buf, 0, unchecked((int)0xDEADBEEF));
            int elem0 = Marshal.ReadInt32(Buf, 0);
            Console.WriteLine($"OWNER_REUSE addr=0x{Addr:X} elem0=0x{(uint)elem0:X8}");
            Check((uint)elem0 == 0xDEADBEEFu, "owner_reuse_elem0_sentinel");
            int[] finalSnap = Snapshot("owner_final_before_free");
            Check(finalSnap[0] == elem0 && Eq(finalSnap[1..], expectPlus107[1..]), "owner_final_values");
            Marshal.FreeHGlobal(Buf);
            Console.WriteLine($"OWNER_FREED addr=0x{Addr:X}");
            Console.WriteLine("RUN_OK");
            return 0;
        }
        catch (Exception ex)
        {
            Console.WriteLine("RUN_FAIL " + ex.Message);
            return 1;
        }
    }
}
