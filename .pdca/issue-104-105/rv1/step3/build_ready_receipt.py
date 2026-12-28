#!/usr/bin/env python3
"""Assemble the Step 3 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies the attested checkpoint pair and frozen PLAN hash
before writing; on any mismatch it exits 1 and writes nothing (hold).

Includes: complete check.md verbatim + pdca-coder sections for Step 3
verbatim + frozen-plan/original refs + source-bound evidence hashes +
the literal PRIMARY ATTESTATION supplied by the driver.
Candidate and status are read-only inputs here; nothing is modified.
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = os.path.join(ROOT, ".pdca/issue-104-105/rv1")
STEP3 = os.path.join(RV1, "step3")
OUT = os.path.join(STEP3, "check-receipt-step3-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "0555186ff5313382c588003c55f31663f18dd79c7aac73caef1673f34baefff7"
PLAN_SHA256 = "a7dcc224077de11909c18815b10c1fe785e131e31f91b1151654a219f42ea8e0"

HEADINGS = [
    "## Existing-test compatibility",
    "### Code evidence requirements",
    "### Semantic probes",
    "### Coverage evidence lifecycle",
    "### Build and test command forms",
    "### Test run safety (every phase",
    "### Security boundaries",
]

ATTESTATION = """PRIMARY ATTESTATION — step-3 freeze checkpoint pair (N=3/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0555186ff5313382c588003c55f31663f18dd79c7aac73caef1673f34baefff7 (identical; matches reported prefix/suffix and log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step3.log`)
- cmp exit 0; sizes 69777/69777; mtimes 2026-12-27 14:36:42 +0500 / 14:36:43 +0500.
- Git: only status file modified-uncommitted; no step-3 commit yet.

Attested: same current record accessible externally, byte-identical. Binds to 0555186f…baefff7, superseding ba2c2bcb… pair.

Proceed with independent CHECK of frozen step-3 candidate (success path 22/22, immediate-rejection injection 23/23 host exit 1, ASan/UBSan probe 19/19, first runner failure preserved in log). No commit before acceptance; no publication."""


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
    # Hold on any source mismatch: verify attested pair + frozen plan first.
    if sha(STATUS) != ATTESTED_PAIR_SHA256 or sha(EXTERNAL) != ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested sha256", file=sys.stderr)
        return 1
    if sha(os.path.join(RV1, "plan-step3-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    check_md = open(os.path.join(BASE, "references", "check.md")).read()
    coder_md = open(CODER).read()
    sections = extract_sections(coder_md)
    if len(sections) != len(HEADINGS):
        print(f"HOLD: extracted {len(sections)}/{len(HEADINGS)} sections", file=sys.stderr)
        return 1
    rel = [
        "src/host.cpp", "run_host.py", "collect_compat.py", "probe_asan.py",
        "build_packet.py", "README.md", "do-report-step3.md",
        "check-packet-step3-pending-attestation.md",
        "logs/run-step3-run-001-success.log", "logs/run-step3-run-001-reject.log",
        "logs/run-step3-run-002-success.log", "logs/run-step3-run-002-reject.log",
        "logs/run-step3-run-003-success.log", "logs/run-step3-run-003-reject.log",
        "logs/probe-asan-step3.log", "logs/compat-step3.log",
    ]
    files = {name: sha(os.path.join(STEP3, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 3 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 3 (verbatim)\n")
    for s in sections:
        parts.append("\n" + s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 3 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 0555186ff5313382c588003c55f31663f18dd79c7aac73caef1673f34baefff7, attested pair)
- Evidence root (Step 3): .pdca/issue-104-105/rv1/step3/
- Form/scope: pdca-incremental campaign issue-104-105, Step 3 only; overlay pdca-coder; deterministic immediate uv_fs_read submission failure via fault injection in the isolated successor host (not open failure, not async callback failure), no callback/wait, exactly-once cleanup, success path preserved; no LLVM/production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=3, Plan revision r=1, Attempt n=1/3, contract rv1. Step 2 closed N=2/r=1/n=1/3 (ACT completed, accepted, commit 69391ec38a5a18a268760e444e01104a537a5fc2); Step 1 closed N=1/r=1/n=3/3 preserved.
- Defect history: Step 3 — none. Campaign Steps 1–2 history preserved in status.
- Criteria sources (exact refs): Step 3 boundary PLAN `.pdca/issue-104-105/rv1/plan-step3-boundary.md` sha256 a7dcc224077de11909c18815b10c1fe785e131e31f91b1151654a219f42ea8e0 (104-HOST-REJECT-1..3; derived from 104-E2/104-ST4 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 2 host @69391ec38a5a18a268760e444e01104a537a5fc2 (`step2/src/host.cpp` sha256 7dfd5f29e3d05969305494de0452846ad125a93f60e5d5b24ed30203e64785db; `step2/check-report-step2-accepted.md`); Step 2 files untouched by Step 3.
- Frozen candidate (Step 3, source-bound; compiled binaries are reproducible runner output and were removed after runs):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step3-run-002-reject.log — build exit 0; host exit 1 (expected-negative identity FAIL_SUBMIT_REJECTED); checks 23/23; INJECTED_RC=-22 (UV_EINVAL checked vs -errno.EINVAL), LIBUV_RC=NOT_CALLED, FAULT_INJECTION line present; events open_callback=3 → read_submit_returned=4 (source=INJECTED, op_id=1) → read_cleanup=5 → close_callback=6; READ_CALLBACK_COUNT=0 and no read_callback event; READ_LEN=-1, READ_HEX empty; cleanups open/read/close = 1/1/1 with exactly one read_cleanup event; LOOP_ALIVE_AFTER_RUN=0, LOOP_CLOSE_RC=0, timeout=False. SOURCE_OBS section binds ownership/last-use/bounds to host.cpp lines at the logged source sha256.
  - logs/run-step3-run-003-reject.log — independent repetition, 23/23, same order/counts.
  - logs/run-step3-run-001-reject.log — preserved FAILED runner invocation (22/23): the single FAIL was a runner parser bug on the RESULT line suffix; host trace correct. Retained separately, not carried onto runs 002/003 (runner fixed; host.cpp unchanged across 001–003, sha256 in every log).
  - logs/run-step3-run-002-success.log / run-step3-run-003-success.log — preserved successful path on the same candidate: 22/22 each, READ_LEN=20 == fixture (sha256 97f0dbc8…), submit < callback < cleanup < close, LIBUV_RC=0, cleanup 1/1/1.
  - logs/probe-asan-step3.log — auxiliary ASan/UBSan probe on the same source sha256: 19/19, no sanitizer finding on success or reject; argv boundary cases (unknown flag, 4097-char path, no args) exit 2 with usage.
  - logs/compat-step3.log — backward-compatible comparison vs HEAD 69391ec38…: exit 0, COMPAT_RESULT=PASS; tracked touches confined to the status file; git diff over step2/ empty; no existing test/src/production file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - Versions/target in run logs (read at run time): g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 2 host runs (success+reject) + 2 fresh builds, recorded per scenario log.
- DO method notes: Context7 consulted before new libuv use (resolve-library-id → /libuv/libuv; query-docs served v1.51.0 docs for the requested 1.43.0: callback-taking function returning an error never calls the callback; uv_fs_req_cleanup must always be called on fs requests). Injection: submit_read() returns UV_EINVAL without calling libuv in inject mode, so injected vs actual libuv status stays distinguished (INJECTED_RC vs LIBUV_RC=NOT_CALLED; success mode reports the real LIBUV_RC). On rejection the host cleans the read request exactly once (guarded), submits close for the acquired file, and never stops the loop — termination is the natural drain via the close callback, which is what distinguishes no-callback from a timeout stop. No open failure and no async callback failure are claimed; host callback is not a generated-coroutine resume.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK.
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d492759e1ffeSeVm8iRgxTrSDr. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: injected submission rejection only (real libuv immediate-return internals not exercised); one scenario/environment; observed lifetime behaviour, not a static ownership guarantee; async failure/cancellation/races, LLVM-dependent #104 remainder and all #105 remain open.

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
