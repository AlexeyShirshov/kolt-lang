#!/usr/bin/env python3
import os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
FF = STEP + "/logs/first-failed2"
os.makedirs(FF, exist_ok=True)
for name in ("il-inspector-host.log", "compile-mixedsync.log", "metadata-inspector-fixture.log", "build-host.log", "build-inspector.log"):
    src = STEP + "/logs/" + name
    if os.path.isfile(src):
        shutil.copyfile(src, FF + "/" + name)
print("preserved:", sorted(os.listdir(FF)))

# compiler expected blob: MethodDefSig is 00 01 08 08 (4 bytes)
p = STEP + "/compiler/kolt_mixed_native.py"
t = open(p, encoding="utf-8").read()
assert '"signatureBlobHex": "0001010808"' in t
t = t.replace('"signatureBlobHex": "0001010808"', '"signatureBlobHex": "00010808"')
t = t.replace("signature blob 0001010808", "signature blob 00010808")
open(p, "w", encoding="utf-8").write(t)

# runner: expected blob + IL target substring (full name has InteropProbe. prefix)
p = STEP + "/run_step40.py"
t = open(p, encoding="utf-8").read()
assert 'blob != "0001010808"' in t
t = t.replace('blob != "0001010808"', 'blob != "00010808"')
t = t.replace('"target=SyncProbe.Adjust" not in out2', '"SyncProbe.Adjust" not in out2')
open(p, "w", encoding="utf-8").write(t)

# inspector: dump attributes even when IL body is null (P/Invoke methods)
p = STEP + "/inspector-il/Program.cs"
t = open(p, encoding="utf-8").read()
null_block = """                MethodBody body = method.GetMethodBody();
                if (body == null)
                {
                    Console.WriteLine($"IlMethod={type.FullName}.{method.Name} IL=null");
                    continue;
                }
"""
assert null_block in t
# remove the null block here; reinsert it right after the attribute dump
t = t.replace(null_block, "                MethodBody body = method.GetMethodBody();\n")
anchor = "                byte[] il = body.GetILAsByteArray();"
assert anchor in t
t = t.replace(anchor, """                if (body == null)
                {
                    Console.WriteLine($"IlMethod={type.FullName}.{method.Name} IL=null");
                    continue;
                }
""" + anchor)
open(p, "w", encoding="utf-8").write(t)
print("fixed blob, runner check, inspector attr-before-null")
