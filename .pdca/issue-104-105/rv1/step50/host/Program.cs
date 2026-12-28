// Step 50 loader/owner host (handwritten loader only, like Step 46 host):
// allocates the stable unmanaged buffer, fills the owner pattern, holds a
// shared borrow on the same buffer, then invokes the ORDINARY generated
// @lend(mutable) caller (LendGen.LendGenerated.mutableCaller) while that
// shared borrow is live. The generated caller must be refused at the acquire
// boundary (-21, its own refusal branch), without launching mutableAdd and
// without changing the buffer, and without terminating/releasing the held
// shared borrow. After the shared scope closes normally, the same ordinary
// mutableCaller is invoked again and must succeed in place.
// The host never calls probeAcquireMutable for this refusal: the conflicting
// acquire comes from inside the ordinary generated caller.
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
            Console.Error.WriteLine("usage: DeniedHost (no arguments)");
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
            Check(Eq(init, Initial), "init_pattern");

            // Hold a shared borrow on the SAME buffer for the whole refusal.
            int tokS = LendGenerated.probeAcquireShared(Addr, Len);
            Console.WriteLine($"SHARED_SCOPE_HELD addr=0x{Addr:X} token={tokS}");
            Console.WriteLine($"RESULT token_shared_held={tokS}");
            Check(tokS > 0, "shared_token_held>0");
            int[] heldSnap = Snapshot("shared_held_before_denied");
            Check(Eq(heldSnap, init), "shared_held_before_denied==init");

            // ORDINARY generated mutable caller under the live shared borrow:
            // its own acquire must be refused (-21 refusal branch), mutableAdd
            // must not launch, buffer must not change, shared borrow must stay.
            int denied = LendGenerated.mutableCaller(Addr, Len, 100);
            Console.WriteLine($"RESULT mutable_caller_denied={denied}");
            Check(denied == -21, "mutable_caller_denied==-21");
            int[] afterDenied = Snapshot("after_denied_attempt");
            Check(Eq(afterDenied, init), "after_denied_attempt==init");

            // The failed attempt must not have terminated/released the held
            // shared borrow: the same shared token still reads the buffer.
            int stillShared = LendGenerated.probeRead(Addr, Len, tokS);
            Console.WriteLine($"RESULT shared_read_after_denied={stillShared}");
            Check(stillShared == 360, "shared_read_after_denied==360");
            int[] afterSharedRead = Snapshot("after_shared_read_after_denied");
            Check(Eq(afterSharedRead, init), "after_shared_read_after_denied==init");

            // Normal closure of the shared scope (exactly one release here).
            int relS = LendGenerated.probeRelease(tokS);
            Console.WriteLine($"SHARED_SCOPE_CLOSED addr=0x{Addr:X} token={tokS} released={relS}");
            Console.WriteLine($"RESULT release_shared={relS}");
            Check(relS == 1, "release_shared==1");

            // Same ordinary mutable caller now acquires and updates in place.
            int mutRet = LendGenerated.mutableCaller(Addr, Len, 100);
            Console.WriteLine($"RESULT mutable_caller_after_close={mutRet}");
            Check(mutRet == 8, "mutable_caller_after_close==8");
            int[] afterCaller = Snapshot("mutable_caller_after");
            int[] expectPlus100 = Plus(Initial, 100);
            Check(Eq(afterCaller, expectPlus100), "mutable_caller_after==init+100");

            // Control: ordinary shared caller rereads the updated buffer.
            int sharedSum2 = LendGenerated.sharedCaller(Addr, Len);
            Console.WriteLine($"RESULT shared_sum_after_mutable={sharedSum2}");
            Check(sharedSum2 == 1160, "shared_sum_after_mutable==1160");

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
