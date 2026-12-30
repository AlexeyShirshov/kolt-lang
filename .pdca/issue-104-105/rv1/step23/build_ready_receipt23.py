#!/usr/bin/env python3
"""Assemble Step 23 READY CHECK receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim +
boundary PLAN verbatim + unchanged complete #104/#105 scout originals
verbatim + cycle brief with two distinct CHECK outputs (step report
104-O4/E5 and separate full-#104 gate; NOT whole-goal, NOT automatic).
Packaging only: verifies status pair hashes/sizes/cmp, plan hash, frozen
candidate pins, original hashes and pending-packet end marker BEFORE
writing; holds on mismatch. Runs no product build/test and no reruns.
Does not modify status/counters/candidate/product."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
OUT=STEP+"/check-receipt-step23-ready.md"
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step23-boundary.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="4b662c7c67b4f411c50fcc4cc5e07f1baf6a6c3e3f6e3801f7282c66cfc2f705"
PAIR_SIZE=891086
SES="ses_d47be6d36ffepTo1w0gEMG56tR"
ATTESTATION="""PRIMARY ATTESTATION — step-23 freeze checkpoint pair (N=23/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4b662c7c67b4f411c50fcc4cc5e07f1baf6a6c3e3f6e3801f7282c66cfc2f705 (identical on both copies, primary-computed)
- cmp exit 0; sizes 891086/891086; mtimes 2026-12-27 21:10:57 +0500 / 21:11:03 +0500.
- Git: HEAD fa6f3bc50 (step 22 ACT closed; server branch verified at same SHA via ls-remote earlier); only status file modified-uncommitted; no step-23 commit yet; no new publication/PR; #105 not opened.

Attested: same current record accessible externally, byte-identical. Binds to 4b662c7c…cfc2f705, superseding b3aba746… pair.

Proceed with independent CHECK of the frozen step-23 candidate — separately judging (a) the final #104 report itself (ABI, frame storage, GO/NO-GO, blockers, integration estimate; report's recommendation as frozen: GO for an isolated prototype, NO-GO for production; indirect call required no extra frame allocations or ABI change in the tested configuration, storage allocated by the chosen target; 39–76 person-days is an integration estimate, not a deadline) and (b) coverage of ALL original #104 requirements. Acceptance of this report alone does not open #105. No commit before acceptance; no push/PR without fresh approval."""
PINS={
 "final-report-104.md":"614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9",
 "do-report-step23.md":"9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594",
 "check-packet-step23-pending-attestation.md":"d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455",
 "verify_step23.py":"c54640dc82df4273c8f89ce2dc5ee97efddbf8f47a7b2c8d0e281beb678dd970",
 "collect_compat23.py":"d84bf3e20f69250ea1a81771ff709242fd94d21786552df36a6976b915142833",
 "open_status23.py":"6786a4fd6389a89a75c6461713ef22aee8fe24ae13b510935ff95b42cbf1aa0a",
 "freeze_status23.py":"7223b569a0f58bdc5a65b6f6334a8951cebb0ab6e03dcad8a930153845279517",
 "copy_checkpoint_freeze23.py":"9b56c0abe66a0890d60c774dcde442d196eb29962411200915f859cf4a76b898",
 "build_packet23.py":"0ae680662cfdd7c82c850387a1f086279c6af7f642919c2fb5d162b34400de8d",
 "logs/verify-step23.log":"c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12",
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
        p=os.path.join(WT+"/.pdca/issue-104-105/rv1",rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"evidence pin {rel}")
    pkt_lines=open(os.path.join(STEP,"check-packet-step23-pending-attestation.md")).read().splitlines()
    if not pkt_lines or pkt_lines[-1]!="<!-- end CHECK handoff -->": errs.append("pending packet end marker")
    freezelog=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step23.log"
    if sha(freezelog)!="ec371aaa8162351a203f7e53e5025b8a029e17385ce4b68aeadace832a8e606f": errs.append("freeze log sha")
    if PAIR_SHA not in open(freezelog).read(): errs.append("freeze log pair sha absent")
    if os.path.exists(OUT): errs.append("ready receipt already exists (hold, do not overwrite)")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    plan_text=open(PLAN).read()
    scout104=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md").read()
    scout105=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md").read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 23 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=23/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.\n")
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
    parts.append("""
## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
""")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 23 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step23-pending-attestation.md` sha256 d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455 preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`).
- TWO DISTINCT CHECK OUTPUTS required by boundary PLAN (do not merge, do not infer one from the other):
  (a) STEP verdict on the frozen final report itself against criteria 104-O4 and 104-E5 (ABI, frame storage for unknown target, matched direct/indirect, sync-vs-coroutine separation, scoped GO/NO-GO, blockers vs risks, 39-76 person-day estimate, observed-vs-static separation, evidence-bound numbers). Recommendation as frozen in the report: GO for an isolated prototype/next backend-design step in the tested envelope, NO-GO for production backend/convention.
  (b) SEPARATE GATE verdict: explicit independent coverage of ALL original #104 requirements (complete original inline above) using earlier accepted evidence where it covers each requirement, including standalone experiment and its limits, behavior and measurements, native handoff, sync baseline, and the new report. If CHECK confirms only (a) or finds a mandatory gap, #105 stays closed.
  This receipt is NOT a campaign whole-goal CHECK (campaign goal also includes #105) and acceptance of the report under (a) does NOT by itself open #105 or imply (b).
- Criteria sources: boundary PLAN inline above (104-O4, 104-E5 for output (a)); complete original #104 inline above (output (b)). Global criteria unchanged (status top-level record).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging dispatch; no new tests/commit/provisioning/remote/publication.
- Evidence root (Step 23): .pdca/issue-104-105/rv1/step23/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 23 only; overlay none (documentary). ONE final #104 report only. No code/build changes, no new product runs, no provisioning. Frozen recommendation: indirect call required no extra frame allocations or ABI change in the tested configuration (storage allocated by the chosen target: coro.alloc -> coro.size(own target) -> malloc -> coro.begin; 40B small / 72B large, align 8); 39-76 person-days is an integration estimate, not a deadline.
- DO claims to judge under (a): (1) Unknown-target storage as above, frame allocs 1.000000/read and 40/72 requested B/read in all 8 Step17 cells; resume already indirect via frame slot; matched within-target comparisons only. Caller-allocated/descriptor scheme, alignment >8, allocation-failure branch stated as untested residuals. (2) Timing Step18 hook-only (no file/libuv): pair medians 54-152ns, timer floor 21ns quantum ~11ns; direct-vs-indirect diffs 0-66ns (<=11 in 10/12), O0>=O2 in 12/12; NO causal attribution either way (fixed order, inter-process episodes). (3) Stack Step19: covered table, entry=covered+UNKNOWN_malloc, destroy=covered+UNKNOWN_free (upper bounds unknown, never zero), observed peaks not worst case, persistent frame separate. (4) Real-read allocations Step20 (O0/direct/small, pooled 300): frame 1x40B/read; other categories 0 within PLT interception coverage only; embedded storage separated (Op 1704B/process, uv_fs_t 440B, buffer cap 64B). (5) LOC Step21 267/858 with CORRECTED worker wording (unmeasured real-read time = neither measured zero nor proven nonzero; frozen Step21 artifact unchanged). (6) Sync baseline Step22 separated: sync_kernel_batch C ABI, native-only medians n=4096 O0 11722 / O2 5872 ns/batch; NO CLR/PInvoke-timing/GC claimed; sync ABI != coroutine ABI. (7) Scoped GO (prototype/design in tested envelope) / NO-GO (production), blockers B1-B5 vs risks R1-R8, estimate 39-76 person-days with row-sum/assumptions/exclusions. (8) Coverage matrix for ALL original #104 with genuine residuals marked (real immediate uv_fs_read rc<0 only injected, cancel race/late-cancel via generated coroutine, alloc failure, align>8, stack upper bounds, causal timing, full real-read time, static checker unimplemented) WITHOUT pre-judging CHECK.
- Counters: Cycle N=23, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step23/). Step 22 closed N=22/r=1/n=1/3 @{HEAD} preserved; outgoing Step 22 writer ses_d47cd6d4bffeOHvZNz1oTGDRJ9 idle/manual, no live handles.
- Defect history: none for Step 23 (no prior CHECK/fix/recurrence in this step). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 23 documentary):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence map / pointers (accepted artifacts by exact ref; full logs under their step evidence roots, not summaries):
  - final-report-104.md §«Карта покрытия исходных требований #104» — row per original requirement bound to accepted evidence; appendix pins below are the evidence-map anchors.
  - step6/ownership-model-104.md sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499 — ownership model OWN-R/OWN-I/OWN-U.
  - step9/observation-step9.md sha256 a61890f2816ff43f8e4329e7092b088ae2f4db553e8106bb8db26b27a3579ed9 — IRBuilder pre/post lowering, verify (104-LLVM-IR-1..3).
  - step11/observation-step11.md sha256 31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f — successful real read (104-NATIVE-RUN-1..4).
  - step12/observation-step12.md sha256 657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7 — immediate injected submit rejection; step13/observation-step13.md sha256 be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238 — async UV_EISDIR; step14/observation-step14.md sha256 0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64 — queued cancel UV_ECANCELED.
  - step15/observation-step15.md sha256 f104105e55356602a464fc053269d2bb4a7d650a5ff595dd3fcaf24a6b224049 — native handoff both hook orderings (104-H1..H3).
  - step16/observation-step16.md sha256 d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0 — O0/O2 direct corrected (104-DIRECT-OPT-1..3).
  - step17/observation-step17.md sha256 9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b — O0/O2 x direct/indirect x small/large matrix, code sizes, spills/elision, frame 1/read 40/72B (104-INDIRECT-MATRIX-1..4).
  - step18/observation-step18.md sha256 6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a — isolated suspend/resume timing, no causal attribution (104-ISO-TIME-1..3).
  - step19/observation-step19.md sha256 798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109 — native stack covered/UNKNOWN (104-STACK-1..3).
  - step20/observation-step20.md sha256 0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f — separated real-read allocations O0/direct/small (104-READ-ALLOC-1..3).
  - step21/observation-step21.md sha256 a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792 — LOC 267/858 + worker caveat (104-LOC-1/104-WORKER-1; wording corrected only in Step23 report).
  - step22/observation-step22.md sha256 f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873 — sync native baseline (104-SYNC-NATIVE-1..3).
  - logs/verify-step23.log — 108/108 PASS recomputation of report numbers against the above; logs/verify-step23-first-failed.log — preserved 106/108 verifier-expectation first pass.
  - logs/compat-step23.log — backward-compatible vs HEAD PASS (status only); logs/task-start-compat-step23.log — cumulative from a35bd10c25993937e578e981adc92c2c908fc7a4 PASS (22 commits, 964 delta paths .pdca-only).
  - ../logs/external-checkpoint-copy-freeze-step23.log — cp/cmp exits 0, both sha256 4b662c7c…cfc2f705, sizes 891086/891086, HEAD/branch recorded; pair attested above (literal).
  - do-report-step23.md — DO summary of claims, limits, evidence exits and boundary.
