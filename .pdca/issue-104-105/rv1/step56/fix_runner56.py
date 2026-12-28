#!/usr/bin/env python3
"""Step 56 runner-only fix (candidate unchanged): first runner pass
exit 1 with all hosts exit 0 and target payloads delivered; two runner
bugs preserved in logs/first-failed-runner/: (1) identity check demanded
taskId on HOST_ACK_RETURN, which carries only handle/token; (2) the
predecessor pin list lacked the inspector Program.cs entry used by the
step56-copy comparison. Fix only run_step56.py checks/pins."""
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P = WT + "/.pdca/issue-104-105/rv1/step56/run_step56.py"
h = open(P, encoding="utf-8").read()

old = """    for key in ("handle", "taskId", "token"):
        if not fld(yld, key) or fld(yld, key) != fld(cont, key) or fld(yld, key) != fld(ack_line, key):
            problems.append(f"identity {key} mismatch yield/cont/ack: {fld(yld, key)}/{fld(cont, key)}/{fld(ack_line, key)}")"""
new = """    for key in ("handle", "taskId", "token"):
        if not fld(yld, key) or fld(yld, key) != fld(cont, key):
            problems.append(f"identity {key} mismatch yield/cont: {fld(yld, key)}/{fld(cont, key)}")
    for key in ("handle", "token"):
        if fld(yld, key) != fld(ack_line, key):
            problems.append(f"identity {key} mismatch yield/ack: {fld(yld, key)}/{fld(ack_line, key)} (ack line carries handle/token, not taskId)")"""
assert h.count(old) == 1
h = h.replace(old, new)

anchor = '    (STEP55 + "/fixture-completed/Reader.cs", "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3", "step55-fixture-completed"),\n'
assert h.count(anchor) == 1
h = h.replace(anchor, anchor + '    (STEP55 + "/inspector/Program.cs", "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb", "step55-inspector"),\n')

open(P, "w", encoding="utf-8", newline="\n").write(h)
print("fix_runner56 OK")
