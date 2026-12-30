#!/usr/bin/env python3
"""Assemble the Step 5 CHECK packet from exact sources (no transcription).

Includes: complete pdca/references/check.md verbatim + the pdca-coder
overlay sections named in the Step 5 dispatch (verbatim, heading-to-heading
from the loaded skill file) + Cycle brief. Output is PENDING primary
attestation of the freeze checkpoint pair (not a ready receipt).
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP5 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step5"
OUT = os.path.join(STEP5, "check-packet-step5-pending-attestation.md")

HEADINGS = [
    "## Existing-test compatibility",
    "### Code evidence requirements",
    "### Semantic probes",
    "### Coverage evidence lifecycle",
    "### Build and test command forms",
    "### Test run safety (every phase",
    "### Security boundaries",
]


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
    check_md = open(os.path.join(BASE, "references", "check.md")).read()
    coder_md = open(CODER).read()
    sections = extract_sections(coder_md)
    if len(sections) != len(HEADINGS):
        print(f"ERROR: extracted {len(sections)}/{len(HEADINGS)} sections", file=sys.stderr)
        return 1
    rel = [
        "src/host.cpp", "run_host.py", "probe_asan.py", "collect_compat.py",
        "collect_task_start_compat.py", "copy_checkpoint.py", "README.md",
        "do-report-step5.md",
        "logs/run-step5-run-001-success.log", "logs/run-step5-run-001-reject.log",
        "logs/run-step5-run-001-async.log", "logs/run-step5-run-001-cancel.log",
        "logs/run-step5-run-002-success.log", "logs/run-step5-run-002-reject.log",
        "logs/run-step5-run-002-async.log", "logs/run-step5-run-002-cancel.log",
        "logs/run-step5-run-003-success.log", "logs/run-step5-run-003-reject.log",
        "logs/run-step5-run-003-async.log", "logs/run-step5-run-003-cancel.log",
        "logs/probe-asan-step5.log", "logs/compat-step5.log",
        "logs/task-start-compat-step5.log",
    ]
    files = {name: sha(os.path.join(STEP5, name)) for name in rel}
    parts = []
    parts.append("# CHECK packet — Step 5 (PENDING primary attestation of freeze checkpoint pair; NOT a ready receipt)\n")
    parts.append("Status of this packet: candidate frozen by DO; dispatch to CHECK only after fresh primary attestation of the freeze checkpoint pair (source status sha256 == external copy sha256, cmp exit 0). Until then it is a candidate-bound packet, not a ready-for-CHECK receipt.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 5 (verbatim)\n")
    for s in sections:
        parts.append("\n" + s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 5 candidate freeze (pending attestation; not ready).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`, `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 5): .pdca/issue-104-105/rv1/step5/
- Form/scope: pdca-incremental campaign issue-104-105, Step 5 only; overlay pdca-coder; ONE real cancellation of an already accepted uv_fs_read in the isolated successor host (uv_cancel accepted after accepted submission, terminal UV_ECANCELED callback, buffer/request valid until completion, reuse only after completion+cleanup), preserved success + immediate-reject + async-error paths; no LLVM/production/normal-build changes, no hand-written coroutine substitute. #105 not opened.
- Counters (from status; verify against it): Cycle N=5, Plan revision r=1, Attempt n=1/3, contract rv1. Step 4 closed N=4/r=1/n=1/3 (ACT completed, accepted, commit 97d8bbfc6600cf5a7680fa0e2b5dfe0d4125f73f); Steps 1–3 closed history preserved.
- Defect history: Step 5 — none. Campaign Steps 1–4 history preserved in status.
- Criteria sources (exact refs): Step 5 boundary PLAN `.pdca/issue-104-105/rv1/plan-step5-boundary.md` sha256 ab1fbdadec4a2388f1fa56a180f56ec2563d3f486ff9eb6b49ea34dcb8cf6c11 (104-HOST-CANCEL-1..3; derived from 104-ST3/104-ST4/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 4 host @97d8bbfc6600cf5a7680fa0e2b5dfe0d4125f73f (`step4/src/host.cpp` sha256 3ee8f820ee303e6bac01426a66cc769b6ec3338b83fcb82ce6c86fe31a6a75d8; `step4/check-report-step4-accepted.md`); Step 2/3/4 files untouched by Step 5.
- Boundary checkpoint attested by primary: pair sha256 ed63c5ce41240a9938e8c6344977e18f8dddbae993b78c221938ec5cdadb7fec (cmp exit 0, 113779/113779; log `../logs/external-checkpoint-copy-boundary-step5.log`); supersedes evidence pair 7a099661…0208e7c.
- Frozen candidate (Step 5, source-bound; compiled binaries are reproducible runner output and were removed after runs — runner rebuilds fresh per scenario):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step5-run-002-cancel.log — build exit 0; host exit 1 (expected-negative identity FAIL_READ_CANCELLED); checks 27/27; READ_SUBMIT_SOURCE=LIBUV, LIBUV_RC=0 (submission ACCEPTED), INJECTED_RC=NOT_INJECTED, CANCEL_READ_SUBMIT real_libuv_call=1 blocker_started=1 marker, no FAULT_INJECTION; UV_THREADPOOL_SIZE=1 recorded in record env and HOST_START; trace: blocker_submit_returned(4, rc=0) → blocker_started_observed(5) → read_submit_returned(6, rc=0) → cancel_requested(7) → cancel_returned(8, rc=0, CANCEL_ACCEPTED=1) → blocker_released(9) → read_callback(10, loop-owner tid, status=-125 result=-125 = UV_ECANCELED checked vs -errno.ECANCELED, same req_ptr as submit/cancel/cleanup) → read_cleanup(11) → buffer_reusable_after_completion(12) → blocker_after(13, status=0) → close_callback(14); READ_CALLBACK_COUNT=1, READ_CALLBACK_ERROR=1, CANCEL_RC=0; READ_LEN=-1, READ_HEX empty, no READ_CALLBACK_VALIDATED, no RESULT=OK; cleanups open/read/close = 1/1/1 with exactly one read_cleanup and one read_callback event; LOOP_ALIVE_AFTER_RUN=0, LOOP_CLOSE_RC=0, timeout=False. SOURCE_OBS section binds ownership/blocker/cancel/reuse/bounds anchors to host.cpp lines at the logged source sha256.
  - logs/run-step5-run-003-cancel.log — independent repetition, 27/27, same order/counts.
  - logs/run-step5-run-001-cancel.log — first invocation, 27/27, same order/counts/host sha256; preserved as generated (two SOURCE_OBS anchor selections in the runner were corrected to exact event/branch lines before run-002; host.cpp unchanged, all check counts identical).
  - logs/run-step5-run-002-success.log / run-step5-run-003-success.log — preserved successful path on the same candidate: 23/23 each, READ_LEN=20 == fixture (sha256 97f0dbc8…), submit < callback < cleanup < close, LIBUV_RC=0, cleanup 1/1/1.
  - logs/run-step5-run-002-reject.log / run-step5-run-003-reject.log — preserved Step 3 immediate-reject path: 24/24 each, INJECTED_RC=-22, LIBUV_RC=NOT_CALLED, no read callback, host exit 1 expected-negative FAIL_SUBMIT_REJECTED.
  - logs/run-step5-run-002-async.log / run-step5-run-003-async.log — preserved Step 4 async-error path: 26/26 each, LIBUV_RC=0 accepted, callback result=-21 UV_EISDIR same req_ptr, host exit 1 expected-negative FAIL_ASYNC_READ_ERROR.
  - logs/probe-asan-step5.log — auxiliary ASan/UBSan probe on the same source sha256: 33/33, no sanitizer finding on success/reject/async/cancel; cancel cases check accepted rc=0, UV_ECANCELED result, single callback/cleanup, reuse-after-completion ordering (stdout positions); argv boundary cases (unknown flag, 4097-char path, no args) exit 2 with usage; cancel case recorded with env UV_THREADPOOL_SIZE=1.
  - logs/compat-step5.log — backward-compatible comparison vs HEAD 97d8bbfc…: exit 0, COMPAT_RESULT=PASS; tracked touches confined to the status file; git diffs over step2/, step3/, step4/ empty; no existing test/src/production file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step5.log — cumulative comparison from the full task-start SHA a35bd10c25993937e578e981adc92c2c908fc7a4 (in the first packet, not deferred): exit 0 PASS; cumulative commits 4 (Steps 1–4); committed delta task-start..HEAD 144 paths and worktree-vs-task-start 144 paths, all confined to .pdca/status + .pdca/issue-104-105/, no sensitive paths; uncommitted tracked = status only; untracked non-ignored 0; ignored step5 candidate inputs 23 paths (check-ignore exit 0).
  - Versions/target in run logs (read at run time): g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 4 host runs (success+reject+async+cancel) + 4 fresh builds, recorded per scenario log.
- DO method notes: Context7 consulted before new libuv use (resolve-library-id → /libuv/libuv; query-docs for uv_cancel/uv_queue_work/UV_THREADPOOL_SIZE): uv_cancel cancels a pending request, fails if executing/finished, uv_fs_t supported, callback invoked in the future with req->result=UV_ECANCELED and freeing before the callback is unsafe; threadpool default 4 changed via UV_THREADPOOL_SIZE at startup; all fs ops run on the threadpool. Controlled-cancel method chosen by DO: force pool size 1, occupy it with a blocking uv_queue_work blocker whose started state the loop thread observes before submitting the read (read queued-not-started), call uv_cancel immediately after accepted submission on the same loop thread, release the blocker only after cancel acceptance, and touch the buffer (memset) only inside the terminal callback after exactly-once cleanup. The host fabricates no status in cancel mode; submission/cancel rc values are the real libuv returns recorded in the trace. Preserved paths share submit_read(): inject mode still returns UV_EINVAL without calling libuv. No loop stop is used anywhere; termination is natural drain. Host callback is not a generated-coroutine resume.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d49081426ffeOluOIJOJEYE5sc. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: one managed trigger/environment (single-thread pool + blocking uv_queue_work blocker on Linux x86_64, libuv 1.43.0); queued-not-started cancellation only — no cancel-vs-completion race, no already-executing cancel, no static ownership guarantee; LLVM-dependent #104 remainder and all #105 remain open; packet pending primary attestation (see header) — do not dispatch as ready until attested.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
