#!/usr/bin/env python3
"""Evidence-only round1 binding (no runs/builds/tests): recompute frozen
candidate hashes, verify bridge ownership record is static scalar
bookkeeping, and bind preserved own-mode trace lines for the separately
acquired operation resources (GCHandle root, token allocation, frames)."""
import datetime, hashlib, os, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step36"
LOG=STEP+"/logs/round1-binding-step36.log"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def lines(rel):
    return open(os.path.join(STEP,rel),encoding="utf-8",errors="replace").read().splitlines()
def find(rel, needle):
    return [i+1 for i,ln in enumerate(lines(rel)) if needle in ln]
PINS={
 "bridge/bridge.c":"b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 "host/Program.cs":"1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7",
 "compiler/kolt_own_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 "observation-step36.md":"3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73",
 "do-report-step36.md":"8b3aa7320b1f4119f94cd61efa083b82c5cfb6ba33f7ffa615090c65461d8952",
 "check-packet-step36-pending-attestation.md":"efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957",
 "logs/verify-step36.log":"c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733",
 "fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
out=[]
def w(s=""): out.append(s)
w("# Step36 evidence round1 binding (step36-ownership-record-lifetime)")
w(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
w("mode=evidence-only; no builds/reruns/tests; candidate unchanged")
ok=True
for rel,exp in PINS.items():
    got=sha(os.path.join(STEP,rel))
    w(f"pin {rel} sha256={got} expected={exp} match={got==exp}")
    ok = ok and got==exp
# bridge struct / static storage
b=lines("bridge/bridge.c")
struct_lines=[ln for ln in b[169:176]]
w("bridge struct lines 170-176:")
for ln in struct_lines: w("  "+ln)
w(f"struct fields pointer+int only: {struct_lines[1].strip()=='void *token;' and struct_lines[2].strip()=='int state;'}")
w(f"g_ownership static array lines: {find('bridge/bridge.c','static struct KoltOwnershipRecord g_ownership')}")
w(f"KOLT_TOKEN_REGISTRY_MAX define lines: {find('bridge/bridge.c','#define KOLT_TOKEN_REGISTRY_MAX')}")
w(f"registry add_live ownership registration lines: {find('bridge/bridge.c','g_ownership[g_ownership_count].token')}")
w(f"token calloc lines: {find('bridge/bridge.c','calloc(1, sizeof(*t))')}")
w(f"token free lines: {find('bridge/bridge.c','free(token)')}")
w(f"ownership try_resume def lines: {find('bridge/bridge.c','int kolt_clr_token_ownership_try_resume')}")
# ensure ownership record registration has no malloc in add_live region approx lines 227-250
region="\n".join(b[226:252])
w(f"add_live region contains malloc/calloc: {'malloc' in region or 'calloc' in region}")
# host allocation/free
w(f"host GCHandle.Alloc lines: {find('host/Program.cs','GCHandle.Alloc(task')}")
w(f"host Table store lines: {find('host/Program.cs','Table[id] = new Entry')}")
w(f"host Root.Free lines: {find('host/Program.cs','e.Root.Free()')}")
w(f"host Table.Remove lines: {find('host/Program.cs','Table.Remove(id)')}")
# trace bindings actual final logs
for name in ["run-own-resume-seed7.log","run-own-resume-seed0.log","run-own-teardown-seed7.log","run-own-teardown-seed0.log"]:
    rel="logs/"+name
    w(f"trace {name} sha256={sha(os.path.join(STEP,rel))}")
    for needle in (["TASK_RELEASE_CALLBACK","HOST_TOKEN_RELEASE","HOST_RELEASE_PROBE","RESULT="] if "resume" in name else ["HOST_OWN_TOKEN_RELEASE","HOST_OWN_HANDLE_RELEASE","HOST_OWN_TEARDOWN_COMPLETE","HOST_OWN_OBSERVED","RESULT="]):
        w(f"  {needle} lines={find(rel,needle)}")
# packet pin lines for host/bridge/compiler still present
pkt=open(STEP+"/check-packet-step36-pending-attestation.md",encoding="utf-8").read()
for rel in ["bridge/bridge.c","host/Program.cs","compiler/kolt_own_native.py"]:
    w(f"packet pin present {rel}: {PINS[rel] in pkt}")
    ok = ok and (PINS[rel] in pkt)
w(f"RESULT={'PASS' if ok else 'FAIL'} (binding only; verdict belongs to recheck CHECK)")
open(LOG,"w",encoding="utf-8").write("\n".join(out)+"\n")
print("\n".join(out))
print(f"log={LOG} sha256={sha(LOG)}")
