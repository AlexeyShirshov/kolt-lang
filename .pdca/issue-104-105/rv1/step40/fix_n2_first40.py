#!/usr/bin/env python3
import hashlib, os, re, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
FF = STEP + "/logs/first-failed-n2"
os.makedirs(FF, exist_ok=True)
for name in ("build-generated.log", "build-host.log", "run-mixed-seed7.log",
             "run-mixed-seed1000.log", "step39-pins.log", "compile-mixedsync-n2.log"):
    src = STEP + "/logs/" + name
    if os.path.isfile(src):
        shutil.copyfile(src, FF + "/" + name)
print("preserved:", sorted(os.listdir(FF)))

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

# 1) compiler: generated csproj must disable default compile items
#    (explicit <Compile Include="ManagedCaller.cs" /> duplicated them).
p = STEP + "/compiler/kolt_mixed_native2.py"
t = open(p, encoding="utf-8").read()
old = "        '    <Deterministic>true</Deterministic>',"
assert t.count(old) == 1
t = t.replace(old, old + "\n        '    <EnableDefaultCompileItems>false</EnableDefaultCompileItems>',")
open(p, "w", encoding="utf-8").write(t)
print("compiler2 csproj: EnableDefaultCompileItems=false added")

# 2) runner pin transcription (63-char) -> actual hash programmed from file
actual = sha(WT + "/.pdca/issue-104-105/rv1/step39/bridge/bridge.c")
p = STEP + "/run_step40_n2.py"
t = open(p, encoding="utf-8").read()
t2 = re.sub(r'"step39/bridge/bridge\.c": "[0-9a-f]+"',
            '"step39/bridge/bridge.c": "%s"' % actual, t)
assert t2 != t
assert len(actual) == 64
open(p, "w", encoding="utf-8").write(t2)
print(f"runner pin corrected to {actual}")
