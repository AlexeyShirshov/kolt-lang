#!/usr/bin/env python3
"""Step 58 corrective fix 1 (n=2) for defect
105-SYNC-CONTAIN-2/callback-fault-diagnostic: protect the Message
diagnostic read inside the generated adapter catch so a throwing
Message getter cannot interrupt conversion to fault outcome 1.
Asserted replacements in compiler/kolt_unifiedfault_native.py only.
n=1 snapshot preserved before this script runs (snapshot_n1_58.py)."""
import py_compile
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
COMP = WT + "/.pdca/issue-104-105/rv1/step58/compiler/kolt_unifiedfault_native.py"

def rd(p): return open(p, encoding="utf-8").read()
def rep(t, old, new, cnt=1, label=""):
    n = t.count(old)
    assert n == cnt, (label, n, cnt, old[:200])
    return t.replace(old, new, cnt)

comp = rd(COMP)
# 1) docstring containment paragraph
comp = rep(comp,
"""the handler names no concrete exception type and only logs the runtime
type/message of whatever was caught. The two fixture exception types""",
"""the handler names no concrete exception type and only logs the runtime
type and protected message of whatever was caught. The Message
diagnostic read is protected by its own try/catch: if the Message
getter itself throws a second ordinary exception, the diagnostic falls
back to "<message-getter-threw>" and conversion to fault proceeds --
diagnostic handling can never interrupt conversion. The two fixture
exception types""", 1, "fix-docstring")
# 2) capability containmentRule
comp = rep(comp,
"conversion does not match any fixture exception type name",
"conversion does not match any fixture exception type name; Message diagnostic read is protected (try/catch around ex.Message, fallback <message-getter-threw>) so a throwing Message getter cannot interrupt conversion", 1, "fix-capability")
# 3) generated scope comment
comp = rep(comp,
"""    lines.append("// Containment scope: ONE common handler catches")
    lines.append("// System.Exception (any ordinary catchable managed exception")
    lines.append("// escaping the supported callback body), on the managed side,")
    lines.append("// before any return through the C ABI; it names no fixture type.")""",
"""    lines.append("// Containment scope: ONE common handler catches")
    lines.append("// System.Exception (any ordinary catchable managed exception")
    lines.append("// escaping the supported callback body), on the managed side,")
    lines.append("// before any return through the C ABI; it names no fixture type.")
    lines.append("// The Message diagnostic read is protected: a throwing getter")
    lines.append("// falls back to a marker and cannot interrupt conversion.")""", 1, "fix-scope-comment")
# 4) generated catch block: protected Message read
old_block = """    lines.append("                payload = 0;")
    lines.append('                Console.WriteLine($"CALLBACK_ADAPTER_CATCH invocation={invocation} arg={value} exceptionType={ex.GetType().FullName} exceptionMessage={ex.Message} outcome={AbiOutcome.CallbackFault} payload={payload} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')"""
new_block = """    lines.append("                payload = 0;")
    lines.append("                string message;")
    lines.append("                try { message = ex.Message; }")
    lines.append("                catch (Exception) { message = \\"<message-getter-threw>\\"; }")
    lines.append('                Console.WriteLine($"CALLBACK_ADAPTER_CATCH invocation={invocation} arg={value} exceptionType={ex.GetType().FullName} exceptionMessage={message} outcome={AbiOutcome.CallbackFault} payload={payload} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')"""
comp = rep(comp, old_block, new_block, 1, "fix-catch-block")
assert "exceptionMessage={ex.Message}" not in comp
assert "try { message = ex.Message; }" in comp
assert "<message-getter-threw>" in comp
assert "catch (Exception ex)" in comp
open(COMP, "w", encoding="utf-8").write(comp)
py_compile.compile(COMP, doraise=True)
print("fix58_n2 OK: protected Message read in generated adapter catch")
