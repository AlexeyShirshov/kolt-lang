#!/usr/bin/env python3
"""Assemble the Step 5 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies the attested freeze pair, frozen PLAN hash and frozen
candidate hashes before writing; on any mismatch it exits 1 and writes
nothing (hold). Candidate and status are read-only inputs; nothing modified.

Includes: complete check.md verbatim + pdca-coder sections for Step 5 verbatim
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
STEP5 = os.path.join(RV1, "step5")
OUT = os.path.join(STEP5, "check-receipt-step5-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "c4d21ca99b0f4861343889bf034ae499ecf17316e948b3da3397be45eb51a45b"
PLAN_SHA256 = "ab1fbdadec4a2388f1fa56a180f56ec2563d3f486ff9eb6b49ea34dcb8cf6c11"
EXPECTED = {
    "src/host.cpp": "d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169",
    "do-report-step5.md": "883b22433690df2beeb43ff0de7fe779850a0899086d4aea821210cb73309bea",
    "check-packet-step5-pending-attestation.md": "87ec05541685a1bf0bc7a07de0fe20e816a93952a8698ba66e7287a1d2212fda",
    "logs/run-step5-run-002-cancel.log": "b89b767d8159b86b966c10d2915380de31d0b3ccd9ef1c43c1fcc4f23f5b13c1",
    "logs/run-step5-run-002-success.log": "72670699a938eaa73eaa069f76e897e53acb7a637d9ee5ce5c195c24f7faa5ed",
    "logs/run-step5-run-002-reject.log": "acb2fc22af2918425943debae641cbc58aab470a8f07893b9c537718238ad57b",
    "logs/run-step5-run-002-async.log": "3c2a9e578faaeb95141f2e7be9df6dd7ca3831427763cd544ff3bc8b4a66d7fe",
    "logs/probe-asan-step5.log": "c860670d9dd4b044c76f8b057c8bf6204ccf0e7f454d7fc4019c47add0abb5a2",
    "logs/compat-step5.log": "4556783da6faa7c7394a9cff0227de9c2a841649c1f676054737e1f969d64648",
    "logs/task-start-compat-step5.log": "6bee4659926f01be14e794b85cfcdb267d346ea03894ce49d9aad0dc581bdaf2",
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

ATTESTATION = """PRIMARY ATTESTATION — step-5 freeze checkpoint pair (N=5/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c4d21ca99b0f4861343889bf034ae499ecf17316e948b3da3397be45eb51a45b (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step5.log`)
- cmp exit 0; sizes 131360/131360; mtimes 2026-12-27 15:13:05 +0500 / 15:13:08 +0500.
- Git: only status file modified-uncommitted; no step-5 commit yet.

Attested: same current record accessible externally, byte-identical. Binds to c4d21ca9…51a45b, superseding ed63c5ce… pair.

Proceed with independent CHECK of frozen step-5 candidate (real cancellation accepted → UV_ECANCELED via same-request callback ×3 runs, buffer reused only after callback+cleanup, prior three scenarios intact, ASan/UBSan 33/33 as reported). No commit before acceptance; no publication."""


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
    if sha(os.path.join(RV1, "plan-step5-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    for rel_name, want in EXPECTED.items():
        got = sha(os.path.join(STEP5, rel_name))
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
        "README.md", "do-report-step5.md",
        "check-packet-step5-pending-attestation.md",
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
    parts.append("# CHECK receipt — Step 5 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 5 (verbatim)\n")
    for s in sections:
        parts.append("\n" + s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 5 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 c4d21ca99b0f4861343889bf034ae499ecf17316e948b3da3397be45eb51a45b, attested freeze pair)
- Evidence root (Step 5): .pdca/issue-104-105/rv1/step5/
- Form/scope: pdca-incremental campaign issue-104-105, Step 5 only; overlay pdca-coder; ONE real cancellation of an already accepted uv_fs_read in the isolated successor host (uv_cancel accepted after accepted submission, terminal UV_ECANCELED callback, buffer/request valid until completion, reuse only after completion+cleanup), preserved success + immediate-reject + async-error paths; no LLVM/production/normal-build changes, no hand-written coroutine substitute. #105 not opened.
- Counters (from status; verify against it): Cycle N=5, Plan revision r=1, Attempt n=1/3, contract rv1. Step 4 closed N=4/r=1/n=1/3 (ACT completed, accepted, commit 97d8bbfc6600cf5a7680fa0e2b5dfe0d4125f73f); Steps 1–3 closed history preserved.
- Defect history: Step 5 — none. Campaign Steps 1–4 history preserved in status.
- Criteria sources (exact refs): Step 5 boundary PLAN `.pdca/issue-104-105/rv1/plan-step5-boundary.md` sha256 ab1fbdadec4a2388f1fa56a180f56ec2563d3f486ff9eb6b49ea34dcb8cf6c11 (104-HOST-CANCEL-1..3; derived from 104-ST3/104-ST4/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 4 host @97d8bbfc6600cf5a7680fa0e2b5dfe0d4125f73f (`step4/src/host.cpp` sha256 3ee8f820ee303e6bac01426a66cc769b6ec3338b83fcb82ce6c86fe31a6a75d8; `step4/check-report-step4-accepted.md`); Step 2/3/4 files untouched by Step 5.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 ed63c5ce41240a9938e8c6344977e18f8dddbae993b78c221938ec5cdadb7fec (cmp exit 0, 113779/113779; log `../logs/external-checkpoint-copy-boundary-step5.log`).
- Frozen candidate (Step 5, source-bound; compiled binaries are reproducible runner output and were removed after runs):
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
  - logs/probe-asan-step5.log — auxiliary ASan/UBSan probe on the same source sha256: 33/33, no sanitizer finding on success/reject/async/cancel; cancel cases check accepted rc=0, UV_ECANCELED result, single callback/cleanup, reuse-after-completion ordering; argv boundary cases (unknown flag, 4097-char path, no args) exit 2 with usage; cancel case recorded with env UV_THREADPOOL_SIZE=1.
  - logs/compat-step5.log — backward-compatible comparison vs HEAD 97d8bbfc…: exit 0, COMPAT_RESULT=PASS; tracked touches confined to the status file; git diffs over step2/, step3/, step4/ empty; no existing test/src/production file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step5.log — cumulative comparison from the full task-start SHA a35bd10c25993937e578e981adc92c2c908fc7a4 (in the first packet, not deferred): exit 0 PASS; cumulative commits 4 (Steps 1–4); committed delta task-start..HEAD 144 paths and worktree-vs-task-start 144 paths, all confined to .pdca/status + .pdca/issue-104-105/, no sensitive paths; uncommitted tracked = status only; untracked non-ignored 0; ignored step5 candidate inputs 23 paths (check-ignore exit 0).
  - Versions/target in run logs (read at run time): g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 4 host runs (success+reject+async+cancel) + 4 fresh builds, recorded per scenario log.
- DO method notes: Context7 consulted before new libuv use (resolve-library-id → /libuv/libuv; query-docs for uv_cancel/uv_queue_work/UV_THREADPOOL_SIZE): uv_cancel cancels a pending request, fails if executing/finished, uv_fs_t supported, callback invoked in the future with req->result=UV_ECANCELED and freeing before the callback is unsafe; threadpool default 4 changed via UV_THREADPOOL_SIZE at startup; all fs ops run on the threadpool. Controlled-cancel method chosen by DO: force pool size 1, occupy it with a blocking uv_queue_work blocker whose started state the loop thread observes before submitting the read (read queued-not-started), call uv_cancel immediately after accepted submission on the same loop thread, release the blocker only after cancel acceptance, and touch the buffer (memset) only inside the terminal callback after exactly-once cleanup. The host fabricates no status in cancel mode; submission/cancel rc values are the real libuv returns recorded in the trace. Preserved paths share submit_read(): inject mode still returns UV_EINVAL without calling libuv. No loop stop is used anywhere; termination is natural drain. Host callback is not a generated-coroutine resume.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d49081426ffeOluOIJOJEYE5sc. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: one managed trigger/environment (single-thread pool + blocking uv_queue_work blocker on Linux x86_64, libuv 1.43.0); queued-not-started cancellation only — no cancel-vs-completion race, no already-executing cancel, no static ownership guarantee; LLVM-dependent #104 remainder and all #105 remain open.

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
