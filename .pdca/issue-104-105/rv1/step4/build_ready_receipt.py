#!/usr/bin/env python3
"""Assemble the Step 4 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies the attested freeze pair, frozen PLAN hash and frozen
candidate hashes before writing; on any mismatch it exits 1 and writes
nothing (hold). Candidate and status are read-only inputs; nothing modified.

Includes: complete check.md verbatim + pdca-coder sections for Step 4 verbatim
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
STEP4 = os.path.join(RV1, "step4")
OUT = os.path.join(STEP4, "check-receipt-step4-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "3ad43c163e9ffa0116ccc96c5ee68ba03528c092b521255a49b24301660fc4f1"
PLAN_SHA256 = "5ff3ddad84cc27b18abaa2dea8edfa3b056966c3ae22116dda7511173b823bf9"
EXPECTED = {
    "src/host.cpp": "3ee8f820ee303e6bac01426a66cc769b6ec3338b83fcb82ce6c86fe31a6a75d8",
    "do-report-step4.md": "de0d86fd0f7b36abc55c2dbb8edf4a8d335b19060fcd128ea646656f1504f448",
    "check-packet-step4-pending-attestation.md": "3113cf7cb666c5e30c7ce70c8ecb4cdd82394a1f8c3ebbabde2e67e5a583d614",
    "logs/run-step4-run-002-async.log": "0ea41f37d9834184cd83c9f4b081ad86ab6719401c063638453969a6fa2508c1",
    "logs/run-step4-run-002-success.log": "13c843d061d9aad8e34bdd23629f38e9281e11fbaae3c5de204fc30c4810aadb",
    "logs/run-step4-run-002-reject.log": "cccb42b2dfe6329b2f681895154a0b9556baa69eb1b767026e6cadfaf156a30e",
    "logs/probe-asan-step4.log": "90efda2b7c594ff3aad2dfe8aa9f531e275f79be8e5c36c60cabaf353205c21f",
    "logs/compat-step4.log": "a666831d0aa2b49b3771cf15956272dbf3635222d6c0d80db2c9a4289cc00916",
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

ATTESTATION = """PRIMARY ATTESTATION — step-4 freeze checkpoint pair (N=4/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 3ad43c163e9ffa0116ccc96c5ee68ba03528c092b521255a49b24301660fc4f1 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step4.log`)
- cmp exit 0; sizes 94590/94590; mtimes 2026-12-27 14:52:40 +0500 / 14:52:45 +0500.
- Git: only status file modified-uncommitted; no step-4 commit yet.

Attested: same current record accessible externally, byte-identical. Binds to 3ad43c16…160fc4f1, superseding 0ddc923e… pair.

Proceed with independent CHECK of frozen step-4 candidate (real async EISDIR via callback 26/26, success path 23/23, immediate rejection 24/24, ASan/UBSan 25/25 as reported). No commit before acceptance; no publication."""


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
    if sha(os.path.join(RV1, "plan-step4-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    for rel_name, want in EXPECTED.items():
        got = sha(os.path.join(STEP4, rel_name))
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
        "copy_checkpoint.py", "build_packet.py", "README.md", "do-report-step4.md",
        "check-packet-step4-pending-attestation.md",
        "logs/run-step4-run-001-success.log", "logs/run-step4-run-001-reject.log",
        "logs/run-step4-run-001-async.log",
        "logs/run-step4-run-002-success.log", "logs/run-step4-run-002-reject.log",
        "logs/run-step4-run-002-async.log",
        "logs/run-step4-run-003-success.log", "logs/run-step4-run-003-reject.log",
        "logs/run-step4-run-003-async.log",
        "logs/probe-asan-step4.log", "logs/compat-step4.log",
    ]
    files = {name: sha(os.path.join(STEP4, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 4 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 4 (verbatim)\n")
    for s in sections:
        parts.append("\n" + s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 4 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 3ad43c163e9ffa0116ccc96c5ee68ba03528c092b521255a49b24301660fc4f1, attested freeze pair)
- Evidence root (Step 4): .pdca/issue-104-105/rv1/step4/
- Form/scope: pdca-incremental campaign issue-104-105, Step 4 only; overlay pdca-coder; ONE real async uv_fs_read error delivered via the read callback after an accepted submission in the isolated successor host (directory trigger; no injection in async mode), no false success, exactly-once cleanup, preserved success + immediate-reject paths; no LLVM/production/normal-build changes, no hand-written coroutine substitute. #105 not opened.
- Counters (from status; verify against it): Cycle N=4, Plan revision r=1, Attempt n=1/3, contract rv1. Step 3 closed N=3/r=1/n=1/3 (ACT completed, accepted, commit 83dc1f64040ede00752b1e07b152854bc115a68f); Steps 1–2 closed history preserved.
- Defect history: Step 4 — none. Campaign Steps 1–3 history preserved in status.
- Criteria sources (exact refs): Step 4 boundary PLAN `.pdca/issue-104-105/rv1/plan-step4-boundary.md` sha256 5ff3ddad84cc27b18abaa2dea8edfa3b056966c3ae22116dda7511173b823bf9 (104-HOST-ASYNC-1..3; derived from 104-ST3/104-ST4/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 3 host @83dc1f64040ede00752b1e07b152854bc115a68f (`step3/src/host.cpp` sha256 dbb8b3d97c3f0a32d3e8ac0413585440005e9e81fdfe842b59b3f4819e73baac; `step3/check-report-step3-accepted.md`); Step 2/3 files untouched by Step 4.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 0ddc923e51e446875711d9d0bd29b2f927effd7998590da0aca6228bbc6225ab (cmp exit 0, 80550/80550; log `../logs/external-checkpoint-copy-boundary-step4.log`).
- Frozen candidate (Step 4, source-bound; compiled binaries are reproducible runner output and were removed after runs):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step4-run-002-async.log — build exit 0; host exit 1 (expected-negative identity FAIL_ASYNC_READ_ERROR); checks 26/26; READ_SUBMIT_SOURCE=LIBUV, LIBUV_RC=0 (submission ACCEPTED), INJECTED_RC=NOT_INJECTED, ASYNC_READ_SUBMIT real_libuv_call=1 marker, no FAULT_INJECTION; same req_ptr read_submit_returned=4 → read_callback=5 (loop-owner tid, status=-21 result=-21 = UV_EISDIR checked vs -errno.EISDIR) → read_cleanup=6 → close_callback=7; READ_CALLBACK_COUNT=1, READ_CALLBACK_ERROR=1; READ_LEN=-1, READ_HEX empty, no READ_CALLBACK_VALIDATED, no RESULT=OK; cleanups open/read/close = 1/1/1 with exactly one read_cleanup event; LOOP_ALIVE_AFTER_RUN=0, LOOP_CLOSE_RC=0, timeout=False. SOURCE_OBS section binds ownership/last-use/bounds/async anchors to host.cpp lines at the logged source sha256.
  - logs/run-step4-run-003-async.log — independent repetition, 26/26, same order/counts.
  - logs/run-step4-run-001-async.log — preserved FAILED runner invocation (25/26): the single FAIL was a runner regex bug (double-escaped \\S in the req_ptr parser); host trace correct. Retained separately, not carried onto runs 002/003 (runner fixed; host.cpp unchanged across 001–003, sha256 in every log).
  - logs/run-step4-run-002-success.log / run-step4-run-003-success.log — preserved successful path on the same candidate: 23/23 each, READ_LEN=20 == fixture (sha256 97f0dbc8…), submit < callback < cleanup < close, LIBUV_RC=0, cleanup 1/1/1.
  - logs/run-step4-run-002-reject.log / run-step4-run-003-reject.log — preserved Step 3 immediate-reject path on the same candidate: 24/24 each, INJECTED_RC=-22, LIBUV_RC=NOT_CALLED, no read callback, host exit 1 expected-negative FAIL_SUBMIT_REJECTED.
  - logs/probe-asan-step4.log — auxiliary ASan/UBSan probe on the same source sha256: 25/25, no sanitizer finding on success/reject/async; argv boundary cases (unknown flag, 4097-char path, no args) exit 2 with usage.
  - logs/compat-step4.log — backward-compatible comparison vs HEAD 83dc1f640…: exit 0, COMPAT_RESULT=PASS; tracked touches confined to the status file; git diffs over step2/ and step3/ empty; no existing test/src/production file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - Versions/target in run logs (read at run time): g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 3 host runs (success+reject+async) + 3 fresh builds, recorded per scenario log.
- DO method notes: Context7 consulted before new libuv use (resolve-library-id → /libuv/libuv; query-docs served v1.51.0 docs for the requested 1.43.0: req->result<0 means error delivered in the callback; uv_fs_req_cleanup must always be called on fs requests). Async trigger chosen by DO: the runner passes a directory (`build/inputdir`); uv_fs_open(O_RDONLY) succeeds, uv_fs_read is submitted to real libuv (submit rc=0 recorded), and the worker pread EISDIR arrives as the callback result — the host fabricates no status in this mode and reports no bytes as read. Preserved paths share submit_read(): inject mode still returns UV_EINVAL without calling libuv. No loop stop is used anywhere; termination is natural drain. Host callback is not a generated-coroutine resume.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d491a214bffe5583CfDNL4dYDF. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: one managed trigger/environment (directory pread EISDIR on Linux x86_64, libuv 1.43.0); observed lifetime behaviour, not a static ownership guarantee; cancellation/races, LLVM-dependent #104 remainder and all #105 remain open.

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
