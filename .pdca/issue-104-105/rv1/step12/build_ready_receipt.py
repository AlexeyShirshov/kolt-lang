#!/usr/bin/env python3
"""Assemble Step 12 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies attested freeze pair, frozen PLAN, exact originals
and frozen candidate hashes before writing; on any mismatch exits 1 writing
nothing (hold). Status/candidate read-only; no tests run here.
Includes complete check.md verbatim + pdca-coder sections for Step 12
verbatim + frozen-plan/original refs + source-bound native-reject evidence
(incl. same-binary success control) + literal PRIMARY ATTESTATION supplied
by the driver."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP12=os.path.join(RV1,"step12")
OUT=os.path.join(STEP12,"check-receipt-step12-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_PAIR_SHA256="05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455"
PLAN_SHA256="508cf808765dd60edc9110057d0de3c5c9c544466c2db60acc32518bd8c53a3d"
EXPECTED={
 "src/host.cpp":"2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c",
 "build/run-001/host":"45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9",
 "build/run-002/host":"45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9",
 "build/run-003/host":"45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9",
 "build/run-001/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "observation-step12.md":"657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7",
 "do-report-step12.md":"09425472176f73bac8e35e1b41b2fc5e69079bdf231a895206bba3ce1271f6f3",
 "check-packet-step12-pending-attestation.md":"64faedf0e6b8029679bf188dde8536b03957e4ec92f1cf2e87a3c5fe2708b913",
 "logs/run-step12-run-001.log":"39659b5a1a37fa55e98f9dbcb323f49d5cae89809dddcdc1c0ab3bd457068b07",
 "logs/run-step12-run-002.log":"ef864b6bdaf95795d11aefe3ed4ed2dd6d42f344a5bd148b7678c62bb4092ea5",
 "logs/run-step12-run-003.log":"3b065f3bd221bec1f5269adb43071a3b1a8ec41c4fb3a34e4d6b8b5f0977be57",
 "logs/run-step12-run-001-first-failed.log":"fad834f77307e29a56c8b959b218b5da9cf749ac54ffd76312e9411855f804ee",
 "logs/run-step12-run-002-first-failed.log":"e9c59c80e7492272172cd2bee2d29dfff99b920bcb2a1b6e3f3a4551f082a154",
 "logs/run-step12-run-003-first-failed.log":"416853c56da77596073375a3b4e71debea7815afd29834e2dd2a39bd40c30664",
 "logs/probe-asan-step12.log":"bd7cf4212ec704c8085147a6757b0f9c159fe6b52bf43ee6db1b3ad56d46e525",
 "logs/verify-step12.log":"f147a7b921c68e2eb8f2c7e9e74956613dbb9781271ca2f91d13fea75e970c04",
 "logs/verify-step12-first-failed.log":"8a46bc66647046c59bceb79f093a0e8c960ba215df5bb59079997a704b39b23d",
 "logs/compat-step12.log":"b0f95beb55ebbb06ac97ccddccdcb7eeaaeaeeb1bdc5d040437f740c37a9f033",
 "logs/task-start-compat-step12.log":"afc465f0a3be91566f3371b0f612790ad3a19b7336f18e97cb441925180e774a",
}
EXPECTED_RV1={
 "check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 "scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 "scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
 "step10/obj/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
 "step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
 "step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df",
 "step11/src/host.cpp":"fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59",
 "step11/check-report-step11-accepted.md":"2be7d2bf0f31e6d4c478e00a0c87721fa58094b4f96a661a0ba1896c62f06f92",
 "step11/retrospective-step11.md":"4ed60018ce2e9b5b63c36b71df2ef99ba9126fdcd1444156cb30f3308a09cfc9",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-12 freeze checkpoint pair (N=12/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step12.log`)
- cmp exit 0; sizes 421627/421627; mtimes 2026-12-27 17:29:41 +0500 / 17:29:45 +0500.
- Git: ahead 1 (step-11 local commit f6abf62f5, not pushed); only status file modified-uncommitted; no step-12 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 05b6ed49…8d3d978455, superseding b31a1192… pair.

Proceed with independent CHECK of the frozen step-12 candidate (generated coroutine handles injected UV_EINVAL in 3 runs: exactly one terminal failure, no read callback, no resume, libuv NOT called in this branch — injection must not be presented as a libuv error; success path passes in the same binary; artifact checks 77/77, ASan 7/7 as reported). No commit before acceptance; no push/PR without fresh approval."""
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
    if sha(os.path.join(RV1,"plan-step12-boundary.md"))!=PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch",file=sys.stderr); return 1
    for rel,want in EXPECTED.items():
        got=sha(os.path.join(STEP12,rel))
        if got!=want:
            print(f"HOLD: frozen candidate hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    for rel,want in EXPECTED_RV1.items():
        got=sha(os.path.join(RV1,rel))
        if got!=want:
            print(f"HOLD: exact original/basis hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD: extracted {len(sections)}/{len(HEADINGS)} sections",file=sys.stderr); return 1
    rel=["src/host.cpp","build/run-001/host","build/run-002/host","build/run-003/host","build/run-001/input.txt","observation-step12.md","do-report-step12.md","check-packet-step12-pending-attestation.md","run_host.py","probe_asan.py","verify_step12.py","collect_compat.py","collect_task_start_compat.py","open_status.py","freeze_status.py","build_packet.py","build_ready_receipt.py","copy_checkpoint.py","logs/run-step12-run-001.log","logs/run-step12-run-002.log","logs/run-step12-run-003.log","logs/run-step12-run-001-first-failed.log","logs/run-step12-run-002-first-failed.log","logs/run-step12-run-003-first-failed.log","logs/probe-asan-step12.log","logs/verify-step12.log","logs/verify-step12-first-failed.log","logs/compat-step12.log","logs/task-start-compat-step12.log"]
    files={n:sha(os.path.join(STEP12,n)) for n in rel}
    parts=[]
    parts.append("# CHECK receipt — Step 12 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 12 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 12 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455, attested freeze pair)
- Evidence root (Step 12): .pdca/issue-104-105/rv1/step12/
- Form/scope: pdca-incremental campaign issue-104-105, Step 12 only; overlay pdca-coder; ONE reproducible immediate uv_fs_read submission rejection handled INSIDE the generated coroutine from the accepted Step 10 object linked with a successor libuv adapter/host based on the accepted Step 11 host: deterministic NEGATIVE status at the adapter_submit_read boundary (injection WITHOUT a libuv call; the injected status is never presented as a libuv-returned error) enters the generated ramp before any pending acceptance; the generated submit.rejected branch cleans up exactly once, publishes the rejection and stores false, then reaches final_suspend (done=true at ramp return, distinguished from a pending yield); the host receives exactly one terminal failure with NO read callback and NO resume, destroys the frame exactly once, and closes file/loop cleanly; the same-binary successful path is preserved as control. No async-error/cancel/handoff deliverables through the generated coroutine, no real libuv submit-rejection claim, no hand-written coroutine, no CLR/Kolt integration, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=12, Plan revision r=1, Attempt n=1/3, contract rv1. Step 11 closed N=11/r=1/n=1/3 (ACT completed, accepted, commit f6abf62f592da1db4dcd8d1cca9b652aaf845290); Steps 1–10 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 12 — none in the frozen candidate (the three first formal runner runs failed 37/38 on a runner-side RESULT-substring parser bug and the verifier's first run failed 75/76 on a verifier-side substring anchor; host traces were correct in both cases, all four failed logs preserved separately, candidate unchanged during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 12 boundary PLAN `.pdca/issue-104-105/rv1/plan-step12-boundary.md` sha256 508cf808765dd60edc9110057d0de3c5c9c544466c2db60acc32518bd8c53a3d (104-NATIVE-REJECT-1..3; derived from 104-ST2/104-ST3/104-ST4/104-E1/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 11 @f6abf62f592da1db4dcd8d1cca9b652aaf845290 (`step11/src/host.cpp` sha256 fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step11/check-report-step11-accepted.md` sha256 2be7d2bf0f31e6d4c478e00a0c87721fa58094b4f96a661a0ba1896c62f06f92; retrospective `step11/retrospective-step11.md` sha256 4ed60018ce2e9b5b63c36b71df2ef99ba9126fdcd1444156cb30f3308a09cfc9).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 b31a1192eec33ab9baa88a34c0135f8f8f3d2d194bc2704354224010ee56688e (cmp exit 0, 402216/402216; log `../logs/external-checkpoint-copy-boundary-step12.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools. No LLVM/emission needed in this step (accepted Step 10 object linked directly); no provisioning performed.
- Frozen candidate (Step 12, source-bound; host source + preserved per-run executables/fixtures and logs):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step12-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`; per run TWO host calls: reject `host input.txt 67 --inject-read-submit-failure` exit 1 expected-negative, and success control `host input.txt 67` exit 0): checks 38/38 each; executables byte-identical (34800B sha256 45e1b544…e77d9); full sequenced traces for both modes and pinned-kit llvm-nm inspections per run.
  - Reject trace (identical order/counts in all three runs; seq in logs): open_callback → open_cleanup → suspend_read_call_begin(seed=67) → adapter_submit_read_begin → adapter_submit_read_returned(rc=-22, source=INJECTED, libuv_called=0) → adapter_cleanup_request_once_from_generated(call_count=1) → read_cleanup(count=1) → adapter_publish_submit_rejected_from_generated(rc=-22, call_count=1) → adapter_store_result_valid=0 → suspend_read_returned(handle, done=1) → terminal_submit_rejected_detected(done=1, yield=0, resume_count=0, read_callback_count=0) → destroy_begin/end(same handle) → buffer_reusable → close_submit/callback/cleanup → LOOP_CLOSE_RC=0; exactly one RESULT line: FAIL_SUBMIT_REJECTED_FROM_GENERATED. Generated-branch events sit strictly between submit return and ramp return (inside suspend_read, post-IR submit.rejected:80–95). No read_callback/resume/outcome-getter events; READ_CALLBACK_COUNT=0, RESUME_COUNT=0, getters 0/0/0, OUTCOME_TAG=0, COPIED_COUNT=0, READ_N=-1.
  - Injected-vs-libuv precision: SUBMIT_SOURCE=INJECTED, SUBMIT_RC=-22, INJECTED_RC=-22, LIBUV_RC=NOT_CALLED in reject mode; success control in the same binary reports SUBMIT_SOURCE=LIBUV, LIBUV_RC=0, INJECTED_RC=NOT_INJECTED, RESULT=OK with the full Step 11 success trace (yield done=0 → callback result=20 → single resume → generated store_valid=1 → destroy once → close clean).
  - logs/run-step12-run-00X-first-failed.log (×3) — first formal runner executions preserved (37/38; sole FAIL was the runner's RESULT-substring parser counting READ_CALLBACK_RESULT=; host traces already correct on the reject path); logs/verify-step12-first-failed.log — first verifier run preserved (75/76; sole FAIL was a verifier substring anchor). Candidate unchanged during both.
  - logs/probe-asan-step12.log — ASan+UBSan build of the same host linked with the same accepted object, BOTH modes: reject exit 1 (no resume/callback, destroy 1, cleanup 1) and success exit 0 RESULT=OK, 7/7, no sanitizer diagnostics (covers frame destroy + never-submitted-request cleanup on the reject path).
  - logs/verify-step12.log — 77/77 candidate-bound assertions PASS (exit 0): accepted input hashes (incl. unchanged Step 11 host), source anchors (single suspend_read call site; single injection point before the single uv_fs_read; resume(false)×1 / destroy(true)×3 documented sites; no fabricated callback), post-IR reject-branch anchors, independent re-parse of both modes in all three run logs (reject chain + inside-ramp order, final-suspend vs pending, zero callback/resume/getters, same handle, loop-owner tids), exe/fixture hash re-computation, preserved-failure and compat bindings.
  - logs/compat-step12.log — backward-compatible vs HEAD f6abf62f…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 11 host, Step 10 object, Step 9 product files) empty.
  - logs/task-start-compat-step12.log — cumulative from a35bd10c…: exit 0 PASS; 11 commits (Steps 1–11); 438 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step12 inputs 23 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, GCC 11.4.0, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 `-O0`/pic x86_64-pc-linux-gnu emission (no re-emission, no LLVM use in this step); selection per formal run = 1 fresh link + 2 host executions (reject + success control) + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the successor adapter keeps the accepted Step 11 host byte-logic for the success path and adds exactly one injection branch inside adapter_submit_read (return UV_EINVAL without calling uv_fs_read, source recorded INJECTED). The negative status therefore re-enters the GENERATED ramp, whose rc<0 branch (post-IR submit.rejected) performs cleanup/publish/store itself; the host only classifies the ramp return (adapter_coro_done) as terminal final_suspend vs pending yield, records the single terminal outcome, destroys the final-suspended frame once, and closes the file. Context7 (/libuv/libuv) supplied the submit-rejection contract (negative return ⇒ callback never called; cleanup after finish) before first use, matching the accepted Step 3 injection shape.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d488a04f1ffezWpcbB9vfUwBCN. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single injected-rejection scenario on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted -O0 object); a REAL libuv-returned submit rejection, async-error/cancel outcomes of the generated coroutine, both handoff orderings, cross-thread resume, elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open and are not claimed.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION+"\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
