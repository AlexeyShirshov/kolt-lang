#!/usr/bin/env python3
"""Build Step 59 corrective (n=2) CHECK packet PENDING attestation from the
frozen n=1 pending packet: header/counters/claims updated for the corrective
candidate, pins regenerated over the current candidate (incl. n1-snapshots),
contract/PLAN sections verbatim as in the frozen packet."""
import hashlib, os, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S59=WT+"/.pdca/issue-104-105/rv1/step59"
PKT=S59+"/check-packet-step59-pending-attestation.md"
OUT=S59+"/check-packet-step59-n2-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PKT)=="cdf306b54d77465ff1a5a333de7b0ded3f70b895553ad8c273cb777c5435bc8a", sha(PKT)
assert sha(WT+"/.pdca/issue-104-105/rv1/plan-step59-boundary.md")=="00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"
pkt=open(PKT,encoding="utf-8").read()
assert pkt.splitlines()[-1]=="<!-- end CHECK handoff -->"
head, tail = pkt.split("## Cycle brief",1)
tail = "## Cycle brief" + tail
# header replacements
old_title="# CHECK packet — Step 59 PENDING primary attestation (NOT a ready receipt)"
assert head.count(old_title)==1
head=head.replace(old_title,"# CHECK packet — Step 59 corrective (n=2) PENDING primary attestation (NOT a ready receipt)",1)
old_pend="PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256."
assert head.count(old_pend)==1
head=head.replace(old_pend,"PENDING: corrective (n=2) freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256. The n=1 candidate, its packet/receipt and both n=1 traces are preserved unchanged in n1-snapshots/.",1)
# tail replacements
tail=tail.rstrip()
assert tail.endswith("<!-- end CHECK handoff -->")
tail=tail[: -len("<!-- end CHECK handoff -->")].rstrip()+"\n"
def sub1(pat,new,text):
    text2,n=re.subn(pat,new,text,count=1,flags=re.M)
    assert n==1, pat[:80]
    return text2
tail=sub1(r"^- Packet kind:.*$",
 "- Packet kind: Step 59 corrective candidate freeze (n=2), PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).", tail)
