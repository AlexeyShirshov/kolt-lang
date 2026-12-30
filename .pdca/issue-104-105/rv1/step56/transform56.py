#!/usr/bin/env python3
"""Step 56 harness derivation: copy of the accepted Step 55 round-1
handoff host (Step 30 orderings adapted to the two-channel ABI),
parameterised ONLY in the gate value: pending modes now take an explicit
<seed> <gate> argv pair (expected result seed+gate) instead of the fixed
gate 35, gateValue is logged at registration/publication boundaries and
in RESULT, and an explicit continuation-thread identity check separates
inline (same thread A, inside registration) from before (pool thread).
Fastcompleted/nocall/obtain CLI and expectations unchanged (default
gate 35). Ordering logic unchanged. Asserts every replacement count."""
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC = WT + "/.pdca/issue-104-105/rv1/step55/evidence-round1/host-handoff/Program.cs"
DST = WT + "/.pdca/issue-104-105/rv1/step56/host-handoff/Program.cs"

h = open(SRC, encoding="utf-8").read()


def rep(old, new, label, cnt=None):
    global h
    n = h.count(old)
    assert n >= 1, (label, n, old[:160])
    if cnt is not None:
        assert n == cnt, (label, n, cnt, old[:160])
    h = h.replace(old, new)


rep("// Step 30 managed host + adapter (boundary glue, managed side).",
    "// Step 30 managed host + adapter (boundary glue, managed side).\n"
    "// Step 56: same orderings, gate value is an explicit argv parameter\n"
    "// (pending modes take <seed> <gate>; expected result is seed+gate),\n"
    "// so the former sentinel values can be exercised in before/inline.",
    "header", 1)

rep('    private static string _mode = "";',
    '    private static string _mode = "";\n'
    '    private static int _gateValue = 35; // pending modes: explicit argv gate; fastcompleted/nocall default 35',
    "gate field", 1)

rep("""        if (args.Length < 2 || !(IsPendingMode(args[0]) || args[0] == "fastcompleted" || args[0] == "obtain" || args[0] == "nocall"))
        {
            Console.Error.WriteLine("usage: HandoffHost <after|before|inline|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");
            return 2;
        }
        string mode = args[0];
        _mode = mode;
        bool pending = IsPendingMode(mode);
        string libPath = args[1];
        int seed = 7;
        bool needsSeed = pending || mode == "fastcompleted" || mode == "nocall";
        if (needsSeed && args.Length != 3)
        {
            Console.Error.WriteLine("usage: mode requires a seed argument");
            return 2;
        }
        if (!needsSeed && args.Length != 2)
        {
            Console.Error.WriteLine("usage: mode takes no seed argument");
            return 2;
        }
        if (needsSeed && !int.TryParse(args[2], out seed))
        {
            Console.Error.WriteLine("usage: seed must be an integer");
            return 2;
        }""",
    """        if (args.Length < 2 || !(IsPendingMode(args[0]) || args[0] == "fastcompleted" || args[0] == "obtain" || args[0] == "nocall"))
        {
            Console.Error.WriteLine("usage: HandoffHost <after|before|inline|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed] [gate]");
            return 2;
        }
        string mode = args[0];
        _mode = mode;
        bool pending = IsPendingMode(mode);
        string libPath = args[1];
        int seed = 7;
        bool needsSeed = pending || mode == "fastcompleted" || mode == "nocall";
        bool needsGate = pending;
        if (needsGate && args.Length != 4)
        {
            Console.Error.WriteLine("usage: pending mode requires seed and gate arguments");
            return 2;
        }
        if (needsSeed && !needsGate && args.Length != 3)
        {
            Console.Error.WriteLine("usage: mode requires a seed argument");
            return 2;
        }
        if (!needsSeed && args.Length != 2)
        {
            Console.Error.WriteLine("usage: mode takes no seed argument");
            return 2;
        }
        if (needsSeed && !int.TryParse(args[2], out seed))
        {
            Console.Error.WriteLine("usage: seed must be an integer");
            return 2;
        }
        if (needsGate && !int.TryParse(args[3], out _gateValue))
        {
            Console.Error.WriteLine("usage: gate must be an integer");
            return 2;
        }""",
    "cli", 1)

