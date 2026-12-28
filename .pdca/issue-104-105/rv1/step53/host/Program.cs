// Step 53 loader/owner host (handwritten loader only, like Step 46/50/51 hosts):
// allocates one stable unmanaged buffer, fills owner patterns, and invokes
// the ORDINARY generated @lend(shared)/@lend(mutable) callers
// (LendGen.LendGenerated.sharedCaller / mutableCaller with the Step 53
// outcome channel: return value is the Int payload, `out int outcome` is
// 0=success / 1=acquire-denied, assigned on every path; the payload is
// meaningful only on success and is the dummy 0 on refusal).
// The host holds a conflicting borrow only to keep that scope live
// (probeAcquireMutable for the shared-denied control, probeAcquireShared
// for the mutable-denied control); each conflicting acquire comes from
// inside the ordinary generated caller. Successful -21 payloads are
// delivered as data with outcome=0 on both callers in this step (shared
// sum of pattern B; mutable element 0 after in-place update), while the
// denied controls on the same callers deliver outcome=1 before any kernel
// entry. Liveness of each held borrow after a refusal is shown with the
// same held token (zero-delta mutable probe write / shared probe read).
// No managed reference crosses the ABI: only the i64 buffer address and
// i32 token/len/delta values. Stable unmanaged storage needs no pinning.
using System;
using System.Runtime.InteropServices;
using LendGen;

internal static class Program
{
    private const int Len = 8;
    private static readonly int[] Initial = { 10, 20, 30, 40, 50, 60, 70, 80 };
    private static readonly int[] PatternM21 = { -21, 0, 0, 0, 0, 0, 0, 0 };
    private static readonly int[] ExpectMinus31 = { -21, -11, -1, 9, 19, 29, 39, 49 };
    private static readonly int[] ExpectPlus5 = { 15, 25, 35, 45, 55, 65, 75, 85 };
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

    private static int[] Fill(int[] vals, string label)
    {
        for (int i = 0; i < Len; i++) Marshal.WriteInt32(Buf, i * 4, vals[i]);
        return Snapshot(label);
    }