counters=("- Counters (from status): N=59, r=1, n=2/3; contract rv1. CHECK r1 at n=1/3 not accepted (105-GC-OVERLAP-1/2 met, 105-GC-OVERLAP-3 unmet on confirmed defect "
"105-GC-OVERLAP-3/root-release-before-both-attempts-end, first occurrence at n=1/3, no prior fix; pinned verbatim check-report-step59-r1.md sha256 030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1) "
"-> corrective DO fix 1 at n=2/3; n=1 candidate/evidence preserved in n1-snapshots/ (manifest sha256 95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d). "
"Step 58 closed N=58/r=1/n=2/3 @3213a1e1f9ebca838cc5398a1ec4518bf9353486 preserved (accepted unified containment in the synchronous boundary only; its synchronous containment does NOT extend to async; "
"Step 35 confirmed GC before completion while Task pending and Step 36 confirmed callback/teardown overlap without forced GC; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); "
"outgoing Step 58 writer ses_d456052fcffedMWmVOgt0PNMeO idle/manual, no live handles. Step 59 opened by fresh sole writer ses_d454d272cffe5ZBglPmRfVZfKQ against primary-attested boundary pair sha256 56f570b60eeb723b09665753ebf639fea993b8f82dfd3aa9a4d02df7e1645830 (cmp exit 0, 2821200/2821200; superseding e7f9737f pair); corrective n=2 opened by sole writer "+SES+" against attested n=1 freeze pair sha256 fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34. "
"Defect history for Step 59: 105-GC-OVERLAP-3/root-release-before-both-attempts-end observed at n=1 (r1), fix count 1 applied at n=2 pending recheck, no recurrence claimed; "
"preserved dev iterations: n=1 verifier first pass 319/323 (logs/first-failed/verify-step59-firstpass.log, verifier-anchored fixes only); n=2 runner attempt 1 predicate-only failure on the deferred=true token (logs/first-failed/runner-n2-attempt1/, predicate-only fix, full rerun) and n=2 verifier first pass 325/327 (logs/first-failed/verify-step59-n2-firstpass.log, verifier-only fix, candidate unchanged); campaign history preserved (accepted steps 26-58 artifacts unchanged, hash-checked incl. Step 36 pins).")
tail=sub1(r"^- Counters \(from status\):.*$", counters, tail)
claims=("- DO claims to judge: (1) Unchanged protocol: compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 are byte-identical to accepted Step 36 and to the n=1 candidate (canonical IR sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b, lib sha256 6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32); ownership-first trampoline and single cmpxchg claim retained. "
"(2) Corrective fix 1 (host `host/Program.cs` sha256 4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226, only gc-own-resume mode): the generated resume segment's release callback records the request as TASK_RELEASE_CALLBACK_DEFERRED (ret=1 deferred=true, liveRoots=1, releaseCount=0) and returns 1 without freeing the rooted handle; loop-owner A performs the single actual ReleaseHandle only after HOST_OWN_TEARDOWN_JOINED and prints HOST_GCOVERLAP_HANDLE_RELEASE (first=1 deferredCallbackSeen=1 joined=True continuationAfter=1 liveRoots=0 releaseCount=1), before frame/token cleanup. No new .NET APIs (host logic only on already-used APIs). "
"(3) Preserved GC-overlap/callback-wins evidence (both corrected traces): HOST_ACK_RETURN acked=1 + 3 Pending loop dispatches -> HOST_OWN_BEGIN ownershipState=0 bound to same handle/taskId/token/child/parent/Task-object -> teardown attempt ENTERS on a distinct tid before the gate -> SAME Task completes -> actual CLR continuation acquires OPEN->RESUME_HELD, stage6/CORO_PROBE_AFTER same frame, OWN_RESUME_INSIDE_ENTER held inside the frame -> teardown close ret=2 + WAIT_ENTER seq=3 -> HOST_GCOVERLAP_OBSERVED and HOST_GCOVERLAP_COLLECT_RETURNED retention snapshots (ownershipState=1, continuationAfter=0, teardownReturned=0, liveRoots=1, claim=1, frames not done) with forced gen2 CollectionCount rise 0->1 strictly inside the overlap before OWN_RESUME_INSIDE_RELEASED -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 (42 seed7 / 35 seed0) -> DEFERRED release callback (root still live) -> stage2/stage3 -> OWNERSHIP_RESUME_RELEASED seq=4 -> CLR_CONTINUATION_AFTER_TRAMPOLINE -> WAIT_RETURNED waited=1 -> HOST_OWN_TEARDOWN_JOINED -> HOST_GCOVERLAP_HANDLE_RELEASE (the only actual rooted-handle release) -> destroys=2/tokenRelease 1/0/retired probes INT_MIN/HOST_RELEASE_PROBE liveRoots=0 before exit. No immediate TASK_RELEASE_CALLBACK, no stage12, no second outcome. "
"(4) Controls earn no gc-overlap credit and are behaviorally unchanged: own-resume/own-teardown (Step 36), gc (Step 35), late (Step 34), sequential cancel (Step 32), fault (Step 31), after success, race (Step 33) — immediate release callback retained outside gc-own-resume; fastcompleted claim=0; obtain Task-only. "
"(5) Same-executable receipt: own_predicate59.py sha256 4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26 accepts gc-own-resume traces only under mode=gc-own-resume with the full own-resume evidence PLUS exactly-once deferred-callback/handle-release markers, gen2 rise between retention snapshots, and causal order DEFERRED < OWNERSHIP_RESUME_RELEASED < WAIT_RETURNED < JOINED < HANDLE_RELEASE < DESTROY_CHILD; all cross-mode traces rejected (15 accept / 27 reject). "
"(6) Body sensitivity call-vs-nocall, integer slice 19/-7 and 51/11, 10 unsupported/binding probes exit 1 — unchanged. "
"(7) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; Microsoft Learn consulted for the reused GC APIs at n=1 (no new APIs in fix 1), codegraph first for production C#; Steps 24-36 artifacts hash-checked unchanged; n=1 candidate preserved in n1-snapshots/. "
"(8) Preserved dev iterations: n=1 verifier first pass 319/323 (verifier anchors only); n=2 runner attempt 1 exit 1 only on predicate receipts (deferred=True expectation vs printed deferred=true; snapshots logs/first-failed/runner-n2-attempt1/, predicate-only fix, full rerun exit 0 failures=[]); n=2 verifier first pass 325/327 (same token in the new check; logs/first-failed/verify-step59-n2-firstpass.log, verifier-only fix); final verify 327/327 PASS (logs/verify-step59.log sha256 506e15881bcbb68ccf02de958f5d5c22fdaf37742954786b715dd782c12579ad), compat + task-start-compat PASS backward-compatible confined to .pdca/.")
tail=sub1(r"^- DO claims to judge:.*$", claims, tail)
# pins regeneration
pins=[]
def add(rel):
    p=os.path.join(S59,rel)
    if os.path.isfile(p) and rel != "check-packet-step59-n2-pending-attestation.md":
        pins.append(rel)