rep('Console.WriteLine($"HOST_START mode={mode} lib={libPath} seed={seed} thread={ThreadId} osTid={OsTid()}");',
    'Console.WriteLine($"HOST_START mode={mode} lib={libPath} seed={seed} gateValue={_gateValue} thread={ThreadId} osTid={OsTid()}");',
    "host_start log", 1)

rep("Reader.CompletePending(35)", "Reader.CompletePending(_gateValue)", "gate calls", 3)

rep('$"REGISTER_INLINE_GATE_BEFORE handle={id} taskId={taskId} token={Ptr(token)} " +',
    '$"REGISTER_INLINE_GATE_BEFORE handle={id} taskId={taskId} token={Ptr(token)} gateValue={_gateValue} " +',
    "inline gate before log", 1)
rep('$"REGISTER_INLINE_GATE_DONE handle={id} taskId={taskId} token={Ptr(token)} " +',
    '$"REGISTER_INLINE_GATE_DONE handle={id} taskId={taskId} token={Ptr(token)} gateValue={_gateValue} " +',
    "inline gate done log", 1)
rep('$"HOST_GATE_COMPLETED_BEFORE_ACK completeRet={cret} taskState={QueryState(handle)} " +',
    '$"HOST_GATE_COMPLETED_BEFORE_ACK gateValue={_gateValue} completeRet={cret} taskState={QueryState(handle)} " +',
    "before gate log", 1)
rep('Console.WriteLine($"HOST_COMPLETING_GATE_BEFORE_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");',
    'Console.WriteLine($"HOST_COMPLETING_GATE_BEFORE_ACK handle={handle} token={Ptr(token)} gateValue={_gateValue} thread={ThreadId} osTid={OsTid()}");',
    "before completing log", 1)
rep('Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");',
    'Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} gateValue={_gateValue} thread={ThreadId} osTid={OsTid()}");',
    "after completing log", 1)

# pending-section expectations only (head before fastcompleted branch)
marker = '        else if (mode == "fastcompleted")'
idx = h.find(marker)
assert idx > 0
head, tail = h[:idx], h[idx:]
n = head.count("seed + 35")
assert n >= 5, n
head = head.replace("seed + 35", "seed + _gateValue")
assert "_lastExtractedValue == 35" in head
head = head.replace("_lastExtractedValue == 35", "_lastExtractedValue == _gateValue")
assert "expected=1/True/35" in head
head = head.replace("expected=1/True/35", "expected=1/True/{_gateValue}")
head = head.replace("expected=seed+35=", "expected=seed+gate=")
h = head + tail

rep("            probeAfterTid = tokenAfterTid(token);",
    """            if (mode == "inline")
            {
                Expect(_continuationOsTid == callingOsTid,
                    $"inline continuation osTid={_continuationOsTid} expected same thread A={callingOsTid} (completion inside still-unreturned registration on A, not fast path / not another thread)");
            }
            else if (mode == "before")
            {
                Expect(_continuationOsTid != callingOsTid && _continuationOsTid > 0,
                    $"before continuation osTid={_continuationOsTid} expected a pool thread distinct from A={callingOsTid} (real CLR continuation after registration, before ack)");
            }
            probeAfterTid = tokenAfterTid(token);""",
    "continuation thread identity", 1)

old_res = "mode={mode} result={tres} seed={seed} invocations="
assert h.count(old_res) >= 1
h = h.replace(old_res, "mode={mode} result={tres} seed={seed} gateValue={_gateValue} invocations=", 1)

assert "CompletePending(35)" not in h
assert "seed + 35" not in h.split(marker)[0]
open(DST, "w", encoding="utf-8", newline="\n").write(h)
print("transform56 OK")
