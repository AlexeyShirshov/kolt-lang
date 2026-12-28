#!/usr/bin/env python3
"""Assemble the Step 4 READY RECHECK receipt from exact sources (no transcription
of contracts). Verifies the attested evidence pair (FULL sha256; the abbreviated
mnemonic inside the literal attestation is NOT the digest), the evidence-copy
log control hash, frozen PLAN hash and unchanged candidate hashes before writing;
on any mismatch exits 1 and writes nothing (hold). Status/product read-only.

Includes: complete check.md verbatim + pdca-coder sections for Step 4 verbatim
+ exact plan/criteria refs + prior CHECK r1 + round-1 evidence +
literal PRIMARY ATTESTATION supplied by the driver.
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = os.path.join(ROOT, ".pdca/issue-104-105/rv1")
STEP4 = os.path.join(RV1, "step4")
OUT = os.path.join(STEP4, "check-receipt-step4-recheck-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
EVIDENCE_LOG = os.path.join(RV1, "logs/external-checkpoint-copy-evidence-step4.log")

ATTESTED_PAIR_SHA256 = "7a0996614ac58780f7063e1d082c21928b865c2f9f7715ceeb9fb8c1b0208e7c"
EVIDENCE_LOG_SHA256 = "7a802ff6aa292502a1029b8a2a5b2b3c247add23f5dcbb87ccdbb72f63573c18"
PLAN_SHA256 = "5ff3ddad84cc27b18abaa2dea8edfa3b056966c3ae22116dda7511173b823bf9"
EXPECTED = {
    "src/host.cpp": "3ee8f820ee303e6bac01426a66cc769b6ec3338b83fcb82ce6c86fe31a6a75d8",
    "do-report-step4.md": "de0d86fd0f7b36abc55c2dbb8edf4a8d335b19060fcd128ea646656f1504f448",
    "check-receipt-step4-ready.md": "1354ab072e0914815a8b0cf957ff537001e103b78afe2c7f8c9ede2215279293",
    "check-report-step4-r1.md": "c39fb0b674d602eb9173bb541ac83a77d2fd112b4cfcd99d5f2dbe226931c4cb",
    "logs/task-start-compat-step4.log": "a197efd466329012675a09aff2867be8904294eea70cf2b4a9dfc7a086fd6e16",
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

ATTESTATION = """PRIMARY ATTESTATION — step-4 evidence checkpoint pair (N=4/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 7a0996614ac58780f7063e1d082c21928b865c2f9f7715ceeb9fb8c1b0208e7c; cmp exit 0; sizes 100763/100763. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-step4.log`.
- Independent spot-check of the compatibility claim: `git diff --name-only a35bd10c2 HEAD | wc -l` = 106, and filtering out `^.pdca/` yields ZERO paths — all 106 committed changed paths vs release base a35bd10c2 are under `.pdca/`; working tree shows only the modified status file (step-4 candidate uncommitted). No production build/test files touched in committed delta.

Attested: checkpoint pair byte-identical (binds 7a099661…2018e7c, superseding 3ad43c16…); compatibility spot-check consistent with executor evidence.

Proceed with recheck of step 4. No commit before acceptance; no publication."""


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
    # Hold on any mismatch: full attested pair + log control + plan + unchanged candidate.
    if sha(STATUS) != ATTESTED_PAIR_SHA256 or sha(EXTERNAL) != ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested FULL sha256", file=sys.stderr)
        return 1
    if sha(EVIDENCE_LOG) != EVIDENCE_LOG_SHA256:
        print("HOLD: evidence-copy log control hash mismatch", file=sys.stderr)
        return 1
    if sha(os.path.join(RV1, "plan-step4-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    for rel_name, want in EXPECTED.items():
        got = sha(os.path.join(STEP4, rel_name))
        if got != want:
            print(f"HOLD: candidate/evidence hash mismatch {rel_name}: got {got} want {want}", file=sys.stderr)
            return 1
    check_md = open(os.path.join(BASE, "references", "check.md")).read()
    coder_md = open(CODER).read()
    sections = extract_sections(coder_md)
    if len(sections) != len(HEADINGS):
        print(f"HOLD: extracted {len(sections)}/{len(HEADINGS)} sections", file=sys.stderr)
        return 1
    rel = [
        "src/host.cpp", "run_host.py", "probe_asan.py", "collect_compat.py",
        "copy_checkpoint.py", "build_packet.py", "build_ready_receipt.py",
        "README.md", "do-report-step4.md",
        "check-packet-step4-pending-attestation.md", "check-receipt-step4-ready.md",
        "check-report-step4-r1.md", "collect_task_start_compat.py",
        "copy_checkpoint_evidence.py",
        "logs/run-step4-run-001-success.log", "logs/run-step4-run-001-reject.log",
        "logs/run-step4-run-001-async.log",
        "logs/run-step4-run-002-success.log", "logs/run-step4-run-002-reject.log",
        "logs/run-step4-run-002-async.log",
        "logs/run-step4-run-003-success.log", "logs/run-step4-run-003-reject.log",
        "logs/run-step4-run-003-async.log",
        "logs/probe-asan-step4.log", "logs/compat-step4.log",
        "logs/task-start-compat-step4.log",
    ]
    files = {name: sha(os.path.join(STEP4, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 4 RECHECK READY (evidence checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: unchanged frozen candidate; evidence-only round 1 closed the sole CHECK r1 gap; evidence checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to recheck. Candidate, status, product and counters are preserved unchanged by this packaging (no status/product mutation, no tests run here, no new attempt).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 4 (verbatim)\n")
    for s in sections:
        parts.append("\n" + s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 4 RECHECK ready (evidence-only round 1 `step4-task-start-compat`; candidate unchanged).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 7a0996614ac58780f7063e1d082c21928b865c2f9f7715ceeb9fb8c1b0208e7c, attested evidence pair; abbreviated mnemonic inside the literal attestation is not the digest)
- Evidence root (Step 4): .pdca/issue-104-105/rv1/step4/
- Form/scope: pdca-incremental campaign issue-104-105, Step 4 only; overlay pdca-coder; ONE real async uv_fs_read error delivered via the read callback after an accepted submission in the isolated successor host (directory trigger; no injection in async mode), no false success, exactly-once cleanup, preserved success + immediate-reject paths; no LLVM/production/normal-build changes, no hand-written coroutine substitute. #105 not opened.
- Counters (from status; verify against it): Cycle N=4, Plan revision r=1, Attempt n=1/3 (unchanged by evidence round), contract rv1. Step 3 closed N=3/r=1/n=1/3 (ACT completed, accepted, commit 83dc1f64040ede00752b1e07b152854bc115a68f); Steps 1–2 closed history preserved.
- Defect history: Step 4 — none. Campaign Steps 1–3 history preserved in status.
- Criteria sources (exact refs): Step 4 boundary PLAN `.pdca/issue-104-105/rv1/plan-step4-boundary.md` sha256 5ff3ddad84cc27b18abaa2dea8edfa3b056966c3ae22116dda7511173b823bf9 (104-HOST-ASYNC-1..3; derived from 104-ST3/104-ST4/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Prior CHECK (first CHECK, unchanged candidate): `check-report-step4-r1.md` sha256 c39fb0b674d602eb9173bb541ac83a77d2fd112b4cfcd99d5f2dbe226931c4cb (ses_d4914575dffeGq0qlXS5STCp76) — verdict `not accepted` at N=4/r=1/n=1/3: 104-HOST-ASYNC-1/2/3 met; pdca-coder §Existing-test compatibility unverified (compat-step4.log covered only the Step 4 delta vs Step 3 HEAD; task-start comparison missing — confirmed evidence gap, no compatibility violation established); Git/checkpoint and §Security boundaries met; early runner failure run-001-async confirmed non-blocking; no host defects confirmed. Route was CHECK → DO evidence-only, action `step4-task-start-compat` round 1. First-check receipt: `check-receipt-step4-ready.md` sha256 1354ab072e0914815a8b0cf957ff537001e103b78afe2c7f8c9ede2215279293.
- Round-1 closure (evidence-only; candidate/product/counters unchanged, no reruns, no new attempt): `logs/task-start-compat-step4.log` sha256 a197efd466329012675a09aff2867be8904294eea70cf2b4a9dfc7a086fd6e16 (collector `collect_task_start_compat.py` sha256 5ef8c2f93002deac33f3fd172041461b32fb805a9c8719b7557a8d865554bef5, exit 0, PASS): in-place comparison task-start a35bd10c25993937e578e981adc92c2c908fc7a4 → frozen candidate — 3 cumulative commits (f9232616a…, 69391ec38…, 83dc1f640…); committed delta task-start..HEAD = 106 tracked paths and worktree-vs-task-start = 106 paths, all confined to .pdca/status + .pdca/issue-104-105/ (zero allowed-surface violations, zero sensitive test/src/build-config touches); uncommitted tracked = status file only; untracked non-ignored = 0; ignored step4 candidate inputs = 25 paths under the isolated .pdca surface (check-ignore exit 0); HEAD verified 83dc1f640… and host sha256 unchanged 3ee8f820…75d8 (full hashes in the log). Existing tests were not rerun (evidence-only round; recorded in the log). Evidence checkpoint refresh log: `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-step4.log` sha256 7a802ff6aa292502a1029b8a2a5b2b3c247add23f5dcbb87ccdbb72f63573c18 (cp/cmp exits 0, both hashes 7a099661…0208e7c full form, UTC/sizes inside).
- Accepted basis: Step 3 host @83dc1f64040ede00752b1e07b152854bc115a68f (`step3/src/host.cpp` sha256 dbb8b3d97c3f0a32d3e8ac0413585440005e9e81fdfe842b59b3f4819e73baac; `step3/check-report-step3-accepted.md`); Step 2/3 files untouched by Step 4.
- Frozen candidate (Step 4, source-bound and UNCHANGED since first CHECK; compiled binaries are reproducible runner output and were removed after runs):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/task-start-compat-step4.log — round-1 closure evidence (see above): method, per-command exits, coverage counts and PASS result bound to host sha256 3ee8f820…75d8 and HEAD 83dc1f640….
  - logs/run-step4-run-002-async.log — build exit 0; host exit 1 (expected-negative FAIL_ASYNC_READ_ERROR); checks 26/26; submit ACCEPTED by real libuv (LIBUV_RC=0, NOT_INJECTED, no FAULT_INJECTION); same req_ptr submit(4) → callback(5, -21 UV_EISDIR, loop-owner tid) → cleanup(6) → close_callback(7); no false success (READ_LEN=-1, READ_HEX empty, no READ_CALLBACK_VALIDATED); cleanups 1/1/1; LOOP_CLOSE_RC=0. SOURCE_OBS anchors bind ownership/bounds to host.cpp lines at the logged sha256.
  - logs/run-step4-run-003-async.log — independent repetition, 26/26. logs/run-step4-run-001-async.log — preserved FAILED runner 25/26 (regex bug; host trace correct; non-blocking per CHECK r1).
  - logs/run-step4-run-002-success.log / run-step4-run-003-success.log — preserved success path 23/23 each. logs/run-step4-run-002-reject.log / run-step4-run-003-reject.log — preserved immediate-reject path 24/24 each (INJECTED_RC=-22, LIBUV_RC=NOT_CALLED, no callback).
  - logs/probe-asan-step4.log — ASan/UBSan 25/25 on the same source sha256 incl. argv boundaries (exit 2). logs/compat-step4.log — Step 4 delta vs Step 3 HEAD PASS (superseded as the sole compat evidence by the task-start comparison above).
  - Versions/target in run logs: g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 3 host runs + 3 fresh builds.
- DO method notes (unchanged candidate): Context7 consulted before new libuv use (/libuv/libuv; req->result<0 delivered in callback; uv_fs_req_cleanup mandatory). Directory trigger: open O_RDONLY succeeds, real uv_fs_read submitted rc=0, worker pread EISDIR arrives as callback result; host fabricates nothing in async mode. Round 1 changed no product/test/input: only the comparison collector+log, the pinned CHECK report, and status bookkeeping were added.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d491a214bffe5583CfDNL4dYDF. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: one managed trigger/environment (directory pread EISDIR, Linux x86_64, libuv 1.43.0); observed lifetime behaviour, not a static ownership guarantee; cancellation/races, LLVM-dependent #104 remainder and all #105 remain open.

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
