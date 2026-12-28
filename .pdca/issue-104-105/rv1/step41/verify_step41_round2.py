#!/usr/bin/env python3
"""Step 41 evidence-only round 2 verifier: pinned recheck, preserved DLL
identity, IL body markers, candidate/counters untouched, compat.
Writes logs/verify-step41-round2.log; exit 0 iff all PASS."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
LOGS=S41+"/logs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
lines=[]; fails=0
def ck(cond,label,detail=""):
    global fails
    lines.append(("PASS " if cond else "FAIL ")+label+((" | "+str(detail)) if detail!="" else ""))
    if not cond: fails+=1
def txt(p): return open(p,encoding="utf-8",errors="replace").read()
ck(sha(S41+"/check-recheck-step41-n2.md")=="baa1e59bf4b2c5e2a80ce11932b7138f483ffe6b6523222e41891173df978502","recheck r1(n2) pinned sha")
ck(sha(S41+"/step41-kernel-equivalence-allocation-round2-observation.md")=="36d94e27a7330bb2f43f98f8fb57a463e2a528225b790ff1066d296fcdcc4fa1","round2 observation sha")
ck(sha(LOGS+"/il-inspect-round2.log")=="a8646f46d4f670fe1e7d4f83b14c494a8249714d3562390defed2a89d8a85065","IL inspection log sha")
DLL=S41+"/build/host-out/host.dll"
ck(sha(DLL)=="144bfd096350a9566ff836edeea02940aef7834a43c2cdc0af7d3df6f02ede17","preserved host.dll identity",os.path.getsize(DLL))
ins=txt(LOGS+"/il-inspect-round2.log")
ck("dll_sha256=144bfd096350a9566ff836edeea02940aef7834a43c2cdc0af7d3df6f02ede17" in ins,"inspection log binds DLL sha")
ck("ilspycmd: 9.1.0.7988" in ins,"tool version recorded")
for marker in ["Method begins at RVA 0x2050","ldc.i4 4095","ldelem.u4","xor","ldc.i4 1664525","mul","ldc.i4 1013904223","add","stelem.i4","blt.s","ret","exit=0"]:
    ck(marker in ins,f"IL log contains {marker!r}")
for rel in ["host/Program.cs","logs/build-host.log","logs/host-timing-1.log","logs/host-verify.log","logs/inspector-host.log","src/kernel.ll","build/kernel.o"]:
    ck(f"provenance {rel} sha256={sha(S41+'/'+rel)}" in ins,f"provenance hash {rel}")
ro=txt(S41+"/step41-kernel-equivalence-allocation-round2-observation.md")
ck("144bfd096350a9566ff836edeea02940aef7834a43c2cdc0af7d3df6f02ede17" in ro,"round2 obs binds DLL sha256")
ck("RVA 0x2050" in ro and "ilspycmd" in ro,"round2 obs binds tool+body location")
ck("C#-исходник телом не подменялся" in ro,"round2 obs: body not substituted by source statement present")
# candidate/counters/raw evidence untouched
pins={"observation-step41.md":"023a8646beb3aa92d1878d3da39a2724128146cd3df83a91a4c0c797636afc0b",
"do-report-step41.md":"2f60b563cd5e96bfe670ea91fc2a462cdcd94451a742e228c847da3e7e656d84",
"check-packet-step41-n2-pending-attestation.md":"2f719a7a6d284375f67df9847a0821053116af8ede152bd7f8dc64be1a988265",
"src/kernel.ll":"a63359b83bfa52bedc51869414ba24058c376671a7d28f75503470b2c8cc9dda",
"host/Program.cs":"2fd46c13cc5267663465578ce36c1023476727b283b3a6ece09ad4121787517c",
"logs/host-timing-1.log":"5ebe1b1989f18627dcb276903e5f88582b10a5f32f55aec524b83ea8dff14cdb",
"logs/analysis41.json":"6a6378a202c9886a85988404f5c2e6f24606b6f5a335da91eedd246eaf23ad13",
"logs/verify-step41-n2.log":"ba4331727db13cf7e31ff8184a0533be3d6fe15cd11ad150016d249377c7414a"}
for rel,h in pins.items():
    ck(sha(S41+"/"+rel)==h,f"untouched {rel}")
ck(sha(WT+"/.pdca/issue-104-105/rv1/plan-step41-boundary.md")=="1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3","PLAN sha unchanged")
st=txt(WT+"/.pdca/status/issue-104-105.md")
ck("Step 41 corrective candidate FROZEN pending recheck attestation" in st,"status still at attested n=2 freeze (pre-round2 bindings)")
ck(sha(WT+"/.pdca/status/issue-104-105.md")=="a06c57d93002e964fe8c088cacd48c5732f0a79270d9f9ac19763cdf4fd6b5d3","status unchanged before round2 binding write")
diff=subprocess.run(["git","diff","--name-only","a35bd10c25993937e578e981adc92c2c908fc7a4","HEAD"],cwd=WT,capture_output=True,text=True).stdout.splitlines()
nonpdca=[d for d in diff if not d.startswith(".pdca/")]
ck(nonpdca==[],"compat: committed diff vs a35bd10 confined to .pdca/",nonpdca[:5])
lines.append(f"TOTAL checks={len(lines)} fails={fails}")
out="\n".join(lines)+"\n"
open(LOGS+"/verify-step41-round2.log","w",encoding="utf-8").write(out)
print(out)
sys.exit(0 if fails==0 else 1)
