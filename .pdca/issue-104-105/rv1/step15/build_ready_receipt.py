#!/usr/bin/env python3
"""Assemble Step 15 READY CHECK receipt from exact sources (no transcription):
complete pdca/references/check.md verbatim + pdca-coder sections (verbatim
heading-to-heading) + Cycle brief incl. literal primary attestation.
HOLD (exit 1, no write) if the freeze pair hash differs from the attestation."""
import hashlib, os, subprocess, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP15=WT+"/.pdca/issue-104-105/rv1/step15"
OUT=os.path.join(STEP15,"check-receipt-step15-ready.md")
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_SHA="626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e"
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-15 freeze checkpoint pair (N=15/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step15.log`)
- cmp exit 0; sizes 552368/552368; mtimes 2026-12-27 18:17:46 +0500 / 18:17:49 +0500.
- Git: ahead 1 (step-14 local commit 508c91a52, not pushed); only status file modified-uncommitted; no step-15 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 626835e2…c3e47b504857eaba56dca0ec4b2a6b3be39573c3e, superseding 96378152… pair."""
PROCEED="""Proceed with independent CHECK of the frozen step-15 candidate (both controlled handoff orders in 3 series: exactly one resume of the same frame each, no re-entry, no lost wakeup; outcome published before/after yield confirmation with initial-return, yield-confirmation and publication events separated in analysis; test-hook publications marked distinctly from file I/O; all prior scenarios pass in same binary 81/81 per series, ASan/UBSan 19/19; fixed text verifier 149/149 on saved traces without re-executing the coroutine — as reported). No commit before acceptance; no push/PR without fresh approval."""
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
    # HOLD on mismatch: verify pair identity live before writing anything.
    h1,h2=sha(STATUS),sha(EXTERNAL)
    cmp_rc=subprocess.run(["cmp","--",STATUS,EXTERNAL],capture_output=True).returncode
    sizes=(os.path.getsize(STATUS),os.path.getsize(EXTERNAL))
    if not (h1==h2==ATTESTED_SHA and cmp_rc==0 and sizes==(552368,552368)):
        print(f"HOLD mismatch: source_sha={h1} external_sha={h2} cmp_exit={cmp_rc} sizes={sizes} expected={ATTESTED_SHA} 552368/552368",file=sys.stderr)
        return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"ERROR extracted {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    rel=["src/host.cpp","build/run-001/host","build/run-002/host","build/run-003/host","build/run-001/input.txt","build/run-002/input.txt","build/run-003/input.txt","observation-step15.md","do-report-step15.md","check-packet-step15-pending-attestation.md","run_host.py","probe_asan.py","verify_step15.py","collect_compat.py","collect_task_start_compat.py","open_status.py","logs/run-step15-run-001.log","logs/run-step15-run-002.log","logs/run-step15-run-003.log","logs/probe-asan-step15.log","logs/verify-step15.log","logs/verify-step15-first-failed.log","logs/compat-step15.log","logs/task-start-compat-step15.log"]
    files={n:sha(os.path.join(STEP15,n)) for n in rel}
    freeze_log_sha=sha(WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step15.log")
    parts=[]
    parts.append("# CHECK receipt — Step 15 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 15 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 15 candidate freeze (READY; freeze pair attested by primary, literal attestation below).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 15): .pdca/issue-104-105/rv1/step15/
- Form/scope: pdca-incremental campaign issue-104-105, Step 15 only; overlay pdca-coder; BOTH native-handoff orderings on the GENERATED coroutine from the accepted Step 10 object linked with a successor adapter/host based on the accepted Step 14 host: a native test hook publishes one hook outcome (SOURCE=HOOK; uv_fs_read NOT called; no read callback; payload `hook-step15-ok\\n` in the operation record, deliberately distinct from the fixture's first byte) in one run AFTER the generated ramp actually returned (done=false, the real yield-acknowledgement point) but BEFORE the host records yield_confirmed (no resume into the unconfirmed frame; host rechecks the published outcome in the confirmation serialization point, preventing lost wakeup), and in a separate run AFTER yield_confirmation (frame held suspended in the operation record across a 0ms uv_timer loop iteration; timer callback publishes then claims the single transition); in each run exactly one resume of the same frame consumes the outcome (generated validate.success inside resume), no re-entry, no lost wakeup, destroy exactly once, clean loop. Actual generated resume/destroy entry points, frame ownership and the yield-acknowledgement point are documented in observation-step15.md from the accepted IR/object; loop owner and loop-affine operations named. Accepted real success / injected submit-reject / real async-error / real cancel controls retained in the same binary. No hand-written coroutine replacement, no CLR/Kolt integration, no production/normal-build changes. #105 reuse noted without opening #105.
- Counters (from status; verify against it): Cycle N=15, Plan revision r=1, Attempt n=1/3, contract rv1. Step 14 closed N=14/r=1/n=1/3 (ACT completed, accepted, commit 508c91a52389efb1ba2b86767f08878df860b7b4); Steps 1–13 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 15 — no candidate defect (all three formal runs passed 81/81; first verifier attempt 148/149 failed on one verifier source anchor — first textual occurrence of `resume_hook_frame_once(op)` is in on_hook_timer before the on_open recheck — preserved as logs/verify-step15-first-failed.log, candidate unchanged at the fix; final verifier 149/149 PASS against the frozen candidate with no candidate rerun). Campaign history preserved in status.
- Criteria sources (exact refs): Step 15 boundary PLAN `.pdca/issue-104-105/rv1/plan-step15-boundary.md` sha256 9052ef61b6462ad610b57fa264d72eb53dfa106e11ff22543c19a9bb86d543dc (104-H1..H3; derived from the Native handoff baseline section of scout-issue-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 14 @508c91a52389efb1ba2b86767f08878df860b7b4 (`step14/src/host.cpp` sha256 93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step14/check-report-step14-accepted.md` sha256 ade19269804ae1de3a127f1d1c5054c7bee14748ec0a913df98e364173791e78; retrospective `step14/retrospective-step14.md` sha256 c2bdd64f7e6fc3ceabf25584e6f59d5156bab1b33919599921091923206a1de7; Step 6 ownership-model acceptance not revised).
- Boundary checkpoint attested by primary: pair sha256 9637815241f2261b84e3bbfcd9e0286d861eb34be7ad7ba59b24bb7687f97b34 (cmp exit 0, 530271/530271; mtimes 2026-12-27 18:09:59 +0500 both; log `../logs/external-checkpoint-copy-boundary-step15.log`); supersedes a700e5c4… pair. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools). No re-emission in this step (accepted Step 10 object linked directly); no provisioning performed.
- Freeze checkpoint attested by primary (literal attestation below, verbatim): pair sha256 626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e (cmp exit 0, 552368/552368; log `../logs/external-checkpoint-copy-freeze-step15.log`""" + f" sha256 {freeze_log_sha}" + """); this ready receipt is produced only after that attestation; supersedes 96378152… pair.
""")
    parts.append("\n"+ATTESTATION+"\n\n")
    parts.append("""- Frozen candidate (Step 15, source-bound; host source + preserved per-run executables/fixtures/directories and logs):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Per-run async-control trigger directory: `build/run-00X/inputdir/` (a directory inside the build dir of each run; presence asserted by runner check `inputdir_is_directory` and verifier check `run00X_inputdir_is_directory`; it is not a hashed file).
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step15-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`; per run SIX host calls: hook-before `host input.txt 63 --hook-outcome-before-yield` exit 0, hook-after `host input.txt 63 --hook-outcome-after-yield` exit 0, success control `host input.txt 67` exit 0, cancel control `host input.txt 67 --cancel-accepted-read` env UV_THREADPOOL_SIZE=1 exit 1 expected-negative, reject control `host input.txt 67 --inject-read-submit-failure` exit 1 expected-negative, async control `host inputdir 67 --async-read-error` exit 1 expected-negative): checks 81/81 each; executables byte-identical (57240B sha256 52399052…5342); full sequenced traces for all six modes and pinned-kit llvm-nm inspections per run.
  - Hook-before trace (run-001 seq; identical order/counts all runs): suspend_read_returned(handle=H, done=0) [actual yield / initial return] → hook_outcome_published(phase=before_yield, source=HOOK, tag=1, count=15, first_byte=104, yield_confirmed_at_publish=0, resume_count_at_publish=0) [publication BEFORE yield confirmation] → yield_confirmed [host acknowledgement] → hook_yield_recheck(found=1, resume_count=0) → resume_begin(H) → adapter_outcome_tag_call(1)/count_call(15)/first_call(104) → adapter_store_result_valid(1) → resume_end(done=1) → buffer_reusable → destroy(H) once → close clean, LOOP_CLOSE_RC=0; RESULT=OK_HOOK_BEFORE_YIELD_FROM_GENERATED. No getter/resume between publication and acknowledgement (no re-entry into the unconfirmed frame); recheck is the lost-wakeup guard. READ_CALLBACK_COUNT=0, READ_N=-1, READ_HEX empty, READ_CLEANUP_COUNT=0, SUBMIT_SOURCE=HOOK, LIBUV_RC=NOT_CALLED, HOOK_PAYLOAD_HEX=686f6f6b2d7374657031352d6f6b0a ≠ fixture hex, COPIED_FIRST_BYTE=104 ('h') ≠ fixture 'l'.
  - Hook-after trace: suspend_read_returned(done=0) [initial return] → yield_confirmed [host acknowledgement] → hook_timer_started(rc=0, resume_count=0) → (uv_run iterates; frame held suspended) → hook_timer_callback(yield_confirmed=1, resume_count=0) → hook_outcome_published(phase=after_yield, yield_confirmed_at_publish=1, resume_count_at_publish=0) [publication AFTER yield confirmation] → resume_begin(H) → generated getters/store(true) inside resume → resume_end(done=1) → buffer_reusable → destroy(H) once → hook_timer_close_requested → hook_timer_closed once → close clean; RESULT=OK_HOOK_AFTER_YIELD_FROM_GENERATED. Same hook-vs-real-I/O distinctions as before.
  - Real controls in the same logs: success reports SUBMIT_SOURCE=LIBUV, READ_HEX=fixture hex, tag=1, RESULT_VALID_STORED=1, RESULT=OK; reject reports SUBMIT_SOURCE=INJECTED, LIBUV_RC=NOT_CALLED, no callback/resume; async reports callback -21 UV_EISDIR with one resume; cancel reports accepted submit, uv_cancel rc=0 after yield, callback -125 UV_ECANCELED, one resume. Hook modes are thereby distinguishable from every genuine file-I/O completion in the same binary.
  - logs/probe-asan-step15.log — ASan+UBSan build of the same host linked with the same accepted object, ALL SIX modes: hook-before exit 0, hook-after exit 0 (timer close/destroy clean), cancel exit 1, success exit 0, reject exit 1, async exit 1; 19/19, no sanitizer diagnostics (probe does not instrument the whole accepted object and gives no static ownership guarantee).
  - logs/verify-step15.log — 149/149 candidate-bound assertions PASS (exit 0): accepted input hashes (incl. unchanged Step 14 host, Step 13 host, Step 5 host); source anchors (single suspend_read call; single hook-submit branch returning 0/HOOK without uv_fs_read text; before-yield publish call situated between suspend_read_returned event and op->yield_confirmed=true; recheck before guarded resume in on_open; timer publish before resume in on_hook_timer; single uv_timer_init/start/close; resume(false)×2/destroy(true)×4 documented sites; no fabricated callback); post-IR anchors; independent re-parse of all six modes in all three run logs (ordering snapshots, same-handle exactly-one resume, generated getters inside resume, loop-owner tids, hook payload distinction); exe/fixture/inputdir checks; ASan/compat bindings. First verifier attempt 148/149 preserved in logs/verify-step15-first-failed.log (verifier anchor only; candidate hash unchanged).
  - logs/compat-step15.log — backward-compatible vs HEAD 508c91a52…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 14/13/12/11 hosts, Step 10 object, Step 9 product files, Step 5 host) empty.
  - logs/task-start-compat-step15.log — cumulative from a35bd10c…: exit 0 PASS; 14 commits (Steps 1–14); 548 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step15 inputs 23 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 emission (no re-emission, no LLVM codegen in this step; pinned-kit llvm-nm inspections only); selection per formal run = 1 fresh link + 6 host executions (2 hook + 4 controls) + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the successor adapter keeps the accepted Step 14 host logic for the four real paths and adds the hook around the SAME single resume transition: adapter_submit_read returns the hook acceptance value to the unchanged generated ramp (which suspends pending exactly as after a real accepted submit); publication is controlled by the host hook points, not by submit — before mode publishes in the gap between the actual ramp return and the host acknowledgement and relies on the recheck in the acknowledgement serialization point, after mode publishes from a 0ms timer callback on the loop-owner thread while the frame is held suspended. The claim guard (handle + yield_confirmed + published + not-yet-claimed) is the same single-transition discipline as the real paths. Context7 (/libuv/libuv) supplied uv_timer_start (timeout 0 fires next iteration), uv_close and uv_loop_close contracts before first use. No generated-code change and no new ABI: the generated validate.success branch consumes the existing adapter_outcome_* getters.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d485fe828ffeRUGDlewkpEtd56. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single-frame, single-operation, loop-thread-serialized handoff orderings on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted object) — no cross-thread resume/races (that is #105 scope, not opened), no static ownership guarantees, no elision/O0-O2 measurements, sync baseline #62 and full gate untouched, #104 remainder remains open.
""")
    parts.append(PROCEED+"\n\n")
    parts.append("<!-- end CHECK handoff -->\n")
    text="".join(parts)
    # Self-verify before writing: complete check.md present verbatim; last line is end marker.
    assert check_md.rstrip() in text, "check.md not verbatim-complete in assembled text"
    assert all(s.strip() in text for s in sections), "a coder section missing verbatim"
    assert ATTESTATION in text and PROCEED in text, "attestation/proceed missing"
    assert text.rstrip().endswith("<!-- end CHECK handoff -->"), "end marker not last"
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)} status_sha256={h1}")
    return 0
if __name__=="__main__": sys.exit(main())
