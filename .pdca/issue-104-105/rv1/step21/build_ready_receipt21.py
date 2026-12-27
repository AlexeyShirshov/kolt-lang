#!/usr/bin/env python3
"""Assemble Step 21 READY CHECK receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim
+ boundary PLAN verbatim (overlay none: no overlay sections) + cycle
brief. Packaging only: verifies status pair hashes, plan hash, frozen
candidate pins and pending-packet end marker BEFORE writing; holds on
mismatch. Runs no product build/test and no count/verify/compat rerun.
Does not modify status/counters/product."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
STEP=WT+"/.pdca/issue-104-105/rv1/step21"
OUT=STEP+"/check-receipt-step21-ready.md"
HEAD="7980b0696388473d53adccffede357255027e049"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step21-boundary.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="e2734527f8df2c39799e22105925d61e62a751ba3febd7a89145a1f1487f8dfe"
SES="ses_d47dac4a5ffehHM0Rg3BpDJpVd"
ATTESTATION="""PRIMARY ATTESTATION — step-21 freeze checkpoint pair (N=21/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e2734527f8df2c39799e22105925d61e62a751ba3febd7a89145a1f1487f8dfe (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step21.log`)
- cmp exit 0; sizes 818902/818902; mtimes 2026-12-27 20:40:04 +0500 / 20:40:08 +0500.
- Git: ahead 2 (steps 19–20 local commits, not pushed); only status file modified-uncommitted; no step-21 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to e2734527…1f1487f8dfe, superseding 902370f6… pair.

Proceed with independent CHECK of the frozen step-21 candidate (reproducible hand-written line counts for the selected experiment version: 267 lines IR generator, 858 lines runtime glue, counted separately; report separates control return to the host from worker-thread file-call latency — the hook measurement does not measure the latter; no new builds performed — as reported). No commit before acceptance; no push/PR without fresh approval."""
PINS={
 "observation-step21.md":"a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792",
 "do-report-step21.md":"75290f25bf88fc55db3e6a3e2f5b30022e5bbd016517a66bf7c9554b2df4b094",
 "check-packet-step21-pending-attestation.md":"114640b1f543934cf214c5bf969c53539e78fd64325a379a3e51271fa117cd11",
 "count_loc21.py":"a098df54d14cea54ab2dbcf2dfb959075e8af8890aa04eb7dbec504c8b36ea41",
 "verify_step21.py":"71c0f3fa9ae9e424efcaa04f8715ad3733829c25f9ef15208bdff29d6b96d491",
 "collect_compat21.py":"f8cf2d618f0c690405f7bd8134ff42e04026e07a906d09cf19c5bd07b182d252",
 "build_packet21.py":"4fa7aa378ade8d39b074b7e7ebd881b92b316cb249c3a2567dd8d84a97cc8ffb",
 "open_status21.py":"2e0f5964a070ecc132851b7e76a7ca1262f8182a54ae5b71e758caf2214cfd14",
 "freeze_status21.py":"bc4fadda31366708285f94ea76061549e2eb935b5f310b1e8e790df8188438b3",
 "copy_checkpoint_freeze21.py":"0b3d86ff93d4ac08f7a7b8dc19fb67c9b663328138435828e28d4949d13f080d",
 "loc-manifest21.json":"5f0abf23115046d434e5b0da67b847b750c3e661d1e579df9f893fe8d4ca4be3",
 "logs/count-loc21.log":"8351ce61c811192b533a6611413c77a00cc0d4ab9f0ac8c18bda9b356c410d35",
 "logs/verify-step21.log":"c883a71b54987cba8ebb235f571cae1b37f474816c0ad66740218cf62a6a49a4",
 "logs/compat-step21.log":"05ab3436df3e7110ef3722beac971f3e7ed5b0239b10b4a1d2929ea15aa1f398",
 "logs/task-start-compat-step21.log":"62961c6b2b355352e691bf8e73c3d109e8024bd41c5a66b1f17e999e0bd98e95",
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
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXTERNAL)!=PAIR_SHA: errs.append(f"external sha {sha(EXTERNAL)}")
    if os.path.getsize(STATUS)!=818902 or os.path.getsize(EXTERNAL)!=818902: errs.append("pair sizes")
    if sha(PLAN)!="37932025858f803ea59fe223e7e3494f59f6c5d54a5d9c1a6f6a099ae604aa59": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    pkt_lines=open(os.path.join(STEP,"check-packet-step21-pending-attestation.md")).read().splitlines()
    if not pkt_lines or pkt_lines[-1]!="<!-- end CHECK handoff -->": errs.append("pending packet end marker")
    freezelog=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step21.log"
    if sha(freezelog)!="67fafbd2d3acb88237809f927fb881d8daada82a551092d5add3044f0f211a0f": errs.append("freeze log sha")
    if PAIR_SHA not in open(freezelog).read(): errs.append("freeze log pair sha absent")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 21 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=21/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## PLAN Step 21 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 21 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step21-pending-attestation.md` sha256 114640b1f543934cf214c5bf969c53539e78fd64325a379a3e51271fa117cd11 preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 e2734527f8df2c39799e22105925d61e62a751ba3febd7a89145a1f1487f8dfe, == external copy, cmp exit 0 — attested above)
- Evidence root (Step 21): .pdca/issue-104-105/rv1/step21/
- Form/scope: pdca-incremental campaign issue-104-105, Step 21 only; overlay none (documentary); ONE reproducible report on 104-E4: separated handwritten LOC (IR generator vs runtime glue) for one explicitly specified accepted version of the standalone async experiment #104, plus explanation of how libuv worker-pool file I/O limits interpretation. No new product build/test in this step, no #62 lookup (not needed for this step), no #105 work, no provisioning, no production/normal-build/existing-test changes. Mandatory #104 remainder (ABI conclusions, GO/NO-GO + integration estimate, sync baseline #62) stays open; #105 not opened before #104 completion.
- Pinned configuration (exact): accepted Step 17 O0/direct/small successful real read (host-o0 argv seed=67 warmup=20 measured=100 direct small; uv_fs_read rc=0 LIBUV, callback result=20, exactly one resume/destroy). Same byte-identical O0 ll/o reused by accepted Step 20 (12 copies across step17/step20 runs 001-003 identical to canonical run-001: o0.ll sha256 7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88, o0.o sha256 f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0) — comparability basis: the counted pair is the pair that produced the accepted real-read configuration measured through Step 20.
- Pinned sources (whole accepted files, counted once each): generator `.pdca/issue-104-105/rv1/step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638 (15387 B; one invocation builds one module with both targets+callers+helpers, verify pre/post + CoroEarly/CoroSplit/CoroElide/CoroCleanup); runtime glue `.pdca/issue-104-105/rv1/step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d (39840 B; adapter_submit_read lines 655-680 real uv_fs_read source=LIBUV, call_entry_direct_small line 378, on_read cleanup/resume/destroy). Step 18/19 hosts are NOT the glue pair (hook-only adapter_submit_read, source=HOOK, no uv_fs_read code); Step 20 host20/alloctrace are measurement successors for the same cell — all excluded/shown below.
- Counting rule (DO claims; CHECK judges): unit = physical non-empty code line; comment-only lines excluded; blank/comment/code partition sums to physical; scanner handles //, /* */ and string/char literals; second independent method (nonblank, not //-prefixed) agrees line-by-line on the pinned pair (no /* */ or raw strings in them, verified by counter); anchor partitions sum to each headline. DO-observed (claims): generator 267 code (346 physical, 32 blank, 47 comment-only; largest block makeTarget lambda 111); glue host 858 code (943 physical, 48 blank, 37 comment-only; largest blocks on_read 183, main 158, start_iteration 157). Full partition tables in observation-step21.md and logs/count-loc21.log. Numbers are whole accepted Step 17 file versions, NOT a per-cell minimal slice (generator builds small+large+callers in one module; host runtime-selects modes in one file) — limitation stated in observation; no LOC threshold.
- Measurement inside glue (shown separately, not subtracted): --wrap accounting range lines 60-117 = 50 code lines; tracing-call lines ev(op)=32, std::printf=81, union=113 (overlap ranges); generator errs()/outs() stage lines=11 inside its headline. No glue-minus-measurement total is claimed; per-criterion wording allows helpers explicitly included/excluded/shown separately — here included in whole-file totals and shown separately.
- Exclusions/dedup (DO claims): excluded and shown once each with same rule — step20 host20.cpp 388 (measurement successor), step20 alloctrace.c 308 (probe), step20 probes/worker_probe.cpp 32, step18 host.cpp 386 (hook timing, no libuv), step19 host.cpp 471 (hook stack, no libuv), step15 host.cpp 1319 (predecessor), step9 gen.cpp 211 (predecessor), step11 host.cpp 531 (predecessor); python helpers of step17 (run_matrix/run_gen/verify_step17/probe_wrongseed) shown for scale only. Emitted IR/machine excluded and shown for scale: pre-lowering.ll 295 physical/10751 B sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a, post-lowering.ll 939/46648 B sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551, o0.ll 932/46589 B, o2.ll 280/16070 B (other opt branch), o0.o 7200 B, host-o0 49320 B. Source vs emitted: 267 generator code lines produce that IR (one module containing both targets); output volume is not handwritten cost. Third-party LLVM/libuv/libc code excluded (API-use lines count, library code does not). Dedup scan (size+sha256 under rv1/): each pinned source occurs exactly once (canonical path); identical O0 ll/o copies add 0; predecessors/successors have different hashes (different versions), shown once, never summed.
- Worker-pool caveat + comparability evidence (DO claims; CHECK judges): real-read traces — Step 17 O0/direct/small (120 iterations: submit LIBUV, pending return, callback 20, one resume, one destroy; run log PASS submit_real_libuv/pending_yield/result20/store_true; recomputed_alloc=100 bytes=4000 denominator=100) and Step 20 marks (SUBMIT rc=0, RAMP_RETURN done_before=0, CALLBACK result=20, cleanup once, resume done_after=1, destroy once; 100/run x3, analysis.json frame 100x40B others 0) — prove pending return (control returns to host before callback) + loop-thread completion delivery order only. They do not measure submit-to-callback latency, queue wait, blocking worker call duration, file latency, or the tid executing the read (Step 20 worker-tid PLT absence is bounded to allocation coverage with a positive-control probe; Step 20 time explicitly not measured). Documented mechanism (Context7 /libuv/libuv consulted in DO step before libuv wording): all fs operations run on the threadpool (default size 4, UV_THREADPOOL_SIZE, blocking functions inside pool, loop notified); installed libuv 1.43.0, so io_uring handoff described for >=1.45 (default reverted >=1.49) is NOT claimed for this stand; Step 20 disasm anchor queue node @req+0x168 labeled inference there. Hook traces isolate suspend/resume only: Step 18 same generated variants with hook-only adapter_submit_read (source=HOOK, libuv_called=0, no -luv; LIBUV_CALLED_TOTAL=0 per cell; TIMING 20000 lines/run all submit_source=3/done_before=0/done_after=1/result_valid=1; O0/direct/small median pair 64 ns entry 32/resume 32 x3 runs, timer floor 21 ns quantum ~11 ns) and Step 15 both native-hook orderings exit 0 kind no-libuv-read x3 runs. Observation separates three quantities in a table: (1) pending-return/delivery order (observed, real), (2) hook suspend/resume pair (observed, no I/O), (3) full real-read time queue+worker-I/O+delivery (NOT measured — no value stated). Completion delivery is not I/O latency; the hook measurement does not measure worker-thread file-call latency; unmeasured queue/file/worker effects are not written as zero and not attributed to LLVM.
- Semantic (source/evidence-bound) check beyond mechanical counts (DO claims): verify_step21 45/45 PASS recomputes headline by second method, re-pins accepted CHECK reports/observations of Steps 15/17/18/19/20, parses Step 17 journal cell, Step 20 analysis.json x3, Step 18 TIMING x3 runs + host18 code lines contain no uv_fs_read call, Step 15 hook orderings x3 — all in place, no reruns, no rebuilds.
- Counters (from status): Cycle N=21, Plan revision r=1, Attempt n=1/3, contract rv1. Step 20 closed N=20/r=1/n=1/3 (ACT completed, accepted, commit 7980b0696388473d53adccffede357255027e049); Steps 1-20 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: Step 21 candidate — none (no prior CHECK/fix/recurrence in this step; count 28/28, verify 45/45 first passes). Campaign defect history (incl. closed Step 16/17/18 keys) preserved in status.
- Criteria sources (exact refs): Step 21 boundary PLAN `.pdca/issue-104-105/rv1/plan-step21-boundary.md` sha256 37932025858f803ea59fe223e7e3494f59f6c5d54a5d9c1a6f6a099ae604aa59 (104-LOC-1, 104-WORKER-1, from 104-E4; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 20 @7980b0696388473d53adccffede357255027e049 (`step20/src/host20.cpp` sha256 3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7; `step20/observation-step20.md` sha256 0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f; `step20/check-report-step20-accepted.md` sha256 cc3df2db9c59f5b9b53a6c400bf6373ad40c0e7181162bce8ab38b3b093bad5d) and Step 17 pair above (pre sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; post sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551); Step 18 host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; Step 19 host sha256 42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721; Step 15 host sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9. Boundary pair for this step sha256 902370f69ca3a691ace46fea841fc7f95fe7a836f3ab773ac6864de7231802c1 (cmp exit 0, 799897/799897; log `../logs/external-checkpoint-copy-boundary-step21.log`), superseded as current record by the attested freeze pair above. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen candidate (Step 21, documentary; sources are accepted Step 17 files counted in place, no candidate product files changed):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/count-loc21.log — 28/28 PASS (exit 0): pins, headline counts by two methods, partitions, excluded C/C++ counts, python scale counts, emitted IR table, dedup scan (one copy each), O0 byte identity x12; no product build/test executed by the counter.
  - logs/verify-step21.log — 45/45 PASS (exit 0): accepted pins (Steps 15/17/18/19/20 CHECK+observations), manifest recount vs observation, Step 17 journal cell parse (variant=o0 mode=direct target=small recomputed_alloc=100 recomputed_bytes=4000), Step 20 analysis.json x3 (frame 100/4000 same both definitions context only), Step 18 TIMING parse x3 runs (20000/run, all HOOK, LIBUV_CALLED_TOTAL=0 x8/run) + host18 code lines contain no uv_fs_read, Step 15 both hook orderings x3 runs; no reruns.
  - logs/compat-step21.log — backward-compatible vs HEAD 7980b0696...: exit 0 PASS, touches confined to status + step21/, no test/src/production touches, accepted Step 9/10/15/17/18/19/20 product hashes unchanged; existing tests not rerun (none changed; JDK/full gate not claimed; documentary step runs no product build/test).
  - logs/task-start-compat-step21.log — cumulative from a35bd10c...: exit 0 PASS; 20 commits (Steps 1-20); 863 tracked paths confined to .pdca/, no violations.
  - `../logs/external-checkpoint-copy-freeze-step21.log` — cp/cmp exits 0, both sha256 e2734527...1f1487f8dfe, sizes 818902/818902, HEAD/branch recorded; pair attested above (literal).
  - observation-step21.md / do-report-step21.md — pinned configuration and why this pair, counting rule + headline/partition tables, measurement-shown-separately note, exclusions/dedup/emitted tables, worker caveat with delivery-vs-latency table, semantic check, reproduction, limits/remainder.
  - DO method note: technical-documentation skill applied (reader/scope first, key results upfront, headed tables); Context7 (/libuv/libuv) consulted before libuv API facts in the DO step, version-bounded to installed 1.43.0 as above.
  - Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
  - Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47dac4a5ffehHM0Rg3BpDJpVd. CHECK independence is the driver's to verify from trusted run metadata.
  - Known limits: LOC numbers bounded to pinned Step 17 file versions + stated rule (not campaign total, not per-cell slice, not generated-output equivalence; comment-only lines 47+37 excluded by the unit); measurement/tracing inside glue shown separately, not subtracted (no alternative total claimed); worker caveat quantifies no threadpool/file latency (full read time unmeasured); results bound to the accepted artifacts/toolchain of Steps 17-20 as pinned. ABI conclusions/GO-NO-GO/integration estimate and sync baseline #62 remain #104 remainder; #105 not opened.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION.rstrip() in text
    assert PAIR_SHA in text
    for n,d in files.items(): assert d in text, n
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
