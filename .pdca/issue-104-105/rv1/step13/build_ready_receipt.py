#!/usr/bin/env python3
"""Assemble Step 13 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies attested freeze pair, frozen PLAN, exact originals
and frozen candidate hashes before writing; on any mismatch exits 1 writing
nothing (hold). Status/candidate read-only; no tests run here.
Includes complete check.md verbatim + pdca-coder sections for Step 13
verbatim + frozen-plan/original refs + source-bound native-async evidence
(incl. success/reject controls) + literal PRIMARY ATTESTATION supplied
by the driver."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP13=os.path.join(RV1,"step13")
OUT=os.path.join(STEP13,"check-receipt-step13-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_PAIR_SHA256="3b1c00622484e95c26ee35405822aeaa9438a6d6fcebe569e8c6ca609147a486"
PLAN_SHA256="d06d890c334bc93a8c542fdeebb78d4cc0259c180e4e372ffb371cb2ce401648"
EXPECTED={
 "src/host.cpp":"7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7",
 "build/run-001/host":"4fdb7c94227696871c5bad93f0ab7072c755866cdc145881f1b631aba3e066ba",
 "build/run-002/host":"4fdb7c94227696871c5bad93f0ab7072c755866cdc145881f1b631aba3e066ba",
 "build/run-003/host":"4fdb7c94227696871c5bad93f0ab7072c755866cdc145881f1b631aba3e066ba",
 "build/run-001/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "build/run-002/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "build/run-003/input.txt":"97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01",
 "observation-step13.md":"be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238",
 "do-report-step13.md":"c68141f630d6e0a4770db77074e6b852676c13ed58dbc60ceb17d7ef7e2a7700",
 "check-packet-step13-pending-attestation.md":"7e1fd167ef0775ca9a69cc9225881c8c2d2281bcb69aa22fd84372f4c8d7c4f5",
 "logs/run-step13-run-001.log":"721c03f1f8f94f1c35273389e2610fa79b269fc9a108079dd538530d6832e71e",
 "logs/run-step13-run-002.log":"7647d41a0f9d89c5f0648b5011c16d5a1c8984a0964f74ac9061031f6baa3843",
 "logs/run-step13-run-003.log":"0bb4d692f2a953d463b6756160ccb85f5f492186f691aa225c63520efa1dd736",
 "logs/probe-asan-step13.log":"3478fefd13298aee1e022326a66e35726296212997886955965b45b56824465e",
 "logs/verify-step13.log":"092f67db506e20b0bff2c5166e9941c989123260650239b4fd62c98fa82db7e1",
 "logs/compat-step13.log":"7bbc63569c76556bd2c2f598d1132ebfc11726abb3cee83b7ecfd1c672998f9d",
 "logs/task-start-compat-step13.log":"e1de700d32b1e511cfcd1097dfe8feef41c2ab5ac0cdc10698c7369f5ae0356e",
}
EXPECTED_RV1={
 "check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 "scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 "scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
 "plan-step13-boundary.md":"d06d890c334bc93a8c542fdeebb78d4cc0259c180e4e372ffb371cb2ce401648",
 "step10/obj/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
 "step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
 "step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df",
 "step12/src/host.cpp":"2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c",
 "step12/check-report-step12-accepted.md":"f6c9f8e8a6c090a9514cf42b61636e076ecedef08c41daa7047db2b249f63137",
 "step12/retrospective-step12.md":"06af2361f25371a483e24fbb1283d03a405a55e20487189d2b7b60fe6bf8230b",
 "step11/src/host.cpp":"fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-13 freeze checkpoint pair (N=13/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 3b1c00622484e95c26ee35405822aeaa9438a6d6fcebe569e8c6ca609147a486 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step13.log`)
- cmp exit 0; sizes 463660/463660; mtimes 2026-12-27 17:44:53 +0500 / 17:44:53 +0500.
- Git: branch in sync with origin at step-12 commit e06c06e0e (ls-remote verified earlier); only status file modified-uncommitted; no step-13 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 3b1c0062…e609147a486, superseding 0f6781fd… pair.

Proceed with independent CHECK of the frozen step-13 candidate (real libuv async error UV_EISDIR delivered via callback after accepted submission in 3 runs; generated coroutine resumed exactly once and handled the error; success read and injected immediate rejection pass in the same binary, 42/42 checks per series, ASan/UBSan 10/10 as reported). No commit before acceptance; no push/PR without fresh approval."""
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
    if sha(os.path.join(RV1,"plan-step13-boundary.md"))!=PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch",file=sys.stderr); return 1
    for rel,want in EXPECTED.items():
        got=sha(os.path.join(STEP13,rel))
        if got!=want:
            print(f"HOLD: frozen candidate hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    for rel,want in EXPECTED_RV1.items():
        got=sha(os.path.join(RV1,rel))
        if got!=want:
            print(f"HOLD: exact original/basis hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    for rid in ("001","002","003"):
        if not os.path.isdir(os.path.join(STEP13,f"build/run-{rid}/inputdir")):
            print(f"HOLD: inputdir missing run-{rid}",file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD: extracted {len(sections)}/{len(HEADINGS)} sections",file=sys.stderr); return 1
    rel=["src/host.cpp","build/run-001/host","build/run-002/host","build/run-003/host","build/run-001/input.txt","build/run-002/input.txt","build/run-003/input.txt","observation-step13.md","do-report-step13.md","check-packet-step13-pending-attestation.md","run_host.py","probe_asan.py","verify_step13.py","collect_compat.py","collect_task_start_compat.py","open_status.py","freeze_status.py","build_packet.py","build_ready_receipt.py","readback_ready.py","copy_checkpoint.py","logs/run-step13-run-001.log","logs/run-step13-run-002.log","logs/run-step13-run-003.log","logs/probe-asan-step13.log","logs/verify-step13.log","logs/compat-step13.log","logs/task-start-compat-step13.log"]
    files={n:sha(os.path.join(STEP13,n)) for n in rel}
    parts=[]
    parts.append("# CHECK receipt — Step 13 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 13 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 13 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 3b1c00622484e95c26ee35405822aeaa9438a6d6fcebe569e8c6ca609147a486, attested freeze pair)
- Evidence root (Step 13): .pdca/issue-104-105/rv1/step13/
- Form/scope: pdca-incremental campaign issue-104-105, Step 13 only; overlay pdca-coder; ONE reproducible real async uv_fs_read error after an ACCEPTED submission through the GENERATED coroutine from the accepted Step 10 object linked with a successor libuv adapter/host based on the accepted Step 12 host: uv_fs_read really accepts the request inside the generated ramp (rc=0, LIBUV), the generated coroutine returns/yields to the host BEFORE the callback, one callback of the SAME request on the loop-owner thread delivers a REAL libuv read error (directory descriptor; UV_EISDIR -21; not cancellation, not injection) and causes exactly one resume of the SAME generated frame; the generated continuation reads the published non-success outcome (tag=2, error_rc=-21) inside resume and its validate.failure branch stores false — an observed generated non-success action after resume, seq-bound to the callback error code, distinguishing this path from the initial value, the immediate submit-reject branch, and a seed-validation failure; the caller receives exactly one terminal failure with no successful result; cleanup/destroy exactly once, clean loop close; same-binary successful read and injected immediate submit-reject preserved as controls; no new ABI error format (existing adapter_outcome_* tag channel reused, tag=2 non-success; generated code unchanged, tests only tag==1). No cancellation/handoff deliverables, no hand-written coroutine, no CLR/Kolt integration, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=13, Plan revision r=1, Attempt n=1/3, contract rv1. Step 12 closed N=12/r=1/n=1/3 (ACT completed, accepted, commit e06c06e0ef79569ed3dea6467b2d25c168ad498a); Steps 1–11 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 13 — none in the frozen candidate (all three formal runs passed 42/42 first time; no first-failed runner/verifier logs exist for this step). Campaign history preserved in status.
- Criteria sources (exact refs): Step 13 boundary PLAN `.pdca/issue-104-105/rv1/plan-step13-boundary.md` sha256 d06d890c334bc93a8c542fdeebb78d4cc0259c180e4e372ffb371cb2ce401648 (104-NATIVE-ASYNC-1..3; derived from 104-ST3/ST4, 104-E1/E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 12 @e06c06e0ef79569ed3dea6467b2d25c168ad498a (`step12/src/host.cpp` sha256 2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step12/check-report-step12-accepted.md` sha256 f6c9f8e8a6c090a9514cf42b61636e076ecedef08c41daa7047db2b249f63137; retrospective `step12/retrospective-step12.md` sha256 06af2361f25371a483e24fbb1283d03a405a55e20487189d2b7b60fe6bf8230b; accepted standalone Step 4 host (`step4/src/host.cpp`) for the directory/EISDIR trigger).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 0f6781fd6b0a2b6583378a3d3b90a75d7bfbe940fb439ed2bb40d43cb892f277 (cmp exit 0, 443048/443048; log `../logs/external-checkpoint-copy-boundary-step13.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools. No LLVM/emission needed in this step (accepted Step 10 object linked directly); no provisioning performed.
- Frozen candidate (Step 13, source-bound; host source + preserved per-run executables/fixtures/inputdirs and logs):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Per-run async trigger directories: `build/run-00X/inputdir/` (directories inside each run build dir; presence asserted by builder HOLD check above and by runner/verifier checks in the logs; not hashed files).
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step13-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`; per run THREE host calls: async `host inputdir 67 --async-read-error` exit 1 expected-negative, success control `host input.txt 67` exit 0, reject control `host input.txt 67 --inject-read-submit-failure` exit 1 expected-negative): checks 42/42 each; executables byte-identical (34840B sha256 4fdb7c94…66ba); full sequenced traces for all three modes and pinned-kit llvm-nm inspections per run.
  - Async trace (identical order/counts in all three runs; seq in logs): open_callback → open_cleanup → suspend_read_call_begin(seed=67) → adapter_submit_read_begin → adapter_submit_read_returned(rc=0, source=LIBUV, libuv_called=1) → suspend_read_returned(handle, done=0) → yield_confirmed → read_callback(same req_ptr, result=-21) → read_cleanup(count=1) → outcome_published(tag=2, error_rc=-21) → resume_begin(same handle) → adapter_outcome_tag_call(value=2) → adapter_store_result_valid=0 → resume_end(done=1) → buffer_reusable → destroy_begin/end(same handle) → close_submit/callback/cleanup → LOOP_CLOSE_RC=0; exactly one RESULT line: FAIL_ASYNC_READ_ERROR_FROM_GENERATED. Generated validate.failure sits strictly between resume_begin and resume_end (post-IR resume.after_suspend:156-167; tag test post:159-161). No read_bytes_copied event; count/first getters 0/0; OUTCOME_TAG=2, COPIED_COUNT=0, READ_N=-1, READ_HEX empty, GENERATED_CLEANUP_CALLS=0, PUBLISH_REJECTED_CALLS=0.
  - Real-vs-injected precision: SUBMIT_SOURCE=LIBUV, SUBMIT_RC=0, LIBUV_RC=0, INJECTED_RC=NOT_INJECTED in async mode; READ_CALLBACK_RESULT=-21 bound by runner/verifier to -errno.EISDIR and ASYNC_ERROR_NAME=EISDIR from uv_err_name; reject control in the same binary reports SUBMIT_SOURCE=INJECTED, LIBUV_RC=NOT_CALLED, no callback/resume; success control reports tag=1, all getters 1/1/1, RESULT_VALID_STORED=1, RESULT=OK.
  - logs/probe-asan-step13.log — ASan+UBSan build of the same host linked with the same accepted object, ALL THREE modes: async exit 1 (callback -21, resume 1, tag getter 1, destroy 1, cleanup 1), success exit 0 RESULT=OK, reject exit 1 (no resume/callback); 10/10, no sanitizer diagnostics (covers frame destroy after the async resume + validate.failure).
  - logs/verify-step13.log — 87/87 candidate-bound assertions PASS (exit 0): accepted input hashes (incl. unchanged Step 12 host), source anchors (single suspend_read call site; single injection point before the single uv_fs_read; single tag=2 publication carrying the actual req->result after cleanup; resume(false)×1 / destroy(true)×3 documented sites; no fabricated callback), post-IR anchors for BOTH the submit.rejected branch and the resume validate.failure branch, independent re-parse of all three modes in all three run logs (accepted submit, return-before-callback, real callback error same request, cleanup→publish binds -21, generated validate.failure after resume distinct from reject/seed paths, same handle, loop-owner tids), exe/fixture/inputdir hash-and-presence checks, ASan/compat bindings.
  - logs/compat-step13.log — backward-compatible vs HEAD e06c06e0…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 12 host, Step 11 host, Step 10 object, Step 9 product files) empty.
  - logs/task-start-compat-step13.log — cumulative from a35bd10c…: exit 0 PASS; 12 commits (Steps 1–12); 476 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step13 inputs 20 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, GCC 11.4.0, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 `-O0`/pic x86_64-pc-linux-gnu emission (no re-emission, no LLVM use in this step); selection per formal run = 1 fresh link + 3 host executions (async + success + reject controls) + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the successor adapter keeps the accepted Step 12 host logic for success and injected-reject paths, and changes the read-callback error handling only: a req->result<0 arriving after an accepted submit is cleaned up exactly once, published as the existing outcome channel's non-success tag=2 with outcome_error_rc set to the verbatim libuv result, and resumed through the same single transition as success — so the unchanged GENERATED continuation (post-IR validate.failure) is the code that produces the terminal store=false after resume. No generated-code change and no new ABI error format: the generated branch already tests tag==1. Context7 (/libuv/libuv) supplied the callback-error contract (result<0 in callback; cleanup after finish) before first use; the directory-read trigger is the accepted Step 4 mechanism, now exercised through the generated coroutine instead of a standalone host.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d487bb17fffeQ94hmZwQWM1D4J. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single real-libuv-error scenario (directory read, UV_EISDIR) on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted -O0 object); other libuv error codes, cancellation through the generated coroutine, races/both handoff orderings, cross-thread resume, elision/O0-O2 measurements, static ownership guarantees, LLVM-dependent #104 remainder and all #105 remain open and are not claimed.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION+"\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