    private static bool Eq(int[] a, int[] b)
    {
        if (a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
        return true;
    }

    private static int Main(string[] args)
    {
        if (args.Length != 0)
        {
            Console.Error.WriteLine("usage: LendOutcomeHost (no arguments)");
            return 2;
        }
        try
        {
            Console.WriteLine($"RUN pid={System.Diagnostics.Process.GetCurrentProcess().Id} tid={Environment.CurrentManagedThreadId}");
            Buf = Marshal.AllocHGlobal(Len * 4);
            Addr = Buf.ToInt64();
            Console.WriteLine($"OWNER_ALLOC addr=0x{Addr:X}");
            int[] init = Fill(Initial, "init");
            Check(Eq(init, Initial), "init_pattern");

            // ---- sharedCaller denied under a held mutable borrow ----
            int tokM = LendGenerated.probeAcquireMutable(Addr, Len);
            Console.WriteLine($"MUTABLE_SCOPE_HELD addr=0x{Addr:X} token={tokM}");
            Console.WriteLine($"RESULT token_mutable_held={tokM}");
            Check(tokM > 0, "mutable_token_held>0");
            int[] heldSnap = Snapshot("mutable_held_before_denied");
            Check(Eq(heldSnap, init), "mutable_held_before_denied==init");

            int deniedPayloadS = LendGenerated.sharedCaller(Addr, Len, out int ocS1);
            Console.WriteLine($"RESULT shared_caller_denied outcome={ocS1} payload={deniedPayloadS}");
            Check(ocS1 == 1 && deniedPayloadS == 0, "shared_denied_outcome1_payload0");
            int[] afterDenied = Snapshot("after_denied_attempt");
            Check(Eq(afterDenied, init), "after_denied_attempt==init");

            // Held mutable borrow survives: zero-delta write on same token
            // still succeeds (returns updated element 0) and changes nothing.
            int stillMutable = LendGenerated.probeWrite(Addr, Len, tokM, 0);
            Console.WriteLine($"RESULT mutable_write0_after_denied={stillMutable}");
            Check(stillMutable == 10, "mutable_write0_after_denied==10");
            int[] afterWrite0 = Snapshot("after_mutable_write0_after_denied");
            Check(Eq(afterWrite0, init), "after_mutable_write0_after_denied==init");

            int relM = LendGenerated.probeRelease(tokM);
            Console.WriteLine($"MUTABLE_SCOPE_CLOSED addr=0x{Addr:X} token={tokM} released={relM}");
            Console.WriteLine($"RESULT release_mutable={relM}");
            Check(relM == 1, "release_mutable==1");

            // ---- ordinary shared success (payload 360, outcome 0) ----
            int shared360 = LendGenerated.sharedCaller(Addr, Len, out int ocS2);
            Console.WriteLine($"RESULT shared_caller_after_close outcome={ocS2} payload={shared360}");
            Check(ocS2 == 0 && shared360 == 360, "shared_caller_after_close_outcome0_payload360");
            int[] afterCaller = Snapshot("shared_caller_after");
            Check(Eq(afterCaller, init), "shared_caller_after==init");

            // ---- shared success delivering computed -21 as data ----
            int[] refillB = Fill(PatternM21, "refill_m21_before");
            Check(Eq(refillB, PatternM21), "refill_m21_before==B");
            int sharedM21 = LendGenerated.sharedCaller(Addr, Len, out int ocS3);
            Console.WriteLine($"RESULT shared_success_m21 outcome={ocS3} payload={sharedM21}");
            Check(ocS3 == 0 && sharedM21 == -21, "shared_success_m21_outcome0_payload-21");
            int[] afterM21 = Snapshot("shared_m21_after");
            Check(Eq(afterM21, PatternM21), "shared_m21_after==B");

            // ---- mutableCaller denied under a held shared borrow ----
            int tokS = LendGenerated.probeAcquireShared(Addr, Len);
            Console.WriteLine($"SHARED_SCOPE_HELD addr=0x{Addr:X} token={tokS}");
            Console.WriteLine($"RESULT token_shared_held={tokS}");
            Check(tokS > 0, "shared_token_held>0");
            int[] heldSnapS = Snapshot("shared_held_before_denied");
            Check(Eq(heldSnapS, PatternM21), "shared_held_before_denied==B");

            int deniedPayloadM = LendGenerated.mutableCaller(Addr, Len, 100, out int ocM1);
            Console.WriteLine($"RESULT mutable_caller_denied outcome={ocM1} payload={deniedPayloadM}");
            Check(ocM1 == 1 && deniedPayloadM == 0, "mutable_denied_outcome1_payload0");
            int[] afterDeniedM = Snapshot("after_mutable_denied");
            Check(Eq(afterDeniedM, PatternM21), "after_mutable_denied==B");

            // Held shared borrow survives: same token still reads pattern B.
            int stillShared = LendGenerated.probeRead(Addr, Len, tokS);
            Console.WriteLine($"RESULT shared_read_after_denied={stillShared}");
            Check(stillShared == -21, "shared_read_after_denied==-21");
            int[] afterSharedRead = Snapshot("after_shared_read_after_denied");
            Check(Eq(afterSharedRead, PatternM21), "after_shared_read_after_denied==B");

            int relS = LendGenerated.probeRelease(tokS);
            Console.WriteLine($"SHARED_SCOPE_CLOSED addr=0x{Addr:X} token={tokS} released={relS}");
            Console.WriteLine($"RESULT release_shared={relS}");
            Check(relS == 1, "release_shared==1");

            // ---- mutable success delivering computed -21 as data ----
            int[] refillA = Fill(Initial, "refill_mutable_before");
            Check(Eq(refillA, Initial), "refill_mutable_before==A");
            int mutM21 = LendGenerated.mutableCaller(Addr, Len, -31, out int ocM2);
            Console.WriteLine($"RESULT mutable_success_m21 outcome={ocM2} payload={mutM21}");
            Check(ocM2 == 0 && mutM21 == -21, "mutable_success_m21_outcome0_payload-21");
            int[] afterMutM21 = Snapshot("mutable_m21_after");
            Check(Eq(afterMutM21, ExpectMinus31), "mutable_m21_after==A-31");

            // ---- ordinary mutable success (payload 15, outcome 0) ----
            int[] refillA2 = Fill(Initial, "refill_mutable_ordinary_before");
            Check(Eq(refillA2, Initial), "refill_mutable_ordinary_before==A");
            int mutOrd = LendGenerated.mutableCaller(Addr, Len, 5, out int ocM3);
            Console.WriteLine($"RESULT mutable_caller_after_close outcome={ocM3} payload={mutOrd}");
            Check(ocM3 == 0 && mutOrd == 15, "mutable_after_close_outcome0_payload15");
            int[] afterMutOrd = Snapshot("mutable_caller_after");
            Check(Eq(afterMutOrd, ExpectPlus5), "mutable_caller_after==A+5");

            // Owner reuse after all scopes closed, then free (last event).
            Marshal.WriteInt32(Buf, 0, unchecked((int)0xDEADBEEF));
            int elem0 = Marshal.ReadInt32(Buf, 0);
            Console.WriteLine($"OWNER_REUSE addr=0x{Addr:X} elem0=0x{(uint)elem0:X8}");
            Check((uint)elem0 == 0xDEADBEEFu, "owner_reuse_elem0_sentinel");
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
