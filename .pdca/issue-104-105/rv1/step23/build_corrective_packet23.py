#!/usr/bin/env python3
"""Assemble Step 23 CORRECTIVE (n=2) PENDING-attestation CHECK packet:
complete check.md verbatim + boundary PLAN verbatim + cycle brief
(recheck of corrected report; two-scope verdict required again).
NOT a ready receipt: corrective freeze status write and external
checkpoint copy happen after this packet in the same dispatch.
Verifies corrected candidate pins BEFORE writing; holds on mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
OUT=STEP+"/check-packet-step23-corrective-pending-attestation.md"
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step23-boundary.md"
SES="ses_d47be6d36ffepTo1w0gEMG56tR"
PINS={
 "final-report-104.md":"d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8",
 "do-report-step23.md":"88f09768db2967bf3598be8d0f6c452e3139752c69555ba7475fac2fe0b9bcfd",
 "check-report-step23-r1.md":"b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19",
 "final-report-104-n1-superseded.md":"614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9",
 "do-report-step23-n1-superseded.md":"9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594",
 "check-packet-step23-pending-attestation.md":"d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455",
 "check-receipt-step23-ready.md":"fdbc61ae367d5c95d1f641d736e2ea5b5843b4ccbefb82bbbcbff004360b82c3",
 "verify_step23.py":"b8945739aba5364d739ed2d6e47c689df3dc9ee2c2d8646f60e0477d70a4db47",
 "logs/verify-step23.log":"cbc0831f544ddb36e51d6d491aa24dd3a34d887b327359b6da05b5bd0edfb0ac",
 "logs/verify-step23-n1.log":"c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12",
 "logs/verify-step23-first-failed.log":"aae51526c7c71f50606433e155408e67bf4e75d9f8220cdd749aca827962360b",
 "logs/compat-step23.log":"9b54c44477a865e39c49f252a0967c3ed0c06ea54ac89585e6149106179bfddf",
 "logs/task-start-compat-step23.log":"07995a34680a02d4cdfc75e95ae20b110541e32145acf45cfab2da9455763eb5",
 "advance_status23.py":"248289c567d9447e21e78849147ac40ee3d21cf12d31ac3cb059fbe5e9e47de2",
}
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="78ffc47f1a3b102012f530aef86ecb36c3e2faa6e0978eeda632ee64475076ed": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK packet — Step 23 CORRECTIVE n=2 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: corrective freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready recheck receipt is issued before primary attestation. Corrected candidate pinned by sha256 below.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## PLAN Step 23 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 23 CORRECTIVE candidate at n=2/3, PENDING primary attestation of the corrective freeze checkpoint pair (do not dispatch recheck from this packet alone; ready recheck receipt follows attestation).
- Previous CHECK: r1 at N=23/r=1/n=1/3 `not accepted` (two scopes: step report 104-O4/104-E5 unmet; full gate #104 not accepted, 104-ST4/104-E5/104-O4 unmet, all other original IDs met), pinned verbatim `check-report-step23-r1.md` sha256 b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19 (ses_d47b962c1ffesih9R5a2mPF7sb). Route CHECK -> DO report-only correction; no reruns.
- Defect keys (first fixes at Step 23): `104-O4/outlined-cleanup-attribution` and `104-E5/terminal-destroy-guard` (also 104-ST4), both first occurrence at Step 23 n=1, no prior fix. Provenance: Step 17 stable key `104-INDIRECT-MATRIX-3/retained-state-attribution` is DISTINCT (first there, fix 1 applied at Step 17 n=2, recurrence refuted at recheck); cleanup-merge wording was secondary in that fix, not this key. No confirmed same-key recurrence -> no hold; correction proceeded at n=2 with outgoing n=1 preserved.
- Corrections to judge (accepted saved facts only; no code/IR/objects/raw-log changes, no new runs): (1) cleanup attribution — live-block free is in destroy path (`dyn.free` -> `@free(block)`, step9 post:212,302); separate outlined `.cleanup` calls `@free(null)` (post:398) and does not free the live block; at O2 separate `.cleanup` body absent as symbol and `.destroy` simplified, mechanism (merger/elision/other lowering decision) NOT claimed; allocation elision none (malloc retained, 1 alloc/read). Sweep across entry table, storage section, allocation-elision bullet, handoff section and coverage matrix. (2) terminal destroy guard — unqualified "no destroy when yield_confirmed=false / adapter enforces on executed paths" removed. Corrected distinction: no resume/entry/destroy into an active or not-yet-confirmed PENDING frame (incl. yield_confirmed=false for such a frame); a completed frame (done=1 after final suspend, ResumeFn nulled) transitions completed -> destroyed without pending-yield confirmation. Step12 reject trace: ramp returned done=1, yield_confirmed=0, resume_count=0, same frame destroyed exactly once, no callback/resume (seq 12-15) — runtime trace shows no defect, it refutes only the unqualified invariant wording. Model (step6) vs runtime now stated explicitly; future checker must carry pending/completed distinction. Sweep across lifetime bullets, invariant paragraph, handoff yield point and coverage matrix (ST4/immediate-failure/intrinsics rows).
- Unchanged substance (recheck unless CHECK finds otherwise): callee-allocated storage 40/72B align8, indirect no extra alloc/ABI in tested config (matched within-target), sync C ABI separated/native-only, Step18 no causal timing, Step19 UNKNOWN upper bounds/not worst case, Step20 PLT-coverage-scoped zeros single-cell, Step21 corrected unmeasured wording (neither zero nor proven nonzero), scoped GO (prototype) / NO-GO (production), estimate 39-76 person-days (estimate, not deadline).
- TWO DISTINCT OUTPUTS still required from recheck (per PLAN): (a) step verdict on corrected report vs 104-O4/104-E5; (b) separate explicit gate verdict on ALL original #104 requirements. Not campaign whole-goal CHECK; (a) alone does not open #105 and does not imply (b). #105 remains closed until gate (b) is separately accepted by CHECK and opened by planner decision.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487, `.pdca/issue-104-105/rv1/scout-issue-105.md` sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54 (exact refs; complete texts inline in the n=1 ready receipt preserved unchanged).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 23): .pdca/issue-104-105/rv1/step23/.
- Counters (from status): N=23, r=1, n=2/3 (corrective advance recorded at correction start); contract rv1. Outgoing n=1 preserved; Step 22 closed preserved. Defect history: the two Step23 keys (first fix in progress -> applied at this freeze), Step17 key distinct/closed preserved in status.
- Git policy: no commit before independent recheck acceptance; no push/PR/fetch/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen corrected candidate pins (sha256):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers:
  - logs/verify-step23.log — 117/117 PASS at n=2 (108 n=1 checks + 9 corrective checks: merger/cleanup-free/unqualified-guard phrases absent; free(null)/dyn.free/done=1/yield_confirmed=0/completed->destroyed present and source-bound).
  - logs/verify-step23-n1.log — preserved n=1 verifier PASS (108/108) against superseded report snapshot.
  - logs/compat-step23.log, logs/task-start-compat-step23.log — n=1 compat PASS preserved (same HEAD/tracked-status basis; verifier rechecked tracked diff at n=2).
  - final-report-104-n1-superseded.md / do-report-step23-n1-superseded.md — preserved outgoing snapshots (hashes in pins).
  - check-receipt-step23-ready.md — n=1 ready receipt preserved unchanged (attested n=1 pair; superseded as candidate binding by this corrective freeze, not edited).
  - final-report-104.md / do-report-step23.md — corrected candidate and DO summary with provenance.
- CHECK independence/evidence note: candidate frozen at n=2; recheck must judge both scopes again on this corrected candidate; any CHECK-directed observation recorded under this evidence root, candidate unchanged unless CHECK routes a further defect.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for n,d in files.items(): assert d in text, n
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
