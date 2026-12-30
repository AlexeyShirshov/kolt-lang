#!/usr/bin/env python3
"""Assemble the Step 7 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies the attested freeze pair, frozen PLAN hash and frozen
candidate hashes before writing; on any mismatch it exits 1 and writes
nothing (hold). Candidate and status are read-only inputs; nothing modified.
No evaluation, no attempt, no commit, no publication happens here.

Includes: complete check.md verbatim (Step 7 has no overlay) + frozen-plan/
original refs + source-bound evidence hashes + the literal PRIMARY ATTESTATION
supplied by the driver.
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = os.path.join(ROOT, ".pdca/issue-104-105/rv1")
STEP7 = os.path.join(RV1, "step7")
OUT = os.path.join(STEP7, "check-receipt-step7-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "53f42227efa0675421b1bb9b521c66adf47675cc72a0026b792f9137639cbcbc"
PLAN_SHA256 = "aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352"
EXPECTED = {
    "ir-text-sketch-104.md": "62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3",
    "do-report-step7.md": "0a183eeee07b55239b31204dbd12ec5c8367188830df23ce30f8f5955de7740f",
    "check-packet-step7-pending-attestation.md": "a97ace0a789f9f876fba5c43ff55ff7059a7e0231e64f966a56e67cf2316d646",
    "verify_sketch.py": "60573ae66af648766b0b76a2e3a43236746198e2cc0311f679279579d0486da0",
    "collect_compat.py": "b81c409085d5383a6edb3f4534cddf1be007500c96fa065065eebefe0a41fe5a",
    "copy_checkpoint.py": "632d6f2aa009b648dd98dce514c7c65aab213a39921de077fd9cd27bf5c2bf0a",
    "build_packet.py": "61b53e5d8d6080920c45aa321eb28fe0c8bdbeeedbfc9b0cc95a316d38376881",
    "logs/verify-sketch-step7.log": "262fc96ba955b2c687072170d276e3f5c66966920ed4756e14ccb9b8e5a69e38",
    "logs/compat-step7.log": "3b5daed281c6f6861ff61631e79807c758972a83f0c37015c7f4c50ca0ceb5b7",
    "logs/task-start-compat-step7.log": "7df0edcea5213d64ce3984a8d83faeca6a8db6954608aeb80f80a49239174e75",
}

ATTESTATION = """PRIMARY ATTESTATION — step-7 freeze checkpoint pair (N=7/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 53f42227efa0675421b1bb9b521c66adf47675cc72a0026b792f9137639cbcbc (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step7.log`)
- cmp exit 0; sizes 205240/205240; mtimes 2026-12-27 15:46:43 +0500 / 15:46:46 +0500.
- Git: ahead 1 (step-6 local commit 69e34047f, not pushed); only status file modified-uncommitted; no step-7 commit yet.

Attested: same current record accessible externally, byte-identical. Binds to 53f42227…7639cbcbc, superseding 94730438… pair."""


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    if os.path.exists(OUT):
        print(f"HOLD: ready receipt already exists {OUT} (write-once; refusing overwrite)", file=sys.stderr)
        return 1
    # Hold on any source mismatch: verify attested pair + frozen plan + candidate first.
    if sha(STATUS) != ATTESTED_PAIR_SHA256 or sha(EXTERNAL) != ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested sha256", file=sys.stderr)
        return 1
    if sha(os.path.join(RV1, "plan-step7-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    for rel_name, want in EXPECTED.items():
        got = sha(os.path.join(STEP7, rel_name))
        if got != want:
            print(f"HOLD: frozen candidate hash mismatch {rel_name}: got {got} want {want}", file=sys.stderr)
            return 1
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    rel = [
        "ir-text-sketch-104.md", "verify_sketch.py", "collect_compat.py",
        "copy_checkpoint.py", "build_packet.py", "do-report-step7.md",
        "check-packet-step7-pending-attestation.md",
        "logs/verify-sketch-step7.log", "logs/compat-step7.log",
        "logs/task-start-compat-step7.log",
    ]
    files = {name: sha(os.path.join(STEP7, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 7 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen documentary sketch candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no evaluation runs here, no commit, no publication).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("Step 7 has no overlay; no overlay sections are included.\n")
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 7 candidate freeze READY for CHECK (primary-attested freeze pair); packaging only.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 53f42227efa0675421b1bb9b521c66adf47675cc72a0026b792f9137639cbcbc, attested freeze pair)
- Evidence root (Step 7): .pdca/issue-104-105/rv1/step7/
- Form/scope: pdca-incremental campaign issue-104-105, Step 7 only; no overlay; ONE documentary annotated pre-lowering IR sketch for the minimal suspend-read of #104 bound to the accepted Step 6 ownership model. Sketch only — not a generated/verified LLVM module, not lowering input, not a handwritten coroutine substitute. No runtime/tests/code/build changes, no LLVM installation/provisioning, no claims of verifier/lowering/compiled/run outcomes. #105 not opened.
- Counters (from status; verify against it): Cycle N=7, Plan revision r=1, Attempt n=1/3, contract rv1. Step 6 closed N=6/r=1/n=1/3 (ACT completed, accepted, commit 69e34047f8ea742ac5f383f864d3717742fce75a); Steps 1-5 closed history preserved.
- Defect history: Step 7 — none. Campaign Steps 1-6 history preserved in status.
- Criteria sources (exact refs): Step 7 boundary PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` sha256 aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352 (104-IR-TEXT-1..3; derived from 104-ST1..4, 104-H1, 104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 6 ownership model @69e34047f8ea742ac5f383f864d3717742fce75a (`step6/ownership-model-104.md` sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499); host observations Steps 2-5 cited in the model appendix; Step 2-6 files untouched by Step 7.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 9473043886ede9b11d13ca68559999ec3442d49f745c9b49868cc3b5b3ef4577 (cmp exit 0, 191409/191409; log `../logs/external-checkpoint-copy-boundary-step7.log`).
- LLVM semantics source (documented, with applicability): Context7 library `/websites/llvm` queried before intrinsic claims plus authoritative page https://llvm.org/docs/Coroutines.html checked 2026-12-27 (navigation shows LLVM 24.0.0git release notes; page warns compatibility across LLVM releases is not guaranteed). Target LLVM version is not fixed by Step 7 — applicability and the re-verification duty are stated in the sketch (D-table, Q10).
- Frozen candidate (Step 7; the single deliverable is ir-text-sketch-104.md; scripts are evidence/bookkeeping tools only):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/verify-sketch-step7.log — DO source-bound check: root/HEAD/branch match; 6/6 cited sources (plan-step7, step1 receipt, both scouts, Step 6 model, boundary log) hash-match and are cited in the sketch; all required 104-IR-TEXT/A/D/Q and intrinsic strings present; 7 OWN-* refs resolve in the accepted model; 7 internal .pdca refs exist; substantive in-block ordering (%expected before coro.save/submit/suspend, resume label and validate after suspend, final/cleanup/end last), %seed uses=2 (argument + operand only), validate.success reads copied byte via adapter placeholder without %buf, switch arms present; no forbidden affirmative verifier/lowering/run claims; exit 0. DO evidence only, not an independent verdict, verifier or execution proof. (One pre-freeze run failed only on a fence-count threshold bug in the DO script itself — 4 markers present vs assumed >=6; threshold corrected to >=4 and rerun PASS on the unchanged sketch.)
  - logs/compat-step7.log — backward-compatible comparison vs accepted Step 6 HEAD 69e34047...: exit 0 PASS; tracked touches confined to .pdca/status/issue-104-105.md; git diffs over step2/, step3/, step4/, step5/, step6/ empty; no existing test/product/build file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step7.log — cumulative comparison from task-start a35bd10c25993937e578e981adc92c2c908fc7a4 (in the first packet): exit 0 PASS; 6 cumulative commits (Steps 1-6); 207 committed/worktree tracked paths all confined to .pdca/status + .pdca/issue-104-105/; uncommitted tracked = status only; untracked non-ignored 0; ignored step7 inputs enumerated in log.
  - ir-text-sketch-104.md — sole deliverable: minimal example with %expected computed before suspension and used after resume; annotated pre-lowering blocks (entry/save/submit, submit_rejected inline, await_outcome early check, suspend.read switch, resume/validate success+failure arms, final_suspend, cleanup, suspend.exit); adapter-side obligations outside the IR block (op record creation, yield confirmation + outcome recheck, callback copy/cleanup/publish/claim, coro.resume/coro.destroy call sites, coro.done check, op-record release); intrinsic role table with applicability; late/early/rejected/cancel/abandon orderings bound to the Step 6 model; D documented LLVM properties, A sketch assumptions and Q verification questions kept separate; draft search limit stated (no existing coro sketch found under .pdca/issue-104-105/ or experiments/ at opening).
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge by this packaging; never main. Step-6 commit 69e34047f is local-only ahead 1 and is NOT covered by any earlier push approval (Steps 1-5 at b856e3110 are the pushed set); any push of the Step-6 commit or a future Step-7 commit needs a fresh user show+approve. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48e76e77ffeKCmWgmmHIDys5J, fresh sole writer for Step 7. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: sketch only — no assembled module exists in this candidate; no verifier acceptance, lowering, generated frame layout/spills, direct-or-indirect resume/destroy replacement, allocation elision, buffer-inside-frame alternative, real immediate uv_fs_read rejection, async-error/cancel execution in a generated frame, native handoff in either ordering, measurements or synchronous #62 baseline is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION + "\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
