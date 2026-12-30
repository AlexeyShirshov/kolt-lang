#!/usr/bin/env python3
"""Assemble the Step 2 CHECK packet from exact sources (no transcription).

Includes: complete pdca/references/check.md verbatim + the PLAN-selected
pdca-coder overlay sections verbatim (extracted heading-to-heading from
the loaded skill file) + Cycle brief. Output is PENDING primary
attestation of the external checkpoint pair (not a ready receipt).
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP2 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step2"
OUT = os.path.join(STEP2, "check-packet-step2-pending-attestation.md")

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
    for idx, (start, _title) in enumerate(starts):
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
    files = {
        "src/host.cpp": sha(os.path.join(STEP2, "src/host.cpp")),
        "run_host.py": sha(os.path.join(STEP2, "run_host.py")),
        "collect_compat.py": sha(os.path.join(STEP2, "collect_compat.py")),
        "README.md": sha(os.path.join(STEP2, "README.md")),
        "logs/run-step2-run-002.log": sha(os.path.join(STEP2, "logs/run-step2-run-002.log")),
        "logs/run-step2-run-003.log": sha(os.path.join(STEP2, "logs/run-step2-run-003.log")),
        "logs/run-step2-run-001.log": sha(os.path.join(STEP2, "logs/run-step2-run-001.log")),
        "logs/compat-step2.log": sha(os.path.join(STEP2, "logs/compat-step2.log")),
        "do-report-step2.md": sha(os.path.join(STEP2, "do-report-step2.md")),
    }
    parts = []
    parts.append("# CHECK packet — Step 2 (PENDING primary attestation of external checkpoint pair; NOT a ready receipt)\n")
    parts.append("Status of this packet: candidate frozen by DO; dispatch to CHECK only after fresh primary attestation of the boundary/freeze checkpoint pair (source status sha256 == external copy sha256, cmp exit 0). Until then it is a candidate-bound packet, not a ready-for-CHECK receipt.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("\n## Overlay: pdca-coder sections selected by Step 2 PLAN (verbatim)\n")
    for s in sections:
        parts.append("\n" + s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 2 candidate freeze (pending attestation; not ready).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 2): .pdca/issue-104-105/rv1/step2/
- Form/scope: pdca-incremental campaign issue-104-105, Step 2 only; overlay pdca-coder; isolated libuv host, no LLVM/coroutine/production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=1, Plan revision r=1, Attempt n=1/3, contract rv1. Step 1 closed N=1/r=1/n=3/3 (ACT completed, accepted, commit f9232616a2cf2a795f57e41c740aa4852e8f171a).
- Defect history: Step 2 — none. Campaign/Step 1 history preserved in status (B3-managed-await-boundary, B3-native-gap-evidence, B3-llvm-free-scope, B4-checkpoint-current-attempt; all confirmed fixed / no recurrence at Step 1 acceptance).
- Criteria sources (exact refs): Step 2 boundary PLAN `.pdca/issue-104-105/rv1/plan-step2-boundary.md` sha256 3087f845f5f05cb178b69ad0397809b4aa3ca44207b987ca66c95c10844f41a1 (§Результат и приёмка шага 2, 104-HOST-1..3; derived from original 104-ST3/104-ST4/104-E1/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (`.pdca/issue-104-105/rv1/plan-r1.md` ref in status).
- Frozen candidate (Step 2, source-bound; binary is reproducible output of run_host.py and was removed after runs — runner rebuilds and deletes stale binary each run):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step2-run-002.log — build argv exit 0; host argv exit 0; checks 18/18 passed, 0 failed; READ_LEN=20, READ_HEX decodes to fixture bytes sha256 97f0dbc8...; events open_submit_returned=1 < before_uv_run=2 < open_callback=3 < read_submit_returned=4 < read_callback=5 < read_cleanup=6 < close_callback=7; THREAD_MATCH=1 (callback tid == loop-owner tid); READ/OPEN/CLOSE cleanup counts all 1; LOOP_ALIVE_AFTER_RUN=0; LOOP_CLOSE_RC=0. Versions/target in log: g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2.
  - logs/run-step2-run-003.log — independent repetition, same source hash, exit 0, 18/18.
  - logs/run-step2-run-001.log — preserved FAILED first build (exit 1: uv_fs_t has no `status` member; fixed to result<0 checks, runs 002/003 rerun on corrected source). Retained evidence, not hidden.
  - logs/compat-step2.log — backward-compatible comparison vs HEAD f9232616a...: exit 0, touched tracked paths confined to .pdca/status/issue-104-105.md (step2/ is git-ignored evidence; no existing test/src/production file touched). Existing-test baseline unchanged; no existing tests run (none changed; JDK/full gate not claimed).
- DO method notes: Context7 consulted before libuv code (resolve-library-id returned /libuv/libuv; query-docs returned uv_fs_read/uv_fs_open/uv_fs_close/uv_fs_req_cleanup signatures). Host drives uv_run on the main thread; uv_fs work runs on libuv workers, callbacks are delivered on the loop thread (104-HOST-2 wording honoured: no claim worker had/had-not finished physical I/O at submit return). Success path only: error/cancellation/race paths are remainder, not claimed.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (per CAMPAIGN RULES + boundary PLAN).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: success path only; observed lifetime behaviour, not a static ownership guarantee; LLVM-dependent #104 remainder and all #105 remain open; packet pending primary attestation (see header) — do not dispatch as ready until attested.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
