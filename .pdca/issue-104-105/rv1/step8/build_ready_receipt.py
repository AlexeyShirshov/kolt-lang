#!/usr/bin/env python3
"""Assemble the Step 8 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies the attested freeze pair, frozen PLAN hash and frozen
candidate hashes before writing; on any mismatch it exits 1 and writes
nothing (hold). Candidate and status are read-only inputs; nothing modified,
no tests run here.

Includes: complete check.md verbatim + pdca-coder sections for Step 8 verbatim
+ frozen-plan/original refs + source-bound evidence hashes + the literal
PRIMARY ATTESTATION supplied by the driver.
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = os.path.join(ROOT, ".pdca/issue-104-105/rv1")
STEP8 = os.path.join(RV1, "step8")
OUT = os.path.join(STEP8, "check-receipt-step8-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9"
PLAN_SHA256 = "54a8eb34beb49d325540d29d1fbb57112ac07206c4c6a185e1121e3215e32bb5"
EXPECTED = {
    "src/host.cpp": "1e134196f877d4f2d2d5a35d4920c0e03ce1ddbec38c5bbf014abcc8e74c6b24",
    "do-report-step8.md": "b1ab7f1d7a1943e6000093bbcf73cd422e66af5214b3b5e4b5d033ac7f265d53",
    "check-packet-step8-pending-attestation.md": "7a1f8117b5012d896176d6e2faa99e7097af2eee65a4b21a2752fcd6a8bc109c",
    "logs/run-run-002-late.log": "5a974bd7848df514397893d8660a23e06c7f6762c58a048c85b9af4e15d8b19e",
    "logs/run-run-002-success.log": "fffb78f2eeef78dd5a78ba4e568645bb653705ba5f045278056a428f63b56979",
    "logs/run-run-002-reject.log": "4fa39741f5082d5a2234b59a11f3aaff8f46496d62262ac6262fb0f5863f69ff",
    "logs/run-run-002-async.log": "af3da5bcfeb84124ae9566f922b223c473872047be2360f993b3bdb35b40fa8c",
    "logs/run-run-002-cancel.log": "bb046d23dd922ee31449f05c9dba4935f0b0c7687ac6fd09bdc5ebdf53424cc6",
    "logs/probe-asan-step8.log": "02585db6da6b62042e8db5316ee840afbd94cf4901feb06596bb80fad6e1195a",
    "logs/compat-step8.log": "ef99640414548fa1cfb286e38ef3b90084981cb8433f2b0b9fa6ab5648338c35",
    "logs/task-start-compat-step8.log": "5bd09439b50c34f25e45b49f3876538010a2defea34d2123021529c15d4e82c3",
}

HEADINGS = [
    "## Existing-test compatibility",
    "### Code evidence requirements",
    "### Semantic probes",
    "### Coverage evidence lifecycle",
    "### Build and test command forms",
    "### Test run safety (every phase",
    "### Security boundaries",
]

ATTESTATION = """PRIMARY ATTESTATION — step-8 freeze checkpoint pair (N=8/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step8.log`)
- cmp exit 0; sizes 259146/259146; mtimes 2026-12-27 16:11:14 +0500 / 16:11:17 +0500.
- Git: only status file modified-uncommitted; no step-8 commit yet; no new publication.

Attested: same current record accessible externally, byte-identical. Binds to 701b010e…9159c0173a9, superseding 8f90529c… pair.

Proceed with independent CHECK of frozen step-8 candidate (uv_cancel→UV_EBUSY before same-request callback ×3 runs, single original-read success outcome, 20 bytes verified, buffer reused only after callback+cleanup, prior scenarios intact, ASan 40/40 as reported). No commit before acceptance; no push without fresh approval."""


def extract_sections(text):
    lines = text.splitlines(keepends=True)
    starts = []
    for i, line in enumerate(lines):
        for h in HEADINGS:
            if line.startswith(h):
                starts.append((i, line.rstrip("\n")))
    out = []
    for start, _title in starts:
        end = len(lines)
        for j in range(start + 1, len(lines)):
            s = lines[j]
            if s.startswith("## ") or s.startswith("### "):
                end = j
                break
        out.append("".join(lines[start:end]).rstrip() + "\n")
    return out


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    # Hold on any source mismatch: verify attested pair + frozen plan + candidate first.
    if sha(STATUS) != ATTESTED_PAIR_SHA256 or sha(EXTERNAL) != ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested sha256", file=sys.stderr)
        return 1
    if sha(os.path.join(RV1, "plan-step8-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    for rel_name, want in EXPECTED.items():
        got = sha(os.path.join(STEP8, rel_name))
        if got != want:
            print(f"HOLD: frozen candidate hash mismatch {rel_name}: got {got} want {want}", file=sys.stderr)
            return 1
    check_md = open(os.path.join(BASE, "references", "check.md")).read()
    coder_md = open(CODER).read()
    sections = extract_sections(coder_md)
    if len(sections) != len(HEADINGS):
        print(f"HOLD: extracted {len(sections)}/{len(HEADINGS)} sections", file=sys.stderr)
        return 1
    rel = [
        "src/host.cpp", "run_host.py", "probe_asan.py", "collect_compat.py",
        "collect_task_start_compat.py", "copy_checkpoint.py", "build_packet.py",
        "build_ready_receipt.py", "adapt_scripts.py", "freeze_status.py",
        "probe_blocking.py", "probe_late_repeat.py",
        "README.md", "do-report-step8.md",
        "check-packet-step8-pending-attestation.md",
        "logs/run-run-001-success.log", "logs/run-run-001-reject.log",
        "logs/run-run-001-async.log", "logs/run-run-001-cancel.log",
        "logs/run-run-001-late.log",
        "logs/run-run-002-success.log", "logs/run-run-002-reject.log",
        "logs/run-run-002-async.log", "logs/run-run-002-cancel.log",
        "logs/run-run-002-late.log",
        "logs/run-run-003-success.log", "logs/run-run-003-reject.log",
        "logs/run-run-003-async.log", "logs/run-run-003-cancel.log",
        "logs/run-run-003-late.log",
        "logs/probe-asan-step8.log", "logs/compat-step8.log",
        "logs/task-start-compat-step8.log", "logs/probe-blocking-step8.log",
        "logs/probe-late-repeat.log", "logs/probe-late-run.log",
    ]
    files = {name: sha(os.path.join(STEP8, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 8 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 8 (verbatim)\n")
    for s in sections:
        parts.append("\n" + s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 8 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9, attested freeze pair)
- Evidence root (Step 8): .pdca/issue-104-105/rv1/step8/
- Form/scope: pdca-incremental campaign issue-104-105, Step 8 only; overlay pdca-coder; ONE real late cancellation attempt on an already accepted uv_fs_read in the isolated successor host (real libuv refusal UV_EBUSY before the read callback for the same request, exactly one original-read success callback after the refusal, request/buffer retained through callback/cleanup, buffer reuse only after completion+cleanup), preserved success + immediate-reject + async-error + accepted-cancel paths; no LLVM provisioning, no production/normal-build changes. #105 not opened; no worker-completion-instant, generated-coroutine or #105 inferences.
- Counters (from status; verify against it): Cycle N=8, Plan revision r=1, Attempt n=1/3, contract rv1. Step 7 closed N=7/r=1/n=1/3 (ACT completed, accepted, commit a00a39152ec8acb780f174b810626bc964515fc7); Steps 1–6 closed history preserved.
- Defect history: Step 8 — none. Campaign Steps 1–7 history preserved in status.
- Criteria sources (exact refs): Step 8 boundary PLAN `.pdca/issue-104-105/rv1/plan-step8-boundary.md` sha256 54a8eb34beb49d325540d29d1fbb57112ac07206c4c6a185e1121e3215e32bb5 (104-HOST-LATE-CANCEL-1..3; derived from 104-ST4/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 7 sketch @a00a39152ec8acb780f174b810626bc964515fc7 (`step7/ir-text-sketch-104.md` sha256 62f3a71c…7cd3); preserved host path basis is the accepted Step 5 host (`step5/src/host.cpp` sha256 d354f915…3169); Step 2–7 files untouched by Step 8.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 8f90529c02f9a93a88957a0aa32cec8b941a92e6c1d693f308c1fc7fb728f386 (cmp exit 0, 242038/242038; log `../logs/external-checkpoint-copy-boundary-step8.log`).
- Frozen candidate (Step 8, source-bound; compiled binaries are reproducible runner output and were removed after runs):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-run-002-late.log — build exit 0; host exit 0 (original read's success identity, RESULT=OK); checks 24/24; READ_SUBMIT_SOURCE=LIBUV, LIBUV_RC=0 (submission ACCEPTED), INJECTED_RC=NOT_INJECTED, LATE_CANCEL_READ_SUBMIT real_libuv_call=1 marker, no FAULT_INJECTION; trace: read_submit_returned(4, rc=0) → late_cancel_delay_begin(5) → late_cancel_delay_end(6) → cancel_requested(7) → cancel_returned(8, rc=-16 = UV_EBUSY checked vs -errno.EBUSY, CANCEL_ACCEPTED=0, same req_ptr as submit/cancel/callback/cleanup) → read_callback(9, loop-owner tid, result=20, bytes==fixture sha256 97f0dbc8…) → read_cleanup(10) → buffer_reusable_after_completion(11) → close_callback(12); READ_CALLBACK_COUNT=1, READ_CALLBACK_ERROR=0, exactly one RESULT= line (RESULT=OK), no FAIL_*; cleanups open/read/close = 1/1/1 with exactly one read_cleanup and one read_callback event; LOOP_ALIVE_AFTER_RUN=0, LOOP_CLOSE_RC=0, timeout=False; LATE_CANCEL_DELAY_US=100000 recorded. SOURCE_OBS section binds ownership/delay/cancel/reuse/bounds anchors to host.cpp lines at the logged source sha256.
  - logs/run-run-001-late.log / run-run-003-late.log — independent repetitions, 24/24 each, same order/counts/host sha256.
  - logs/run-run-002-success.log / run-run-003-success.log — preserved successful path on the same candidate: 23/23 each, READ_LEN=20 == fixture (sha256 97f0dbc8…), submit < callback < cleanup < close, LIBUV_RC=0, cleanup 1/1/1.
  - logs/run-run-002-reject.log / run-run-003-reject.log — preserved Step 3 immediate-reject path: 24/24 each, INJECTED_RC=-22, LIBUV_RC=NOT_CALLED, no read callback, host exit 1 expected-negative FAIL_SUBMIT_REJECTED.
  - logs/run-run-002-async.log / run-run-003-async.log — preserved Step 4 async-error path: 26/26 each, LIBUV_RC=0 accepted, callback result=-21 UV_EISDIR same req_ptr, host exit 1 expected-negative FAIL_ASYNC_READ_ERROR.
  - logs/run-run-002-cancel.log / run-run-003-cancel.log — preserved Step 5 accepted-cancellation path on the same candidate: 27/27 each, uv_cancel rc=0 accepted (contrast with the late refusal), callback UV_ECANCELED=-125, host exit 1 expected-negative FAIL_READ_CANCELLED, reuse only after completion+cleanup.
  - logs/probe-asan-step8.log — auxiliary ASan/UBSan probe on the same source sha256: 40/40, no sanitizer finding on success/reject/async/cancel/late; late case checks EBUSY refusal, single success callback, reuse-after-cleanup ordering (stdout positions); argv boundary cases (unknown flag, 4097-char path, no args) exit 2 with usage.
  - logs/compat-step8.log — backward-compatible comparison vs HEAD a00a3915…: exit 0, COMPAT_RESULT=PASS; tracked touches confined to the status file; git diffs over step2/, step3/, step4/, step5/ empty; no existing test/src/production file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step8.log — cumulative comparison from the full task-start SHA a35bd10c25993937e578e981adc92c2c908fc7a4 (in the first packet, not deferred): exit 0 PASS; cumulative commits 7 (Steps 1–7); committed delta task-start..HEAD 243 paths and worktree-vs-task-start 243 paths, all confined to .pdca/status + .pdca/issue-104-105/, no sensitive paths; uncommitted tracked = status only; untracked non-ignored 0; ignored step8 candidate inputs 34 paths (check-ignore exit 0).
  - logs/probe-blocking-step8.log — exploratory scenario-selection probe: pread on FIFO/PTY-slave gives ESPIPE immediately (no blocking successful read source), regular file control returns; logs/probe-late-repeat.log — 5/5 exploratory repetitions of late mode (exit 0, CANCEL_RC=-16, callback 20, RESULT=OK); logs/probe-late-run.log — one manual exploratory late run. These are probes, not formal scenario runs; formal runs are run-001/002/003 above.
  - Versions/target in run logs (read at run time): g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 5 host runs (success+reject+async+cancel+late) + 5 fresh builds, recorded per scenario log.
- DO method notes: Context7 consulted before new libuv use (resolve-library-id → /libuv/libuv; query-docs for uv_cancel/UV_EBUSY/uv_fs_req_cleanup): uv_cancel cancels a pending request and fails if executing or finished executing; uv_fs_t supported; callback invoked in the future for cancelled requests and freeing before the callback is unsafe; uv_fs_req_cleanup after the request finished. Controlled-late method chosen by DO: submit the real read, then wait a fixed managed 100 ms delay still inside the open callback on the loop-owner thread (so no read callback can be delivered before the attempt), then uv_cancel the same request; libuv's real refusal (UV_EBUSY) is recorded, nothing is cleaned or touched until the single real callback, and buffer reuse (memset) happens only inside that callback after exactly-once cleanup. The delay asserts no worker completion instant (per PLAN: the exact I/O completion moment on the worker is not derivable from these events). Preserved paths share submit_read(): inject mode still returns UV_EINVAL without calling libuv. No loop stop is used anywhere; termination is natural drain. Host callback is not a generated-coroutine resume.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48d1eebfffeMMTKOprwFCc9qr. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: one managed trigger/environment (100 ms loop-thread delay on Linux x86_64, libuv 1.43.0); the already-executing/finished-but-undelivered refusal is shown only through loop-thread observable order — no worker completion instant, no cancel-vs-completion race statistics, no generated-coroutine/native-handoff/CLR claims, no static ownership guarantee; LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION + "\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
