#!/usr/bin/env python3
"""Assemble Step 23 READY RECHECK receipt (corrective n=2) after primary
attestation of the corrective freeze pair. Includes: literal primary
attestation verbatim + complete check.md verbatim (overlay none) +
boundary PLAN verbatim + complete unchanged #104/#105 scout originals
verbatim + prior two-scope CHECK r1 verbatim + cycle brief (two separate
verdicts; NOT whole-campaign; #105 not auto-opened). Packaging only:
verifies pair hashes/sizes/cmp, plan hash, corrected candidate pins,
original/prior-CHECK hashes BEFORE writing; holds on mismatch. No status,
candidate, counter, test, commit or remote changes; no reruns."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
RV=WT+"/.pdca/issue-104-105/rv1"
OUT=STEP+"/check-receipt-step23-recheck-ready.md"
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
PLAN=RV+"/plan-step23-boundary.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="618ad3493e247a19afd2e20f825b7a47f31a525052a9a8d620cf53c8e661fdf4"
PAIR_SIZE=900966
SES="ses_d47be6d36ffepTo1w0gEMG56tR"
ATTESTATION="""PRIMARY ATTESTATION — step-23 corrective-attempt checkpoint pair (N=23/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 618ad3493e247a19afd2e20f825b7a47f31a525052a9a8d620cf53c8e661fdf4 (identical on both copies, primary-computed)
- cmp exit 0; sizes 900966/900966; mtimes 2026-12-27 21:19:41 +0500 / 21:19:48 +0500.
- Git: only status file modified-uncommitted; no step-23 commit yet; no new publication/PR; #105 closed.

Attested: same current record accessible externally, byte-identical. Binds to 618ad349…661fdf4, superseding 4b662c7c… pair.

Proceed with recheck of step 23 (corrective attempt n=2/3), preserving the two separate verdicts — (a) final report acceptance, (b) full #104 requirement coverage: report corrected from saved traces (frame release via destroy vs .cleanup role described separately, no O2-merger claim withdrawn-in; yield-confirmation rule now distinguishes an awaiting frame from an already-completed frame after immediate rejection, which may be destroyed without yield confirmation); code, IR and raw traces unchanged; report verification 117/117 as reported. No commit before acceptance; no push/PR without fresh approval; #105 stays closed until both verdicts accept."""
PINS={
 "final-report-104.md":"d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8",
 "do-report-step23.md":"88f09768db2967bf3598be8d0f6c452e3139752c69555ba7475fac2fe0b9bcfd",
 "check-report-step23-r1.md":"b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19",
 "check-packet-step23-corrective-pending-attestation.md":"70515aca8c575c9ac24fad36e019cc886ea9473931c44a778faf4a3874d81d0a",
 "check-packet-step23-pending-attestation.md":"d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455",
 "check-receipt-step23-ready.md":"fdbc61ae367d5c95d1f641d736e2ea5b5843b4ccbefb82bbbcbff004360b82c3",
 "final-report-104-n1-superseded.md":"614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9",
 "do-report-step23-n1-superseded.md":"9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594",
 "verify_step23.py":"b8945739aba5364d739ed2d6e47c689df3dc9ee2c2d8646f60e0477d70a4db47",
 "advance_status23.py":"248289c567d9447e21e78849147ac40ee3d21cf12d31ac3cb059fbe5e9e47de2",
 "freeze_corrective_status23.py":"9c85fac68d6d72d8e7916df6cc45197d1c03a49c7b5cfb339791e2a6b08e9558",
 "copy_checkpoint_correct23.py":"fe7e34bc23eeadeb125953310323bd58e852d545597330ad9b0dd8c4174ef45c",
 "build_corrective_packet23.py":"68cde49861d5ae6eaf2dac16327609ef80f9ceb42a0343865aef46a3469793ac",
 "logs/verify-step23.log":"cbc0831f544ddb36e51d6d491aa24dd3a34d887b327359b6da05b5bd0edfb0ac",
 "logs/verify-step23-n1.log":"c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12",
 "logs/verify-step23-first-failed.log":"aae51526c7c71f50606433e155408e67bf4e75d9f8220cdd749aca827962360b",
 "logs/compat-step23.log":"9b54c44477a865e39c49f252a0967c3ed0c06ea54ac89585e6149106179bfddf",
 "logs/task-start-compat-step23.log":"07995a34680a02d4cdfc75e95ae20b110541e32145acf45cfab2da9455763eb5",
}
REFS={
 ".pdca/issue-104-105/rv1/check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 ".pdca/issue-104-105/rv1/scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 ".pdca/issue-104-105/rv1/scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
EVIDENCE_PINS={
 "step6/ownership-model-104.md":"404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499",
 "step9/observation-step9.md":"a61890f2816ff43f8e4329e7092b088ae2f4db553e8106bb8db26b27a3579ed9",
 "step11/observation-step11.md":"31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f",
 "step12/observation-step12.md":"657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7",
 "step13/observation-step13.md":"be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238",
 "step14/observation-step14.md":"0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64",
 "step15/observation-step15.md":"f104105e55356602a464fc053269d2bb4a7d650a5ff595dd3fcaf24a6b224049",
 "step16/observation-step16.md":"d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0",
 "step17/observation-step17.md":"9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b",
 "step18/observation-step18.md":"6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a",
 "step19/observation-step19.md":"798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109",
 "step20/observation-step20.md":"0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f",
 "step21/observation-step21.md":"a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792",
 "step22/observation-step22.md":"f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873",
}
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    cmp_rc=subprocess.run(["cmp",STATUS,EXTERNAL],cwd=WT,capture_output=True,text=True).returncode
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if cmp_rc!=0: errs.append(f"cmp exit {cmp_rc}")
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXTERNAL)!=PAIR_SHA: errs.append(f"external sha {sha(EXTERNAL)}")
    if os.path.getsize(STATUS)!=PAIR_SIZE or os.path.getsize(EXTERNAL)!=PAIR_SIZE: errs.append("pair sizes")
    if sha(PLAN)!="78ffc47f1a3b102012f530aef86ecb36c3e2faa6e0978eeda632ee64475076ed": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    for rel,h in REFS.items():
        p=os.path.join(WT,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"ref {rel}")
    for rel,h in EVIDENCE_PINS.items():
        p=os.path.join(RV,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"evidence pin {rel}")
    pkt_lines=open(os.path.join(STEP,"check-packet-step23-corrective-pending-attestation.md")).read().splitlines()
    if not pkt_lines or pkt_lines[-1]!="<!-- end CHECK handoff -->": errs.append("corrective packet end marker")
    freezelog=RV+"/logs/external-checkpoint-copy-corrective-step23.log"
    if sha(freezelog)!="16798952ee8e35ffe0477dc6c3389b98c915e607dd66f055d757d213b7aeebd1": errs.append("corrective freeze log sha")
    if PAIR_SHA not in open(freezelog).read(): errs.append("freeze log pair sha absent")
    if os.path.exists(OUT): errs.append("recheck receipt already exists (hold, do not overwrite)")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    plan_text=open(PLAN).read()
    scout104=open(RV+"/scout-issue-104.md").read()
    scout105=open(RV+"/scout-issue-105.md").read()
    prior=open(os.path.join(STEP,"check-report-step23-r1.md")).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 23 RECHECK READY (corrective n=2, freeze pair attested by primary)\n")
    parts.append("READY for independent recheck: the corrective freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original/prior-CHECK hashes before assembling this receipt (mismatch would hold packaging). Counters N=23/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## PLAN Step 23 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Original #104 (complete, unchanged verbatim: scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487)\n\n")
    parts.append(scout104.rstrip()+"\n")
    parts.append("\n## Original #105 (complete, unchanged verbatim: scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54)\n\n")
    parts.append(scout105.rstrip()+"\n")
    parts.append("\n## Prior CHECK r1 — two-scope verdict (complete, verbatim: check-report-step23-r1.md sha256 b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19)\n\n")
    parts.append(prior.rstrip()+"\n")
    parts.append("""
## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
""")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 23 CORRECTIVE candidate at n=2/3, READY for recheck (corrective freeze pair attested above; corrective pending packet `check-packet-step23-corrective-pending-attestation.md` sha256 70515aca8c575c9ac24fad36e019cc886ea9473931c44a778faf4a3874d81d0a preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; n=1 pending packet and n=1 ready receipt also preserved unchanged).
- TWO DISTINCT VERDICTS required (do not merge, do not infer one from the other; NOT a campaign whole-goal CHECK):
  (a) STEP verdict on the corrected final report itself against criteria 104-O4 and 104-E5 (ABI, frame storage for unknown target, matched direct/indirect, sync-vs-coroutine separation, scoped GO/NO-GO, blockers vs risks, 39-76 person-day estimate, observed-vs-static separation, evidence-bound numbers, and the two corrected claims below).
  (b) SEPARATE GATE verdict: explicit independent coverage of ALL original #104 requirements (complete original inline above) using earlier accepted evidence where it covers each requirement, including standalone experiment and its limits, behavior and measurements, native handoff, sync baseline, and the corrected report. If recheck confirms only (a) or finds a mandatory gap, #105 stays closed.
  Acceptance of the report under (a) does NOT by itself open #105 or imply (b); #105 stays closed until both verdicts accept (and a planner boundary decision opens it).
- Prior CHECK and exact fix history (judge the corrections against these keys):
  - CHECK r1 at N=23/r=1/n=1/3 `not accepted` both scopes (verbatim section above, ses_d47b962c1ffesih9R5a2mPF7sb): findings `104-O4/outlined-cleanup-attribution` and `104-E5/terminal-destroy-guard` (also 104-ST4), both confirmed substantial.
  - History verified before correction: both Step23 keys first occurrence at Step 23 (grep count 0 in status before corrective write, no prior fix/recurrence for either key); Step 17 stable key `104-INDIRECT-MATRIX-3/retained-state-attribution` is DISTINCT (first there at n=1, fix 1 applied at Step 17 n=2, recurrence refuted at recheck; cleanup-merge wording was secondary in that fix, not this key). No confirmed same-key recurrence -> no hold applied. Outgoing n=1 preserved; attempt advanced 1/3 -> 2/3 only when substantive correction started (status Step 23 record + progress rows, defect-history rows for both keys in status Step 23 §Defect history).
  - Fix 1 (`104-O4/outlined-cleanup-attribution`): corrected cleanup/destroy attribution from saved facts only — live-block release is in the destroy path (`dyn.free` -> `@free(block)`, step9 post:212,302); separate outlined `.cleanup` calls `@free(null)` (post:398) and does not free the live block; at O2 the separate `.cleanup` body is absent as a symbol and `.destroy` is observably simplified, with NO merger/elision mechanism claimed. Swept across entry-point table, storage section, allocation-elision bullet, handoff section and coverage matrix.
  - Fix 1 (`104-E5/terminal-destroy-guard`, also 104-ST4): unqualified "no destroy when yield_confirmed=false / adapter enforces on executed paths" removed. Corrected rule distinguishes an AWAITING (pending) frame — no resume/entry/destroy before yield confirmation, incl. yield_confirmed=false for such a frame — from an ALREADY-COMPLETED frame after immediate rejection (final suspend nulled ResumeFn, done=1 at ramp return with yield_confirmed=0), which may be destroyed exactly once without yield confirmation (step12 seq 12-15; model state completed -> destroyed, step6). Model wording vs runtime behaviour now stated explicitly; no runtime defect is claimed by the trace. Swept across lifetime bullets, invariant paragraph, handoff yield point and coverage matrix rows (intrinsics/ownership/immediate-failure).
- Saved runtime proof (exact refs, unchanged; judge corrections against these, no reruns performed or needed):
  - step9/observation-step9.md:112-117,126 — dyn.free in resume/destroy bodies calls `@free(block)` (post:212,302); cleanup function `@free(null)` (post:398) literally as printed by lowering, not interpreted as freeing a live block; generator-side `coro.free` + conditional `@free` form from pre-IR carried into outlined bodies.
  - step12/observation-step12.md:107-124,144-171 — reject trace seq: submit rc=-22 INJECTED (no libuv call) -> generated cleanup/publish/store(false) -> `suspend_read_returned(done=1)` -> `terminal_submit_rejected_detected(done=1, yield_confirmed=0, resume_count=0, read_callback_count=0)` -> destroy_begin/destroy_end same handle exactly once -> buffer reusable; final suspend (ResumeFn nulled, post:90-91) distinguished from pending by observation.
  - step17/observation-step17.md:94-129,214-228 — matrix scope incl. `.cleanup` when a separate body exists; at O2 no separate `.cleanup` body as symbol (observed absence, mechanism not claimed — corrective finding there was retained-state attribution under the distinct Step17 key); runtime frame free matched in destroy window, 1 alloc/read all cells.
  - step16/observation-step16.md (O2 `.destroy` simplified to tail free observed) and step15/observation-step15.md (two yield phenomena: ramp return done=0 vs host yield_confirmed record; helpers/frame ownership) — cited in corrected report without widening claims.
  - step6/ownership-model-104.md — state machine incl. `completed → destroyed`, OWN-R/OWN-I/OWN-U separation (checker invariants are future work; pending/completed distinction now required in their formulation).
- Unchanged substance to re-judge under (a)/(b) (correction was report-only; code, IR and raw traces unchanged; report verification 117/117 as reported): callee-allocated storage 40/72B align8 with indirect requiring no extra frame allocations or ABI change in the tested configuration (matched within-target O0/O2 direct/indirect); sync C ABI separated and native-only (no CLR/PInvoke/GC claimed); Step18 timing descriptive only (hook, timer floor 21ns quantum ~11ns, no causal attribution); Step19 stack covered values + UNKNOWN_malloc/UNKNOWN_free without upper bounds, not worst case; Step20 zeros within PLT interception coverage for O0/direct/small only; Step21 LOC 267/858 with corrected unmeasured wording (neither measured zero nor proven nonzero); scoped GO for isolated prototype / NO-GO for production; estimate 39-76 person-days is an integration estimate with assumptions/exclusions, not a deadline.
- Criteria sources: boundary PLAN inline above (104-O4, 104-E5 for output (a)); complete original #104 inline above (output (b)). Global criteria unchanged (status top-level record).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging dispatch; no new tests/reruns/commit/provisioning/remote/publication.
- Evidence root (Step 23): .pdca/issue-104-105/rv1/step23/.
- Counters: Cycle N=23, Plan revision r=1, Attempt n=2/3, contract rv1. Step 22 closed preserved; outgoing Step 22 writer idle/manual (recorded at boundary). Defect history (exact): Step23 keys above (fixes applied at n=2, recheck pending); Step17 key distinct, closed with recurrence refuted — full rows in status Step 23 §Defect history and campaign history.
- Git policy (frozen for this dispatch): NO commit before independent recheck acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after recheck (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen corrected candidate (Step 23, n=2):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence map / pointers (accepted artifacts by exact ref; full logs under their step evidence roots, not summaries):
  - final-report-104.md §«Карта покрытия исходных требований #104» (as corrected) — row per original requirement bound to accepted evidence; appendix pins in the report are the evidence-map anchors.
  - step6/ownership-model-104.md sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499 — ownership model OWN-R/OWN-I/OWN-U, completed -> destroyed state.
  - step9/observation-step9.md sha256 a61890f2816ff43f8e4329e7092b088ae2f4db553e8106bb8db26b27a3579ed9 — IRBuilder pre/post lowering (runtime proof for cleanup fix: post:212,302 vs post:398).
  - step11/observation-step11.md sha256 31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f — successful real read; step12/observation-step12.md sha256 657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7 — injected reject terminal trace (runtime proof for guard fix: done=1, yield_confirmed=0, destroy once, seq 12-15); step13/observation-step13.md sha256 be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238 — async UV_EISDIR; step14/observation-step14.md sha256 0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64 — queued cancel UV_ECANCELED.
  - step15/observation-step15.md sha256 f104105e55356602a464fc053269d2bb4a7d650a5ff595dd3fcaf24a6b224049 — native handoff both hook orderings, yield points.
  - step16/observation-step16.md sha256 d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0 — O0/O2 direct corrected; O2 destroy simplification observed.
  - step17/observation-step17.md sha256 9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b — matrix, code sizes, spills/elision, frame 1/read 40/72B; corrective section on cleanup-absence language under the distinct Step17 key.
  - step18/observation-step18.md sha256 6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a — isolated suspend/resume timing, no causal attribution.
  - step19/observation-step19.md sha256 798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109 — native stack covered/UNKNOWN.
  - step20/observation-step20.md sha256 0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f — separated real-read allocations O0/direct/small.
  - step21/observation-step21.md sha256 a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792 — LOC 267/858 + worker caveat (wording corrected only in Step23 report).
  - step22/observation-step22.md sha256 f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873 — sync native baseline.
  - logs/verify-step23.log — 117/117 PASS at n=2 (prior 108 + 9 corrective checks); logs/verify-step23-n1.log — preserved n=1 verifier PASS against superseded snapshot; logs/verify-step23-first-failed.log — preserved n=1 first pass 106/108.
  - logs/compat-step23.log — backward-compatible vs HEAD PASS (status only, n=1 basis preserved; verifier rechecked tracked diff at n=2); logs/task-start-compat-step23.log — cumulative from a35bd10c25993937e578e981adc92c2c908fc7a4 PASS (22 commits, 964 delta paths .pdca-only).
  - ../logs/external-checkpoint-copy-freeze-step23.log — n=1 freeze copy (pair 4b662c7c…); ../logs/external-checkpoint-copy-corrective-step23.log — corrective copy cp/cmp exits 0, both sha256 618ad349…661fdf4, sizes 900966/900966, HEAD/branch recorded; pair attested above (literal).
  - do-report-step23.md — corrective DO summary: provenance/fix history, corrections, evidence exits and boundary.
- Known limits (judge transparently): corrections are report-only from saved traces (no reruns); Step18 timing has no causal attribution; Step19 stack upper bounds unknown (UNKNOWN_malloc/UNKNOWN_free), not worst case; Step20 zeros are PLT-coverage-scoped and single-cell; Step21 unmeasured real-read time is neither zero nor proven nonzero; Step22 is native-only (no CLR/PInvoke/GC); static ownership checker unimplemented (observed lifetimes only, with pending/completed distinction now stated); estimate 39-76 person-days is an estimate, not a deadline. #105 not opened by this step.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text, "check.md incomplete"
    assert plan_text.rstrip() in text, "plan incomplete"
    assert scout104.rstrip() in text, "scout104 incomplete"
    assert scout105.rstrip() in text, "scout105 incomplete"
    assert prior.rstrip() in text, "prior CHECK r1 incomplete"
    assert ATTESTATION.rstrip() in text, "attestation missing"
    assert PAIR_SHA in text and "39–76" in text and "117/117" in text
    assert "104-O4/outlined-cleanup-attribution" in text and "104-E5/terminal-destroy-guard" in text
    assert "104-INDIRECT-MATRIX-3/retained-state-attribution" in text
    assert "@free(null)" in text and "done=1" in text and "yield_confirmed=0" in text and "completed -> destroyed" in text
    assert "NOT a campaign whole-goal CHECK" in text and "does NOT by itself open #105" in text and "SEPARATE GATE verdict" in text
    assert "stays closed until both verdicts accept" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    for rel,d in EVIDENCE_PINS.items(): assert d in text, rel
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
