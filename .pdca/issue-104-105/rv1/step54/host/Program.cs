// Step 54 loader/owner host (handwritten loader only, like Step 46/50/51/53 hosts):
// allocates one stable unmanaged main buffer plus one distinct other buffer,
// fills owner patterns, and invokes the ORDINARY generated @lend callers
// (LendGen.LendGenerated.sharedCaller / mutableCaller with the Step 53 outcome
// channel extended in Step 54: return value is the Int payload, `out int outcome`
// is 0=success / 1=acquire-denied / 2=read-denied / 3=write-denied, assigned on
// every path; the payload is meaningful only on success and is the dummy 0 on
// any refusal). The host holds a conflicting borrow only to keep that scope live
// (probeAcquireMutable for the shared-denied control, probeAcquireShared for the
// mutable-denied control); each conflicting acquire comes from inside the
// ordinary generated caller. Successful -21 payloads are delivered as data with
// outcome=0 on both callers (shared sum of pattern B; mutable element 0 after
// in-place update). Step 54 adds, on the same ordinary callers and through two
// further ordinary generated callers: successful -11 as data (shared sum) and
// successful -12 as data (mutable element 0) with outcome=0; a read-guard
// refusal after a successful shared acquire (readGuardCaller reads the other
// buffer under a token acquired for the main buffer -> guard buf-mismatch
// before any read, outcome=2); and a write-guard refusal after a successful
// shared acquire (writeGuardCaller attempts an in-place write under a shared
// token -> guard shared-token before any write, outcome=3). The kernel-internal
// -11/-12 codes returned on those guard refusals are thus the same numbers as
// the successful data values, distinguished solely by the separate outcome
// channels. Every acquired token is released exactly once (generated finally
// for ordinary callers, host probeRelease for held controls); denied accesses
// are not performed (snapshots of both buffers unchanged across refusals).
// Liveness of each held borrow after an acquire refusal is shown with the same
// held token (zero-delta mutable probe write / shared probe read).
// No managed reference crosses the ABI: only i64 buffer addresses and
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
    private static readonly int[] PatternM11 = { -11, 0, 0, 0, 0, 0, 0, 0 };
    private static readonly int[] PatternM12Src = { -17, 0, 0, 0, 0, 0, 0, 0 };
    private static readonly int[] ExpectM12 = { -12, 5, 5, 5, 5, 5, 5, 5 };
    private static readonly int[] OtherPattern = { 99, 98, 97, 96, 95, 94, 93, 92 };
    private static IntPtr Buf;
    private static IntPtr OtherBuf;
    private static long Addr;
    private static long OtherAddr;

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

    private static int[] SnapshotOther(string label)
    {
        var vals = new int[Len];
        long sum = 0;
        for (int i = 0; i < Len; i++)
        {
            vals[i] = Marshal.ReadInt32(OtherBuf, i * 4);
            sum += vals[i];
        }
        Console.WriteLine($"OTHER_SNAPSHOT {label} addr=0x{OtherAddr:X} values=[{string.Join(",", vals)}] sum={sum}");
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
            Console.Error.WriteLine("usage: LendGuardHost (no arguments)");
            return 2;
        }
        try
        {
            Console.WriteLine($"RUN pid={System.Diagnostics.Process.GetCurrentProcess().Id} tid={Environment.CurrentManagedThreadId}");
            Buf = Marshal.AllocHGlobal(Len * 4);
            Addr = Buf.ToInt64();
            Console.WriteLine($"OWNER_ALLOC addr=0x{Addr:X}");
            OtherBuf = Marshal.AllocHGlobal(Len * 4);
            OtherAddr = OtherBuf.ToInt64();
            Console.WriteLine($"OTHER_ALLOC addr=0x{OtherAddr:X}");
            for (int i = 0; i < Len; i++) Marshal.WriteInt32(OtherBuf, i * 4, OtherPattern[i]);
            int[] otherInit = SnapshotOther("init");
            Check(Eq(otherInit, OtherPattern) && OtherAddr != Addr, "other_init_pattern_distinct_addr");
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

            // ---- Step 54: successful -11 as data through ordinary sharedCaller ----
            int[] refillC11 = Fill(PatternM11, "refill_m11_before");
            Check(Eq(refillC11, PatternM11), "refill_m11_before==C11");
            int sharedM11 = LendGenerated.sharedCaller(Addr, Len, out int ocS4);
            Console.WriteLine($"RESULT shared_success_m11 outcome={ocS4} payload={sharedM11}");
            Check(ocS4 == 0 && sharedM11 == -11, "shared_success_m11_outcome0_payload-11_as_data");
            int[] afterM11 = Snapshot("shared_m11_after");
            Check(Eq(afterM11, PatternM11), "shared_m11_after==C11");

            // ---- Step 54: successful -12 as data through ordinary mutableCaller ----
            int[] refillM12 = Fill(PatternM12Src, "refill_m12_before");
            Check(Eq(refillM12, PatternM12Src), "refill_m12_before==M12src");
            int mutM12 = LendGenerated.mutableCaller(Addr, Len, 5, out int ocM4);
            Console.WriteLine($"RESULT mutable_success_m12 outcome={ocM4} payload={mutM12}");
            Check(ocM4 == 0 && mutM12 == -12, "mutable_success_m12_outcome0_payload-12_as_data");
            int[] afterM12 = Snapshot("mutable_m12_after");
            Check(Eq(afterM12, ExpectM12), "mutable_m12_after==M12src+5");

            // ---- Step 54: read-guard refusal after successful shared acquire ----
            // readGuardCaller acquires a shared token for the MAIN buffer, then
            // its kernel attempts readU32 on the OTHER buffer: the guard binds the
            // token to the main buffer and rejects the read (buf-mismatch) before
            // any element is read. The caller receives outcome=2 (read-denied)
            // with dummy payload 0, although the kernel-internal return is -11,
            // the same number just delivered above as successful data.
            int[] refillGuardA = Fill(Initial, "refill_guard_before");
            Check(Eq(refillGuardA, Initial), "refill_guard_before==A");
            int readDeniedPayload = LendGenerated.readGuardCaller(Addr, OtherAddr, Len, out int ocR);
            Console.WriteLine($"RESULT read_guard_denied outcome={ocR} payload={readDeniedPayload}");
            Check(ocR == 2 && readDeniedPayload == 0, "read_guard_denied_outcome2_payload0_dummy");
            int[] afterReadDenied = Snapshot("after_read_guard_denied");
            Check(Eq(afterReadDenied, Initial), "after_read_guard_denied==A_main_unchanged");
            int[] otherAfterReadDenied = SnapshotOther("after_read_guard_denied");
            Check(Eq(otherAfterReadDenied, OtherPattern), "other_after_read_guard_denied==Other_unchanged_no_read_performed");

            // ---- Step 54: write-guard refusal after successful shared acquire ----
            // writeGuardCaller acquires a shared token successfully, then its
            // kernel attempts writeU32 on the main buffer: the guard rejects a
            // write under a shared token (shared-token) before evaluating or
            // performing the write. The caller receives outcome=3 (write-denied)
            // with dummy payload 0, although the kernel-internal return is -12,
            // the same number just delivered above as successful data.
            int writeDeniedPayload = LendGenerated.writeGuardCaller(Addr, Len, 7, out int ocW);
            Console.WriteLine($"RESULT write_guard_denied outcome={ocW} payload={writeDeniedPayload}");
            Check(ocW == 3 && writeDeniedPayload == 0, "write_guard_denied_outcome3_payload0_dummy");
            int[] afterWriteDenied = Snapshot("after_write_guard_denied");
            Check(Eq(afterWriteDenied, Initial), "after_write_guard_denied==A_no_write_performed");

            // ---- ordinary shared success after both guard refusals ----
            int sharedPost = LendGenerated.sharedCaller(Addr, Len, out int ocS5);
            Console.WriteLine($"RESULT shared_caller_after_guard_denials outcome={ocS5} payload={sharedPost}");
            Check(ocS5 == 0 && sharedPost == 360, "shared_after_guard_denials_outcome0_payload360");
            int[] afterPost = Snapshot("shared_after_guard_denials");
            Check(Eq(afterPost, Initial), "shared_after_guard_denials==A");
            int[] otherFinal = SnapshotOther("final_before_free");
            Check(Eq(otherFinal, OtherPattern), "other_final_before_free==Other");

            // Owner reuse after all scopes closed, then frees (last events).
            Marshal.WriteInt32(Buf, 0, unchecked((int)0xDEADBEEF));
            int elem0 = Marshal.ReadInt32(Buf, 0);
            Console.WriteLine($"OWNER_REUSE addr=0x{Addr:X} elem0=0x{(uint)elem0:X8}");
            Check((uint)elem0 == 0xDEADBEEFu, "owner_reuse_elem0_sentinel");
            Marshal.FreeHGlobal(Buf);
            Console.WriteLine($"OWNER_FREED addr=0x{Addr:X}");
            Marshal.FreeHGlobal(OtherBuf);
            Console.WriteLine($"OTHER_FREED addr=0x{OtherAddr:X}");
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
