#!/usr/bin/env python3
"""Assemble the Step 7 CHECK packet from exact sources (no transcription).

Includes: complete pdca/references/check.md verbatim (no overlay for Step 7)
+ Cycle brief. Output is PENDING primary attestation of the freeze checkpoint
pair (not a ready receipt).
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
STEP7 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step7"
OUT = os.path.join(STEP7, "check-packet-step7-pending-attestation.md")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    rel = [
        "ir-text-sketch-104.md", "verify_sketch.py", "collect_compat.py",
        "copy_checkpoint.py", "build_packet.py", "do-report-step7.md",
        "logs/verify-sketch-step7.log", "logs/compat-step7.log",
        "logs/task-start-compat-step7.log",
    ]
    files = {name: sha(os.path.join(STEP7, name)) for name in rel}
    parts = []
    parts.append("# CHECK packet — Step 7 (PENDING primary attestation of freeze checkpoint pair; NOT a ready receipt)\n")
    parts.append("Status of this packet: candidate frozen by DO; dispatch to CHECK only after fresh primary attestation of the freeze checkpoint pair (source status sha256 == external copy sha256, cmp exit 0). Until then it is a candidate-bound packet, not a ready-for-CHECK receipt. Step 7 has no overlay; sketch-only candidate: no product code, no generated/verified LLVM module, no lowering input, no tests, no build changes, no LLVM provisioning, no verifier/lowering/compiled/run claims.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 7 candidate freeze (pending attestation; not ready).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`, `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 7): .pdca/issue-104-105/rv1/step7/
- Form/scope: pdca-incremental campaign issue-104-105, Step 7 only; no overlay; ONE documentary annotated pre-lowering IR sketch for the minimal suspend-read of #104 bound to the accepted Step 6 ownership model. Sketch only — not a generated/verified LLVM module, not lowering input, not a handwritten coroutine substitute. No runtime/tests/code/build changes, no LLVM installation/provisioning, no claims of verifier/lowering/compiled/run outcomes. #105 not opened.
- Counters (from status; verify against it): Cycle N=7, Plan revision r=1, Attempt n=1/3, contract rv1. Step 6 closed N=6/r=1/n=1/3 (ACT completed, accepted, commit 69e34047f8ea742ac5f383f864d3717742fce75a); Steps 1-5 closed history preserved.
- Defect history: Step 7 — none. Campaign Steps 1-6 history preserved in status.
- Criteria sources (exact refs): Step 7 boundary PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` sha256 aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352 (104-IR-TEXT-1..3; derived from 104-ST1..4, 104-H1, 104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 6 ownership model @69e34047f8ea742ac5f383f864d3717742fce75a (`step6/ownership-model-104.md` sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499); host observations Steps 2-5 cited in the model appendix; Step 2-6 files untouched by Step 7.
- Boundary checkpoint attested by primary: pair sha256 9473043886ede9b11d13ca68559999ec3442d49f745c9b49868cc3b5b3ef4577 (cmp exit 0, 191409/191409; log `../logs/external-checkpoint-copy-boundary-step7.log`); supersedes e4cca0c0... pair. Literal primary attestation for this boundary is in the opening dispatch.
- LLVM semantics source (documented, with applicability): Context7 library `/websites/llvm` queried before intrinsic claims (coro.begin/suspend/resume/destroy; coro.save/spill; ramp/final/done) plus authoritative page https://llvm.org/docs/Coroutines.html checked 2026-12-27 (navigation shows LLVM 24.0.0git release notes; page warns compatibility across LLVM releases is not guaranteed). Target LLVM version is not fixed by Step 7 — applicability and the re-verification duty are stated in the sketch (D-table, Q10).
- Technical-documentation skill applied by DO (audience/scope/non-scope, key answer first, sentence-case headings, verified facts only, code sample introduced and placeholders explained); style is DO method, not a criterion.
- Frozen candidate (Step 7; the single deliverable is ir-text-sketch-104.md; scripts below are evidence/bookkeeping tools only):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/verify-sketch-step7.log — DO source-bound check: root/HEAD/branch match; 6/6 cited sources (plan-step7, step1 receipt, both scouts, Step 6 model, boundary log) hash-match and are cited in the sketch; all required 104-IR-TEXT/A/D/Q and intrinsic strings present; 7 OWN-* refs resolve in the accepted model; 7 internal .pdca refs exist; substantive in-block ordering (%expected before coro.save/submit/suspend, resume label and validate after suspend, final/cleanup/end last), %seed uses=2 (argument + operand only), validate.success reads copied byte via adapter placeholder without %buf, switch arms present; no forbidden affirmative verifier/lowering/run claims; exit 0. DO evidence only, not an independent verdict, verifier or execution proof. (One pre-freeze run failed only on a fence-count threshold bug in the DO script itself — 4 markers present vs assumed >=6; threshold corrected to >=4 and rerun PASS on the unchanged sketch.)
  - logs/compat-step7.log — backward-compatible comparison vs accepted Step 6 HEAD 69e34047...: exit 0 PASS; tracked touches confined to .pdca/status/issue-104-105.md; git diffs over step2/, step3/, step4/, step5/, step6/ empty; no existing test/product/build file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step7.log — cumulative comparison from task-start a35bd10c25993937e578e981adc92c2c908fc7a4 in the first packet: exit 0 PASS; 6 cumulative commits (Steps 1-6); 207 committed/worktree tracked paths all confined to .pdca/status + .pdca/issue-104-105/; uncommitted tracked = status only; untracked non-ignored 0; ignored step7 inputs enumerated in log.
  - ir-text-sketch-104.md — the sole deliverable: minimal example with %expected computed before suspension and used after resume; annotated pre-lowering blocks (entry/save/submit, submit_rejected inline, await_outcome early check, suspend.read switch, resume/validate success+failure arms, final_suspend, cleanup, suspend.exit); adapter-side obligations outside the IR block (op record creation, yield confirmation + outcome recheck, callback copy/cleanup/publish/claim, coro.resume/coro.destroy call sites, coro.done check, op-record release); intrinsic role table with applicability; late/early/rejected/cancel/abandon orderings bound to the Step 6 model; D documented LLVM properties, A sketch assumptions and Q verification questions kept separate; draft search limit stated (no existing coro sketch found under .pdca/issue-104-105/ or experiments/ at opening).
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Step-6 commit is local-only ahead 1 and is NOT covered by any earlier push approval; any push of Step 6 or Step 7 commits needs a fresh user show+approve. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48e76e77ffeKCmWgmmHIDys5J, fresh sole writer for Step 7; outgoing Step 6 writer ses_d48f82518ffem8jgvzxOTiEjit idle/manual with no live jobs per opening dispatch. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: sketch only — no assembled module exists in this candidate; no verifier acceptance, lowering, generated frame layout/spills, direct-or-indirect resume/destroy replacement, allocation elision, buffer-inside-frame alternative, real immediate uv_fs_read rejection, async-error/cancel execution in a generated frame, native handoff in either ordering, measurements or synchronous #62 baseline is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open; packet pending primary attestation (see header) — do not dispatch as ready until attested.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