for fn in sorted(os.listdir(S59)):
    if fn.endswith(".py") or fn.endswith(".md"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-cancel","host-race",
          "fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race",
          "inspector","samples","n1-snapshots"]:
    base=os.path.join(S59,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S59))
bdir=os.path.join(S59,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
for root,dirs,files in os.walk(os.path.join(S59,"sensitivity","preserved")):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S59))
for root,dirs,files in os.walk(os.path.join(S59,"logs")):
    for f in sorted(files):
        if f.endswith(".log"):
            add(os.path.relpath(os.path.join(root,f),S59))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S59,rel))}" for rel in pins)
tail=sub1(r"- Frozen candidate pins \(sha256\):\n(?:.*\n)*?(?=- Evidence pointers)",
          "- Frozen candidate pins (sha256):\n"+pin_lines+"\n", tail)
evidence="""- Evidence pointers (full logs under evidence root):
  - observation-step59-n2.md — corrective evidence: n=1 defect trace, host deferral fix, corrected release ordering after both attempt boundaries with unchanged GC/resume values, controls/predicate, preserved n=2 runner/verifier first-pass failures and explicit non-claims. observation-step59.md (n=1) preserved unchanged for the unchanged protocol/GC spans.
  - logs/run-gc-own-resume-seed7.log, logs/run-gc-own-resume-seed0.log — credited corrected traces (… -> HOST_GCOVERLAP_COLLECT_RETURNED gen2Delta=1 retention -> CONFIRMED -> TASK_RESULT_EXTRACT 35 -> TASK_RELEASE_CALLBACK_DEFERRED liveRoots=1 releaseCount=0 -> stage2/stage3 -> OWNERSHIP_RESUME_RELEASED -> CLR_CONTINUATION_AFTER_TRAMPOLINE -> WAIT_RETURNED -> HOST_OWN_TEARDOWN_JOINED -> HOST_GCOVERLAP_HANDLE_RELEASE first=1 liveRoots=0 releaseCount=1 -> destroys x2 -> tokenRelease 1/0 -> retired stage10 -> HOST_RELEASE_PROBE -> RESULT mode=gc-own-resume result=seed+35 gcCompleted=1 releaseCount=1).
  - n1-snapshots/logs/run-gc-own-resume-seed7.log, n1-snapshots/logs/run-gc-own-resume-seed0.log — preserved n=1 defective traces (immediate TASK_RELEASE_CALLBACK liveRoots=0 before OWNERSHIP_RESUME_RELEASED) as the regression baseline; n1-snapshots/manifest.log binds the whole n=1 preservation.
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — retained Step 36 ownership regressions (no gc-overlap credit; immediate release retained outside gc-own-resume).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 pre-completion GC regression (no credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression (no credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression (no credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression (no credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression (no credit).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions (no credit).
  - logs/own-summary.log — all corrected/retained run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no credit).
  - logs/run-obtain-001.log — Task-only control in same module (no credit).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate59.py — same-executable predicate: corrected gc-own traces exit 0 only under gc-own-resume requiring deferred+handle-release ordering after both attempts; all cross-mode traces exit 1 (15 accept / 27 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control.
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — resolved CLR declaration + capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved n=1 verifier first pass (319/323), n=2 runner attempt 1 (predicate token only) and n=2 verifier first pass (325/327); instrumentation-only fixes as recorded in observation-step59-n2.md §5.
  - check-report-step59-r1.md — literal CHECK r1 verdict (not accepted, OVERLAP-3 defect) bound by hash; logs/verify-step59.log — 327/327 PASS; logs/compat-step59.log, logs/task-start-compat-step59.log — backward-compatible PASS.
  - do-report-step59-n2.md — DO corrective summary of runs and non-claims (do-report-step59.md preserved as n=1 original).
"""
tail=sub1(r"- Evidence pointers \(full logs under evidence root\):\n(?:.*\n)*?(?=- CHECK independence/evidence note:)", evidence, tail)
text=head+tail.rstrip()+"\n\n<!-- end CHECK handoff -->\n"
assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet n2 written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