- Known limits (judge transparently): report numbers are bound to pinned LLVM 14 / libuv 1.43.0 / x86_64-pc-linux-gnu stand and stated denominators; Step18 timing has no causal attribution; Step19 stack has unknown upper bounds (UNKNOWN_malloc/UNKNOWN_free) and is not worst case; Step20 zeros are PLT-coverage-scoped and single-cell; Step21 unmeasured real-read time is neither zero nor proven nonzero; Step22 is native-only (no CLR/PInvoke/GC); static ownership checker is unimplemented (observed lifetimes only); estimate 39-76 person-days is an estimate with stated assumptions/exclusions, not a measurement or deadline. #105 not opened by this step.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text, "check.md incomplete"
    assert plan_text.rstrip() in text, "plan incomplete"
    assert ATTESTATION.rstrip() in text, "attestation missing"
    assert scout104.rstrip() in text, "scout104 incomplete"
    assert scout105.rstrip() in text, "scout105 incomplete"
    assert PAIR_SHA in text and "39–76" in text and "104-O4" in text and "104-E5" in text
    assert "NOT a campaign whole-goal CHECK" in text and "does NOT by itself open #105" in text and "SEPARATE GATE verdict" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    for rel,d in EVIDENCE_PINS.items(): assert d in text, rel
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
