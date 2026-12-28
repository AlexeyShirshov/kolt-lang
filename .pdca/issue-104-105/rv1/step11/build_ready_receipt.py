#!/usr/bin/env python3
"""Assemble Step 11 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies attested freeze pair, frozen PLAN, exact originals
and frozen candidate hashes before writing; on any mismatch exits 1 writing
nothing (hold). Status/candidate read-only; no tests run here.
Includes complete check.md verbatim + pdca-coder sections for Step 11
verbatim + frozen-plan/original refs + source-bound native-run evidence +
literal PRIMARY ATTESTATION supplied by the driver."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP11=os.path.join(RV1,"step11")
OUT=os.path.join(STEP11,"check-receipt-step11-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_PAIR_SHA256="77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32"
PLAN_SHA256="2c77f32983c21b9ecc10e90b193a125e4fcb5027e2cf40c0ed154bd8122fbae2"
EXPECTED={
 "src/host.cpp":"fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59",
 "build/run-001/host":"2682f319bdb6749057369bdc72a5503d9a551c691fd70e30c9781b82e62c0272",
 "build/run-002/host":"2682f319bdb6749057369bdc72a5503d9a551c691fd70e30c9781b82e62c0272",
 "build/run-003/host":"2682f319bdb6749057369bdc72a5503d9a551c691fd70e30c9781b82e62c0272",
 "build/run-001/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "observation-step11.md":"31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f",
 "do-report-step11.md":"e93210c7b9890c5d37bef08a13b72034b210fb81279f91ba37f1615c3427e405",
 "check-packet-step11-pending-attestation.md":"4cd6168a52203f9273708f7083c08a353e2409c090f43e2f7cd783bd72402b6e",
 "logs/run-step11-run-000-runner-crash.log":"fd8e48c5da78cad50a467b440f97a05cc639dc1fc8ddce0843fc0cd6b6910be3",
 "logs/run-step11-run-001.log":"754ebced29532f45ac7d431d831e775166fe247d10df8634e50175112be4505e",
 "logs/run-step11-run-002.log":"4bc64d45801ef1cf6ba71befc1b2c8aa14bf184fa84a4a8cabb85bd4f3cc7ba7",
 "logs/run-step11-run-003.log":"6e190382096ea74d5ef269c183ccb85504aacfa73639160afc2f7e242018e1c1",
 "logs/probe-wrong-seed.log":"aa9b9d8bd8302fd52d543ce98a5d6baa3d893ab118bda85a17de6fa82a63f3ce",
 "logs/probe-wrong-seed-first-failed.log":"67d189a52b16f3899996ce7769d7e8254bc568a4d2e0402bab7a2aa065a207e2",
 "logs/probe-asan-step11.log":"044dfe825a397e37dd156c1463437197850a47229ed312cfe2b553a1e53cc549",
 "logs/verify-step11.log":"11432e071ffd0e25b94c545a2c187bd3ee9865ebf9cf1b217f120c324d1b21f3",
 "logs/compat-step11.log":"0b8b4eb385ad4e2550794e94334bc39c3673ae72b879604f618e2e459aabc46c",
 "logs/task-start-compat-step11.log":"a06ecb093b724286bb19565ad9ac01d4400472902fa50ea94520dc08ea6c471a",
}
EXPECTED_RV1={
 "check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 "scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 "scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
 "step10/obj/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
 "step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
 "step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df",
 "step10/check-report-step10-accepted.md":"27100b0b4c430b650884cb84a56a7283d320e3075cf97ac71805111a954f92f3",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-11 freeze checkpoint pair (N=11/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step11.log`)
- cmp exit 0; sizes 381257/381257; mtimes 2026-12-27 17:14:44 +0500 / 17:14:50 +0500.
- Git: branch in sync with origin at step-10 commit 58bca482b (ls-remote verified earlier); only status file modified-uncommitted; no step-11 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 77a41878…5d3da3d0c13a1601e56225a4ebb9e44f596de8c32, superseding eaf33cc0… pair.

Proceed with independent CHECK of the frozen step-11 candidate (generated coroutine object linked with the libuv adapter and successfully executed 3×: control returned to host before callback, exactly one resume of the same frame, byte check inside the generated continuation against the pre-suspension value, exactly-once cleanup; wrong-seed control produced the expected check failure — as reported). Error paths, cancellation and reverse handoff order remain open (later steps). No commit before acceptance; no push/PR without fresh approval."""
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
    if sha(os.path.join(RV1,"plan-step11-boundary.md"))!=PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch",file=sys.stderr); return 1
    for rel,want in EXPECTED.items():
        got=sha(os.path.join(STEP11,rel))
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
    rel=["src/host.cpp","build/run-001/host","build/run-002/host","build/run-003/host","build/run-001/input.txt","observation-step11.md","do-report-step11.md","check-packet-step11-pending-attestation.md","run_host.py","probe_wrong_seed.py","probe_asan.py","verify_step11.py","collect_compat.py","collect_task_start_compat.py","open_status.py","freeze_status.py","build_packet.py","build_ready_receipt.py","copy_checkpoint.py","logs/run-step11-run-000-runner-crash.log","logs/run-step11-run-001.log","logs/run-step11-run-002.log","logs/run-step11-run-003.log","logs/probe-wrong-seed.log","logs/probe-wrong-seed-first-failed.log","logs/probe-asan-step11.log","logs/verify-step11.log","logs/compat-step11.log","logs/task-start-compat-step11.log"]
    files={n:sha(os.path.join(STEP11,n)) for n in rel}
    parts=[]
    parts.append("# CHECK receipt — Step 11 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 11 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 11 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32, attested freeze pair)
- Evidence root (Step 11): .pdca/issue-104-105/rv1/step11/
- Form/scope: pdca-incremental campaign issue-104-105, Step 11 only; overlay pdca-coder; ONE reproducible successful uv_fs_read executed through the generated coroutine from the accepted Step 10 object linked with a real libuv adapter/host: generated ramp submits, host regains control before the callback, exactly one resume of the same frame on the loop-owner thread, generated continuation validates the bytes against the pre-suspend saved local, exactly-once cleanup/destroy/close. No fake callback, no hand-written coroutine, no CLR/Kolt integration, no failure/cancel deliverables, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=11, Plan revision r=1, Attempt n=1/3, contract rv1. Step 10 closed N=10/r=1/n=1/3 (ACT completed, accepted, commit 58bca482b469d0e58052be8b274abf2d73dfb277); Steps 1–9 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 11 — none in the frozen candidate (the run-000 runner crash and the wrong-seed probe's first 7/8 run failed on runner/probe-script bugs only; both preserved as records, no candidate defect was frozen during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 11 boundary PLAN `.pdca/issue-104-105/rv1/plan-step11-boundary.md` sha256 2c77f32983c21b9ecc10e90b193a125e4fcb5027e2cf40c0ed154bd8122fbae2 (104-NATIVE-RUN-1..4; derived from 104-ST2/104-ST3/104-ST4/104-E1/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 10 @58bca482b469d0e58052be8b274abf2d73dfb277 (`step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step10/check-report-step10-accepted.md` sha256 27100b0b4c430b650884cb84a56a7283d320e3075cf97ac71805111a954f92f3).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 eaf33cc01b7a9b3e9fd76bb329dacf55aff162d2c82027022403badd18605dc1 (cmp exit 0, 363754/363754; log `../logs/external-checkpoint-copy-boundary-step11.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools.
- Frozen candidate (Step 11, source-bound; host source + preserved per-run executables/fixtures and logs):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step11-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`, host argv `host input.txt 67`): build exit 0, host exit 0, 34/34 checks each; executables byte-identical (30600B sha256 2682f319…e62c2); full sequenced host trace and pinned-kit llvm-nm inspections per run.
  - Trace (identical order/counts in all three runs; seq in logs): open_callback → open_cleanup → suspend_read_call_begin(seed=67) → adapter_submit_read_begin → adapter_submit_read_returned(rc=0, LIBUV, req_ptr) → suspend_read_returned(handle, done=0) → yield_confirmed → read_callback(same req_ptr, result=20, loop tid) → read_bytes_copied → read_cleanup → outcome_published(tag=1,count=20,first=108) → resume_begin(same handle) → outcome_tag/count/copied_first_byte getter calls (1/20/108, call_count=1 each) → adapter_store_result_valid=1 → resume_end(done=1) → buffer_reusable → destroy_begin/end(same handle) → close_submit/callback/cleanup → LOOP_CLOSE_RC=0; RESULT=OK.
  - logs/probe-wrong-seed.log — semantic probe outside the candidate (seed=68, expected-negative): same real read and single resume, but the generated continuation stores result_valid=false (RESULT=FAIL_GENERATED_VALIDATION, host exit 1); distinguishes the generated saved-local check (post-IR trunc(seed+41) comparison) from host-side byte checking. First probe run 7/8 (probe-script RESULT-suffix parser bug; host trace correct) preserved in logs/probe-wrong-seed-first-failed.log; logs/run-step11-run-000-runner-crash.log preserves the runner's initial log-directory crash (no evidence taken from that attempt; candidate unchanged).
  - logs/probe-asan-step11.log — ASan+UBSan build of the same host linked with the same accepted object: exit 0, RESULT=OK, no sanitizer diagnostics (5/5).
  - logs/verify-step11.log — 55/55 candidate-bound assertions PASS (exit 0): accepted input hashes, source anchors (single suspend_read call site, single resume/destroy transitions, single uv_fs_read inside adapter_submit_read, seven adapter_* definitions), independent re-parse of all three run traces (order chain, loop-owner tids, same handle/req identities, getters+store inside the single resume), exe/fixture hash re-computation, preserved-failure and compat bindings.
  - logs/compat-step11.log — backward-compatible vs HEAD 58bca482b…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 10 object and Step 9 product files) empty.
  - logs/task-start-compat-step11.log — cumulative from a35bd10c…: exit 0 PASS; 10 commits (Steps 1–10); 401 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step11 inputs 26 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, GCC 11.4.0, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 `-O0`/pic x86_64-pc-linux-gnu emission (no re-emission in this step); selection per formal run = 1 fresh link + 1 host execution + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the adapter implements the seven external operations of the accepted object for real over libuv; submission happens inside the generated ramp via adapter_submit_read, and the terminal callback (same request, loop thread) copies the bytes, cleans up exactly once, publishes the outcome, and claims the single transition through the generated adapter_resume_or_destroy(handle,false); destruction later goes through the same generated helper with true. Seed 67 is chosen by the runner so trunc(67+41)=108 equals the fixture's first byte; the comparison itself is generated code (post-IR resume lines), proven load-bearing by the wrong-seed probe. Context7 (/libuv/libuv) supplied uv_fs_read/cleanup/uv_run semantics before first use.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d489742c3ffe3sm0TCGgbPhO8W. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single successful path on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted -O0 object); submit-rejected/async-error/cancel outcomes of the generated coroutine, both handoff orderings, cross-thread resume, elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open; no worker completion instant is inferred from the trace.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION+"\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
