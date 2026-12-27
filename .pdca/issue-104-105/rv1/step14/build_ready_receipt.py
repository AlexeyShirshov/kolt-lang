#!/usr/bin/env python3
"""Assemble Step 14 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies attested freeze pair, frozen PLAN, exact originals
and frozen candidate hashes before writing; on any mismatch exits 1 writing
nothing (hold). Status/candidate read-only; no tests run here.
Includes complete check.md verbatim + pdca-coder sections for Step 14
verbatim + frozen-plan/original refs + source-bound native-cancel evidence
(incl. success/reject/async controls) + literal PRIMARY ATTESTATION supplied
by the driver."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP14=os.path.join(RV1,"step14")
OUT=os.path.join(STEP14,"check-receipt-step14-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_PAIR_SHA256="a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4"
PLAN_SHA256="10c4dd5c1ba7a7ecea0bb704139625493e45c6b6139f721714b6adb787afc506"
EXPECTED={
 "src/host.cpp":"93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b",
 "build/run-001/host":"b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8",
 "build/run-002/host":"b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8",
 "build/run-003/host":"b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8",
 "build/run-001/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "build/run-002/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "build/run-003/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "observation-step14.md":"0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64",
 "do-report-step14.md":"83165f68ba1c87a9cd8b89a95b1e65909287e462a2e38c6c07127062925a2cd2",
 "check-packet-step14-pending-attestation.md":"62f024426d39a237d1c16373ccce9df574576570534f94aa60313e9f7e8c9f0b",
 "logs/run-step14-run-001.log":"0a7f0161603b2dc4147825ac7bf7967eb35f4099b91bffdfdeb1c33005b4a093",
 "logs/run-step14-run-002.log":"e114d62fbd3f3749cc1b0a21bd1870f3bb20d8c51d60f80fc059ae790c354620",
 "logs/run-step14-run-003.log":"14d454ff0c881d952befebb9e8f610d87c449563744c2938cfa03405d3f7f474",
 "logs/probe-asan-step14.log":"64b82b60a49b72036503f96630cd7492b1fa4b27328af5de89d4f8f2096c235b",
 "logs/verify-step14.log":"5898c151c52f011f552c2f9250e526b75eb2bb4799cfe33f66ae48aec257864f",
 "logs/verify-step14-first-failed.log":"3e21891ddf521850246b1c0de5ce46f9d270ab87967c41322bb91e8729f81911",
 "logs/compat-step14.log":"0391aa245a22cc837da8d742d940cff33f770fa1ecedf6116ac2021fca848a43",
 "logs/task-start-compat-step14.log":"ce03814478ed3d0bdd722bf7c57a3e82fe5b699f70833063f62ccf711ddc776c",
}
EXPECTED_RV1={
 "check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 "scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 "scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
 "plan-step14-boundary.md":"10c4dd5c1ba7a7ecea0bb704139625493e45c6b6139f721714b6adb787afc506",
 "step10/obj/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
 "step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
 "step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df",
 "step13/src/host.cpp":"7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7",
 "step13/check-report-step13-accepted.md":"680112da0ad89e604bb039f4bc39457cedc021a02df3ec40f703ee6925fbd84f",
 "step13/retrospective-step13.md":"3cc26545a686b56bca415d2b46dbe211434697fdefbe15788ed996b195f65f72",
 "step5/src/host.cpp":"d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-14 freeze checkpoint pair (N=14/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step14.log`)
- cmp exit 0; sizes 508291/508291; mtimes 2026-12-27 18:00:43 +0500 / 18:00:43 +0500.
- Git: branch in sync with origin at step-13 commit 7c7e49ae8 (ls-remote verified earlier); only status file modified-uncommitted; no step-14 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a700e5c4…40bdd0a6d5f4, superseding 71c1b906… pair.

Proceed with independent CHECK of the frozen step-14 candidate (real cancellation of an accepted, not-yet-started read through the generated coroutine in 3 runs: UV_ECANCELED delivered, same coroutine resumed exactly once, buffer reused only after callback + request cleanup + resume; all three prior scenarios pass in the same binary, 54/54 per series, ASan/UBSan 13/13 as reported). No commit before acceptance; no push/PR without fresh approval."""
def extract(text):
    lines=text.splitlines(keepends=True); starts=[]
    for i,l in enumerate(lines):
        for h in HEADINGS:
            if l.startswith(h): starts.append(i)
    out=[]
    for s in starts:
        e=len(lines)
        for j in range(s+1,len(lines)):
            if lines[j].startswith("## ") or lines[j].startswith("### "): e=j; break
        out.append("".join(lines[s:e]).rstrip()+"\n")
    return out
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    if sha(STATUS)!=ATTESTED_PAIR_SHA256 or sha(EXTERNAL)!=ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested sha256",file=sys.stderr); return 1
    if sha(os.path.join(RV1,"plan-step14-boundary.md"))!=PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch",file=sys.stderr); return 1
    for rel,want in EXPECTED.items():
        got=sha(os.path.join(STEP14,rel))
        if got!=want:
            print(f"HOLD: frozen candidate hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    for rel,want in EXPECTED_RV1.items():
        got=sha(os.path.join(RV1,rel))
        if got!=want:
            print(f"HOLD: exact original/basis hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    for rid in ("001","002","003"):
        if not os.path.isdir(os.path.join(STEP14,f"build/run-{rid}/inputdir")):
            print(f"HOLD: inputdir missing run-{rid}",file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD: extracted {len(sections)}/{len(HEADINGS)} sections",file=sys.stderr); return 1
    rel=["src/host.cpp","build/run-001/host","build/run-002/host","build/run-003/host","build/run-001/input.txt","build/run-002/input.txt","build/run-003/input.txt","observation-step14.md","do-report-step14.md","check-packet-step14-pending-attestation.md","run_host.py","probe_asan.py","verify_step14.py","collect_compat.py","collect_task_start_compat.py","open_status.py","freeze_status.py","build_packet.py","build_ready_receipt.py","readback_ready.py","copy_checkpoint.py","logs/run-step14-run-001.log","logs/run-step14-run-002.log","logs/run-step14-run-003.log","logs/probe-asan-step14.log","logs/verify-step14.log","logs/verify-step14-first-failed.log","logs/compat-step14.log","logs/task-start-compat-step14.log"]
    files={n:sha(os.path.join(STEP14,n)) for n in rel}
    parts=[]
    parts.append("# CHECK receipt — Step 14 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 14 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 14 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4, attested freeze pair)
- Evidence root (Step 14): .pdca/issue-104-105/rv1/step14/
- Form/scope: pdca-incremental campaign issue-104-105, Step 14 only; overlay pdca-coder; ONE reproducible real cancellation of an ACCEPTED, not-yet-started uv_fs_read through the GENERATED coroutine from the accepted Step 10 object linked with a successor libuv adapter/host based on the accepted Step 13 host (accepted standalone Step 5 cancel trigger reused at the adapter_submit_read boundary): uv_fs_read really accepts the request inside the generated ramp (rc=0, LIBUV) while queued behind a blocker occupying the sole threadpool thread (UV_THREADPOOL_SIZE=1), the generated coroutine returns/yields to the host BEFORE the callback, THEN libuv accepts cancellation of the SAME request on the loop-owner thread (uv_cancel rc=0; acceptance NOT completion — no cleanup, buffer reuse or close at that point), one callback of the SAME request on the loop-owner thread delivers UV_ECANCELED (-125) and causes exactly one resume of the SAME generated frame; the generated continuation reads the published non-success outcome (tag=2, error_rc=-125) inside resume and its validate.failure branch stores false — an observed generated non-success action after resume, seq-bound to the ECANCELED callback, distinguishing this path from the initial value, the immediate submit-reject branch, and a seed-validation failure; frame/request/buffer retained until actual completion, safe-reuse point only after callback+cleanup+resume, cleanup/destroy exactly once, clean loop close; same-binary successful read, injected immediate submit-reject and real async error preserved as controls; no new ABI error format (existing adapter_outcome_* tag channel reused, tag=2 non-success; generated code unchanged, tests only tag==1). No late-refusal/race/handoff deliverables, no hand-written coroutine, no CLR/Kolt integration, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=14, Plan revision r=1, Attempt n=1/3, contract rv1. Step 13 closed N=13/r=1/n=1/3 (ACT completed, accepted, commit 7c7e49ae8640cb577481efbc0d816bb303047769); Steps 1–12 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 14 — none in the frozen candidate (all three formal runs passed 54/54 first time; first verify attempt 102/103 failed on one verifier source anchor (missing space in the uv_cancel template), preserved as logs/verify-step14-first-failed.log, candidate unchanged at the fix). Campaign history preserved in status.
- Criteria sources (exact refs): Step 14 boundary PLAN `.pdca/issue-104-105/rv1/plan-step14-boundary.md` sha256 10c4dd5c1ba7a7ecea0bb704139625493e45c6b6139f721714b6adb787afc506 (104-NATIVE-CANCEL-1..3; derived from 104-ST3/ST4, 104-E1/E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 13 @7c7e49ae8640cb577481efbc0d816bb303047769 (`step13/src/host.cpp` sha256 7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step13/check-report-step13-accepted.md` sha256 680112da0ad89e604bb039f4bc39457cedc021a02df3ec40f703ee6925fbd84f; retrospective `step13/retrospective-step13.md` sha256 3cc26545a686b56bca415d2b46dbe211434697fdefbe15788ed996b195f65f72; accepted standalone Step 5 host (`step5/src/host.cpp` sha256 d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169) for the blocker/queued-cancel trigger; Step 6 ownership-model acceptance not revised).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 71c1b90665edebd8a0401f7009dce69423640dab88315cf7bf7b3394526d4dea (cmp exit 0, 486072/486072; log `../logs/external-checkpoint-copy-boundary-step14.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools). No LLVM/emission needed in this step (accepted Step 10 object linked directly); no provisioning performed.
- Frozen candidate (Step 14, source-bound; host source + preserved per-run executables/fixtures/inputdirs and logs):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Per-run async-control trigger directories: `build/run-00X/inputdir/` (directories inside each run build dir; presence asserted by builder HOLD check above and by runner/verifier checks in the logs; not hashed files).
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step14-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`; per run FOUR host calls: cancel `host input.txt 67 --cancel-accepted-read` with env UV_THREADPOOL_SIZE=1 exit 1 expected-negative, success control `host input.txt 67` exit 0, reject control `host input.txt 67 --inject-read-submit-failure` exit 1 expected-negative, async control `host inputdir 67 --async-read-error` exit 1 expected-negative): checks 54/54 each; executables byte-identical (47912B sha256 b81d273b…dfda8); full sequenced traces for all four modes and pinned-kit llvm-nm inspections per run.
  - Cancel trace (identical order/counts in all three runs; seq in logs): open_callback → open_cleanup → suspend_read_call_begin(seed=67) → adapter_submit_read_begin → blocker_submit_returned(rc=0) → blocker_started_observed → adapter_submit_read_returned(rc=0, source=LIBUV, libuv_called=1) → suspend_read_returned(handle, done=0) → yield_confirmed → cancel_requested → cancel_returned(rc=0) → blocker_released → read_callback(same req_ptr, result=-125) → read_cleanup(count=1) → outcome_published(tag=2, error_rc=-125) → resume_begin(same handle) → adapter_outcome_tag_call(value=2) → adapter_store_result_valid=0 → resume_end(done=1) → buffer_reusable → destroy_begin/end(same handle) → close_submit/callback/cleanup → LOOP_CLOSE_RC=0; blocker_after(status=0) exactly once after cancel_returned (position vs read_callback is a libuv scheduling detail, not asserted); exactly one RESULT line: FAIL_READ_CANCELLED_FROM_GENERATED. No cleanup/buffer-reuse event between cancel_returned and read_callback (acceptance ≠ completion). Generated validate.failure sits strictly between resume_begin and resume_end (post IR resume.after_suspend; tag test). No read_bytes_copied event; count/first getters 0/0; OUTCOME_TAG=2, COPIED_COUNT=0, READ_N=-1, READ_HEX empty, GENERATED_CLEANUP_CALLS=0, PUBLISH_REJECTED_CALLS=0.
  - Real-vs-injected-vs-cancel precision: cancel mode SUBMIT_SOURCE=LIBUV, SUBMIT_RC=0, LIBUV_RC=0, INJECTED_RC=NOT_INJECTED, CANCEL_RC=0/CANCEL_ACCEPTED=1 separate from submit rc, READ_CALLBACK_RESULT=-125 bound to UV_ECANCELED (ASYNC_ERROR_NAME/CANCEL_ERROR_NAME=ECANCELED); reject control reports SUBMIT_SOURCE=INJECTED, LIBUV_RC=NOT_CALLED, CANCEL_RC=NOT_ATTEMPTED, no callback/resume; async control reports callback -21 UV_EISDIR with CANCEL_RC=NOT_ATTEMPTED; success control reports tag=1, all getters 1/1/1, CANCEL_RC=NOT_ATTEMPTED, RESULT_VALID_STORED=1, RESULT=OK.
  - logs/probe-asan-step14.log — ASan+UBSan build of the same host linked with the same accepted object, ALL FOUR modes: cancel exit 1 (callback -125, cancel rc=0, resume 1, tag getter 1, blocker_after 1/0, destroy 1, cleanup 1), success exit 0 RESULT=OK, reject exit 1 (no resume/callback), async exit 1 (callback -21); 13/13, no sanitizer diagnostics (covers frame destroy after the cancel resume + validate.failure; probe does not instrument the whole accepted object and gives no static ownership guarantee).
  - logs/verify-step14.log — 103/103 candidate-bound assertions PASS (exit 0): accepted input hashes (incl. unchanged Step 13 host and standalone Step 5 host), source anchors (single suspend_read call site; single injection point before the single uv_fs_read; single uv_cancel after yield_confirmed with blocker release only after it; single tag=2 publication carrying the actual req->result after cleanup; resume(false)×1 / destroy(true)×3 documented sites; no fabricated callback), post-IR anchors for BOTH the submit.rejected branch and the resume validate.failure branch, independent re-parse of all four modes in all three run logs (blocker before accepted submit, return-before-callback, cancel accepted after yield, ECANCELED callback same request, no cleanup/reuse before callback, generated validate.failure after resume distinct from reject/seed paths, same handle, loop-owner tids), exe/fixture/inputdir hash-and-presence checks, ASan/compat bindings. First verifier attempt 102/103 preserved in logs/verify-step14-first-failed.log (verifier anchor typo only; candidate unchanged).
  - logs/compat-step14.log — backward-compatible vs HEAD 7c7e49ae…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 13 host, Step 12 host, Step 11 host, Step 10 object, Step 9 product files, Step 5 host) empty.
  - logs/task-start-compat-step14.log — cumulative from a35bd10c…: exit 0 PASS; 13 commits (Steps 1–13); 512 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step14 inputs 20 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, GCC 11.4.0, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 emission (no re-emission, no LLVM use in this step); selection per formal run = 1 fresh link + 4 host executions (cancel + success + reject + async controls) + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the successor adapter keeps the accepted Step 13 host logic for success, injected-reject and async-error paths, and adds the cancel path around the SAME single resume transition: inside adapter_submit_read (called from the generated ramp) the blocker occupies the sole pool thread before the real uv_fs_read is submitted, so the accepted request is queued-not-started; after the ramp yields, the host issues uv_cancel on that request and only then releases the blocker; the terminal ECANCELED callback cleans up exactly once, publishes the existing outcome channel's non-success tag=2 with outcome_error_rc=UV_ECANCELED, and resumes the same frame — so the unchanged GENERATED continuation (post-IR validate.failure) is the code that produces the terminal store=false after resume. No generated-code change and no new ABI error format: the generated branch already tests tag==1. Context7 (/libuv/libuv) supplied the uv_cancel contract before first use (cancel pending uv_fs_t → future callback with UV_ECANCELED; do not free the request before the callback); the blocker trigger is the accepted Step 5 mechanism, now exercised after the generated coroutine yields instead of in a standalone host.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d486da10fffei97z2Ae5V4T5d1. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single controlled cancellation scenario (queued-not-started read via sole-thread blocker, regular file) on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted object); late cancel refusal through the generated coroutine, races/both handoff orderings, cross-thread resume, other libuv error codes, elision/O0-O2 measurements, static ownership guarantees, LLVM-dependent #104 remainder and all #105 remain open and are not claimed.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION+"\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
