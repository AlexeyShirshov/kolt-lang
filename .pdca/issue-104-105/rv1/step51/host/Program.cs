// Step 51 loader/owner host (handwritten loader only, like Step 46/50 hosts):
// allocates the stable unmanaged buffer, fills the owner pattern, holds an
// exclusive mutable borrow on the same buffer, then invokes the ORDINARY
// generated @lend(shared) caller (LendGen.LendGenerated.sharedCaller) while
// that mutable borrow is live. The generated caller must be refused at the
// acquire boundary (-21, its own refusal branch), without launching the
// sharedRead kernel and without reading or changing the buffer, and without
// closing/releasing the held mutable borrow. After the mutable scope closes
// lawfully, the same ordinary sharedCaller is invoked again and must read
// the expected data.
// The host never calls the shared-acquire probe for this refusal: the
// conflicting acquire comes from inside the ordinary generated caller.
// Liveness of the held mutable borrow after the refusal is shown with a
// zero-delta mutable probe write on the SAME held token (buffer values
// unchanged), which also re-proves the token is still mutable-mode.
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

    private static int Main(string[] args)
    {
        if (args.Length != 0)
        {
            Console.Error.WriteLine("usage: ReverseDeniedHost (no arguments)");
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

            // Hold an exclusive mutable borrow on the SAME buffer for the
            // whole refusal.
            int tokM = LendGenerated.probeAcquireMutable(Addr, Len);
            Console.WriteLine($"MUTABLE_SCOPE_HELD addr=0x{Addr:X} token={tokM}");
            Console.WriteLine($"RESULT token_mutable_held={tokM}");
            Check(tokM > 0, "mutable_token_held>0");
            int[] heldSnap = Snapshot("mutable_held_before_denied");
            Check(Eq(heldSnap, init), "mutable_held_before_denied==init");

            // ORDINARY generated shared caller under the live mutable
            // borrow: its own acquire must be refused (-21 refusal branch),
            // sharedRead must not launch, buffer must not be read through
            // the kernel or changed, mutable borrow must stay.
            int denied = LendGenerated.sharedCaller(Addr, Len);
            Console.WriteLine($"RESULT shared_caller_denied={denied}");
            Check(denied == -21, "shared_caller_denied==-21");
            int[] afterDenied = Snapshot("after_denied_attempt");
            Check(Eq(afterDenied, init), "after_denied_attempt==init");

            // The refusal must not have closed/released the held mutable
            // borrow: the same mutable token still performs a zero-delta
            // mutable probe write (values unchanged, returns count 8).
            int stillMutable = LendGenerated.probeWrite(Addr, Len, tokM, 0);
            Console.WriteLine($"RESULT mutable_write0_after_denied={stillMutable}");
            Check(stillMutable == 8, "mutable_write0_after_denied==8");
            int[] afterWrite0 = Snapshot("after_mutable_write0_after_denied");
            Check(Eq(afterWrite0, init), "after_mutable_write0_after_denied==init");

            // Lawful closure of the mutable scope (exactly one release).
            int relM = LendGenerated.probeRelease(tokM);
            Console.WriteLine($"MUTABLE_SCOPE_CLOSED addr=0x{Addr:X} token={tokM} released={relM}");
            Console.WriteLine($"RESULT release_mutable={relM}");
            Check(relM == 1, "release_mutable==1");

            // Same ordinary shared caller now acquires and reads the
            // expected data from the same buffer.
            int sharedRet = LendGenerated.sharedCaller(Addr, Len);
            Console.WriteLine($"RESULT shared_caller_after_close={sharedRet}");
            Check(sharedRet == 360, "shared_caller_after_close==360");
            int[] afterCaller = Snapshot("shared_caller_after");
            Check(Eq(afterCaller, init), "shared_caller_after==init");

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
