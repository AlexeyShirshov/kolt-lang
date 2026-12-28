#!/usr/bin/env python3
"""Assemble Step 13 CHECK packet from exact sources (no transcription):
complete pdca/references/check.md verbatim + pdca-coder sections named in
the Step 13 dispatch (verbatim heading-to-heading) + Cycle brief.
Output is PENDING primary attestation of the freeze checkpoint pair."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP13="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step13"
OUT=os.path.join(STEP13,"check-packet-step13-pending-attestation.md")
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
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
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"ERROR extracted {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    rel=["src/host.cpp","build/run-001/host","build/run-002/host","build/run-003/host","build/run-001/input.txt","build/run-002/input.txt","build/run-003/input.txt","observation-step13.md","do-report-step13.md","run_host.py","probe_asan.py","verify_step13.py","collect_compat.py","collect_task_start_compat.py","open_status.py","logs/run-step13-run-001.log","logs/run-step13-run-002.log","logs/run-step13-run-003.log","logs/probe-asan-step13.log","logs/verify-step13.log","logs/compat-step13.log","logs/task-start-compat-step13.log"]
    files={n:sha(os.path.join(STEP13,n)) for n in rel}
    parts=[]
    parts.append("# CHECK packet — Step 13 (PENDING primary attestation of freeze checkpoint pair; NOT a ready receipt)\n")
    parts.append("Status of this packet: candidate frozen by DO; dispatch to CHECK only after fresh primary attestation of the freeze checkpoint pair (source status sha256 == external copy sha256, cmp exit 0). Until then it is a candidate-bound packet, not a ready-for-CHECK receipt.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 13 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 13 candidate freeze (pending attestation; not ready).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 13): .pdca/issue-104-105/rv1/step13/
- Form/scope: pdca-incremental campaign issue-104-105, Step 13 only; overlay pdca-coder; ONE reproducible real async uv_fs_read error after an ACCEPTED submission through the GENERATED coroutine from the accepted Step 10 object linked with a successor libuv adapter/host based on the accepted Step 12 host: uv_fs_read really accepts the request inside the generated ramp (rc=0, LIBUV), the generated coroutine returns/yields to the host BEFORE the callback, one callback of the SAME request on the loop-owner thread delivers a REAL libuv read error (directory descriptor; UV_EISDIR -21; not cancellation, not injection) and causes exactly one resume of the SAME generated frame; the generated continuation reads the published non-success outcome (tag=2, error_rc=-21) inside resume and its validate.failure branch stores false — an observed generated non-success action after resume, seq-bound to the callback error code, distinguishing this path from the initial value, the immediate submit-reject branch, and a seed-validation failure; the caller receives exactly one terminal failure with no successful result; cleanup/destroy exactly once, clean loop close; same-binary successful read and injected immediate submit-reject preserved as controls; no new ABI error format (existing adapter_outcome_* tag channel reused, tag=2 non-success; generated code unchanged, tests only tag==1). No cancellation/handoff deliverables, no hand-written coroutine, no CLR/Kolt integration, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=13, Plan revision r=1, Attempt n=1/3, contract rv1. Step 12 closed N=12/r=1/n=1/3 (ACT completed, accepted, commit e06c06e0ef79569ed3dea6467b2d25c168ad498a); Steps 1–11 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 13 — none in the frozen candidate (all three formal runs passed 42/42 first time; no first-failed runner/verifier logs exist for this step). Campaign history preserved in status.
- Criteria sources (exact refs): Step 13 boundary PLAN `.pdca/issue-104-105/rv1/plan-step13-boundary.md` sha256 d06d890c334bc93a8c542fdeebb78d4cc0259c180e4e372ffb371cb2ce401648 (104-NATIVE-ASYNC-1..3; derived from 104-ST3/ST4, 104-E1/E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 12 @e06c06e0ef79569ed3dea6467b2d25c168ad498a (`step12/src/host.cpp` sha256 2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step12/check-report-step12-accepted.md` sha256 f6c9f8e8a6c090a9514cf42b61636e076ecedef08c41daa7047db2b249f63137; retrospective `step12/retrospective-step12.md` sha256 06af2361f25371a483e24fbb1283d03a405a55e20487189d2b7b60fe6bf8230b; accepted standalone Step 4 host (`step4/src/host.cpp`) for the directory/EISDIR trigger).
- Boundary checkpoint attested by primary: pair sha256 0f6781fd6b0a2b6583378a3d3b90a75d7bfbe940fb439ed2bb40d43cb892f277 (cmp exit 0, 443048/443048; log `../logs/external-checkpoint-copy-boundary-step13.log`); supersedes 05b6ed49… pair. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools. No LLVM/emission needed in this step (accepted Step 10 object linked directly); no provisioning performed.
- Frozen candidate (Step 13, source-bound; host source + preserved per-run executables/fixtures/directories and logs):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Per-run async trigger directory: `build/run-00X/inputdir/` (a directory inside the build dir of each run; presence asserted by runner check `inputdir_is_directory` and verifier check `run00X_inputdir_is_directory`; it is not a hashed file).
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
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d487bb17fffeQ94hmZwQWM1D4J. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single real-libuv-error scenario (directory read, UV_EISDIR) on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted -O0 object); other libuv error codes, cancellation through the generated coroutine, races/both handoff orderings, cross-thread resume, elision/O0-O2 measurements, static ownership guarantees, LLVM-dependent #104 remainder and all #105 remain open and are not claimed; packet pending primary attestation (see header) — do not dispatch as ready until attested.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
