#!/usr/bin/env python3
"""Assemble the Step 6 CHECK packet from exact sources (no transcription).

Includes: complete pdca/references/check.md verbatim (no overlay for Step 6)
+ Cycle brief. Output is PENDING primary attestation of the freeze checkpoint
pair (not a ready receipt).
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
STEP6 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step6"
OUT = os.path.join(STEP6, "check-packet-step6-pending-attestation.md")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    rel = [
        "ownership-model-104.md", "verify_model.py", "collect_compat.py",
        "copy_checkpoint.py", "build_packet.py", "do-report-step6.md",
        "logs/verify-model-step6.log", "logs/compat-step6.log",
        "logs/task-start-compat-step6.log",
    ]
    files = {name: sha(os.path.join(STEP6, name)) for name in rel}
    parts = []
    parts.append("# CHECK packet — Step 6 (PENDING primary attestation of freeze checkpoint pair; NOT a ready receipt)\n")
    parts.append("Status of this packet: candidate frozen by DO; dispatch to CHECK only after fresh primary attestation of the freeze checkpoint pair (source status sha256 == external copy sha256, cmp exit 0). Until then it is a candidate-bound packet, not a ready-for-CHECK receipt. Step 6 has no overlay; no product code, IR, tests or build changes are part of the candidate.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 6 candidate freeze (pending attestation; not ready).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`, `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 6): .pdca/issue-104-105/rv1/step6/
- Form/scope: pdca-incremental campaign issue-104-105, Step 6 only; no overlay; ONE documentary ownership model for frame/request/buffer of the future generated #104 coroutine (yield boundary, resume/destroy rights, safe buffer reuse in both completion orderings). No product code, no IR deliverable, no tests, no build changes, no claims on executable lowering or races, no provisioning/publication. #105 not opened.
- Counters (from status; verify against it): Cycle N=6, Plan revision r=1, Attempt n=1/3, contract rv1. Step 5 closed N=5/r=1/n=1/3 (ACT completed, accepted, commit b856e31105eb7d0534d9c5784fbd6e87968d1a75); Steps 1-4 closed history preserved.
- Defect history: Step 6 — none. Campaign Steps 1-5 history preserved in status.
- Criteria sources (exact refs): Step 6 boundary PLAN `.pdca/issue-104-105/rv1/plan-step6-boundary.md` sha256 389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a (104-OWN-1..3; derived from 104-ST4, 104-E2, 104-H1..2, 104-E5 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 5 host @b856e31105eb7d0534d9c5784fbd6e87968d1a75 (`step5/src/host.cpp` sha256 d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169; `step5/check-report-step5-accepted.md`); Steps 2-4 accepted hosts/checks cited in the model appendix; Step 2-5 files untouched by Step 6.
- Boundary checkpoint attested by primary: pair sha256 b599e293895b498bb1cc1b0a617ae51934b883bb212af7dbf28c02f0ec7d0b4b (cmp exit 0, 146973/146973; log `../logs/external-checkpoint-copy-boundary-step6.log`); supersedes c4d21ca9... freeze pair of Step 5.
- Technical-documentation skill applied by DO (audience/scope/non-scope, key answer first, sentence-case concept headings, verified facts only); style is DO method, not a criterion.
- Frozen candidate (Step 6; the single deliverable is ownership-model-104.md; scripts below are evidence/bookkeeping tools only):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/verify-model-step6.log — DO structural/citation check: root/HEAD/branch match, 12/12 cited accepted sources hash-match and are cited in the model appendix, all required 104-OWN/OWN-R/OWN-I/OWN-U strings present; exit 0. This is DO evidence only, not an independent verdict, checker, or execution proof.
  - logs/compat-step6.log — backward-compatible comparison vs accepted Step 5 HEAD b856e311...: exit 0 PASS; tracked touches confined to .pdca/status/issue-104-105.md; git diffs over step2/, step3/, step4/, step5/ empty; no existing test/product/build file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step6.log — cumulative comparison from task-start a35bd10c25993937e578e981adc92c2c908fc7a4 in the first packet: exit 0 PASS; 5 cumulative commits (Steps 1-5); 180 committed/worktree tracked paths all confined to .pdca/status + .pdca/issue-104-105/; uncommitted tracked = status only; untracked non-ignored 0; ignored step6 inputs enumerated in log.
  - ownership-model-104.md — the sole deliverable: phase ownership table for frame/request/buffer; immediate rejection vs accepted operation; cancel requested/accepted/finished distinguished; confirmed-yield boundary; both outcome orderings with outcome custodian and single-transition claimant; loop-affine operations for #104; formal buffer-reuse point; host observations bound to accepted Steps 2-5 with limits; OWN-R runtime obligations, OWN-I future checker invariants, OWN-U untested execution claims kept separate.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48f82518ffem8jgvzxOTiEjit, fresh sole writer for Step 6; outgoing Step 5 writer ses_d49081426ffeOluOIJOJEYE5sc idle/manual with no live jobs per opening dispatch. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: model only — no generated frame exists in this candidate; no executable lowering, native handoff, race, already-executing/refused cancel, real immediate uv_fs_read rejection, multi-operation or cross-thread behaviour is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open; packet pending primary attestation (see header) — do not dispatch as ready until attested.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
