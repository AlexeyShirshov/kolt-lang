#!/usr/bin/env python3
"""Assemble the Step 7 READY RECHECK (round 2) receipt from exact sources.
Verifies the attested evidence-round2 pair, frozen PLAN, unchanged candidate
and pinned round-1/round-2 originals before writing; on any mismatch it exits
1 and writes nothing (hold). Status/product/counters are read-only inputs;
no evaluation, test, commit or publication happens here.

Includes: complete check.md verbatim (no overlay for Step 7) + Cycle brief +
recheck r2 verbatim + round-2 scout observation verbatim + executor identity
binding round 2 verbatim + retained round-1 scout observation verbatim +
literal PRIMARY ATTESTATION supplied by driver.
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = os.path.join(ROOT, ".pdca/issue-104-105/rv1")
STEP7 = os.path.join(RV1, "step7")
OUT = os.path.join(STEP7, "check-receipt-step7-recheck-r2-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "fef58c5a72d80f1e33acc6263b227dbc80eb91014bb19e8448e258d4b96b1b6f"
PLAN_SHA256 = "aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352"
EXPECTED = {
    "ir-text-sketch-104.md": "62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3",
    "do-report-step7.md": "0a183eeee07b55239b31204dbd12ec5c8367188830df23ce30f8f5955de7740f",
    "check-packet-step7-pending-attestation.md": "a97ace0a789f9f876fba5c43ff55ff7059a7e0231e64f966a56e67cf2316d646",
    "check-receipt-step7-ready.md": "53e49fa635818b1ee578261dd00f8ddbd0309332e6e7abfa270171db6678e97b",
    "check-report-step7-r1.md": "40c8b92b16ce540cefdb878bc78790c710c1065f53bc53f4c944c902beb152a6",
    "step7-ir-sketch-semantic-observation.md": "8b9114f48edf62e005ee24929dd218db8d3dab462be070392c2c4f1dc7a892fe",
    "evidence-round1-step7.md": "9d1b101072752fc9b111923d161ab1bc91650c0bad96441b7ceb8f87f87803ec",
    "check-receipt-step7-recheck-ready.md": "69f697c6ec786c9444e418a93ccee43d7cf3db2204560e65ac48c071101b07e1",
    "check-report-step7-r2.md": "af6d2604d9f4ceaa49b2f75f5536cdc30fec32c2c6c47965e961692311ad8761",
    "step7-ir-sketch-semantic-observation-round2.md": "1bf214d0f933d9a0ea8e097ecdba098fc3f7d229e00b5f546b9dfbe9c875ca94",
    "evidence-round2-step7.md": "cf08e5727966ed4fc80588771a2ad6e3525c9876d8109884adc964ea837e1e77",
    "verify_sketch.py": "60573ae66af648766b0b76a2e3a43236746198e2cc0311f679279579d0486da0",
    "collect_compat.py": "b81c409085d5383a6edb3f4534cddf1be007500c96fa065065eebefe0a41fe5a",
    "copy_checkpoint.py": "632d6f2aa009b648dd98dce514c7c65aab213a39921de077fd9cd27bf5c2bf0a",
    "copy_checkpoint_round1.py": "8dbbdbd830fee764f230d1712fe28eb5989beaea051a4b7e6500ebd4218d6600",
    "copy_checkpoint_round2.py": "10e4239d435daf5e5a915520a8216f3ffe1c75d681590418aa9e7756c15dbfe3",
    "build_packet.py": "61b53e5d8d6080920c45aa321eb28fe0c8bdbeeedbfc9b0cc95a316d38376881",
    "build_ready_receipt.py": "bba4ef42ed892215706ce3b102e5021677cc8816283a69a5cd9d1f29991a04e5",
    "build_recheck_receipt.py": "9a4ec0724cc1af2a8b2b5a4837954243977350733109eb1b54f439707fa9bf83",
    "logs/verify-sketch-step7.log": "262fc96ba955b2c687072170d276e3f5c66966920ed4756e14ccb9b8e5a69e38",
    "logs/compat-step7.log": "3b5daed281c6f6861ff61631e79807c758972a83f0c37015c7f4c50ca0ceb5b7",
    "logs/task-start-compat-step7.log": "7df0edcea5213d64ce3984a8d83faeca6a8db6954608aeb80f80a49239174e75",
}

ATTESTATION = """PRIMARY ATTESTATION — step-7 evidence-round-2 checkpoint pair (N=7/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: fef58c5a72d80f1e33acc6263b227dbc80eb91014bb19e8448e258d4b96b1b6f; cmp exit 0; sizes 221501/221501; mtimes 2026-12-27 15:55:49 +0500 / 15:55:52 +0500. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round2-step7.log`.
- Git: ahead 1 (step-6 local commit, not pushed); only status file modified-uncommitted; no step-7 commit; no new publications.

Attested: same current record accessible externally, byte-identical. Binds to fef58c5a…d4b96b1b6f, superseding 354c3ba7… pair.

Proceed with recheck of step 7 (frame allocation/free evidence bound to unchanged sketch). No commit before acceptance; no push."""


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    if os.path.exists(OUT):
        print(f"HOLD: recheck-r2 receipt already exists {OUT} (write-once; refusing overwrite)", file=sys.stderr)
        return 1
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
    prior_check = open(os.path.join(STEP7, "check-report-step7-r2.md"), encoding="utf-8").read()
    scout_obs2 = open(os.path.join(STEP7, "step7-ir-sketch-semantic-observation-round2.md"), encoding="utf-8").read()
    binding2 = open(os.path.join(STEP7, "evidence-round2-step7.md"), encoding="utf-8").read()
    scout_obs1 = open(os.path.join(STEP7, "step7-ir-sketch-semantic-observation.md"), encoding="utf-8").read()
    rel = list(EXPECTED.keys())
    files = {name: sha(os.path.join(STEP7, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 7 RECHECK R2 READY (evidence-round-2 checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: unchanged frozen documentary sketch candidate; evidence-round-2 checkpoint pair attested by primary (literal attestation below). Ready for driver routing to independent recheck. Candidate, status and counters are preserved unchanged by this packaging (no status/product/counter change, no evaluation runs here, no commit, no publication).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("Step 7 has no overlay; no overlay sections are included.\n")
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate (recheck r2 after evidence-only round 2; round-1 sufficient proof retained for 104-IR-TEXT-1/3)

- Receipt kind: Step 7 RECHECK r2 ready (primary-attested evidence-round-2 pair); packaging only.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 fef58c5a72d80f1e33acc6263b227dbc80eb91014bb19e8448e258d4b96b1b6f, attested evidence-round-2 pair)
- Evidence root (Step 7): .pdca/issue-104-105/rv1/step7/
- Form/scope: pdca-incremental campaign issue-104-105, Step 7 only; no overlay; ONE documentary annotated pre-lowering IR sketch for the minimal suspend-read of #104 bound to the accepted Step 6 ownership model. Sketch only — not a generated/verified LLVM module, not lowering input, not a handwritten coroutine substitute. No runtime/tests/code/build changes, no LLVM installation/provisioning, no claims of verifier/lowering/compiled/run outcomes. #105 not opened.
- Counters (from status; verify against it): Cycle N=7, Plan revision r=1, Attempt n=1/3, contract rv1. Evidence-only rounds 1-2 spent no attempt and changed no counters. Step 6 closed N=6/r=1/n=1/3 (ACT completed, accepted, commit 69e34047f8ea742ac5f383f864d3717742fce75a); Steps 1-5 closed history preserved.
- Defect history: Step 7 — none (CHECK r1/r2 found no confirmed candidate defects; evidence gaps only, TEXT-1/3 closed in round 1, TEXT-2 frame-allocation point gathered in round 2). Campaign Steps 1-6 history preserved in status.
- Criteria sources (exact refs): Step 7 boundary PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` (parent directory `rv1/`, not `step7/`) sha256 aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352 (104-IR-TEXT-1..3 at lines 9-17; derived from 104-ST1..4, 104-H1, 104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status). Note: the scout confirmed no hashes and no PLAN in either round (preserved §Unconfirmed / closing lines); the executor confirmed all identities and binds them — do not attribute hash/PLAN confirmation to the scout.
- Accepted basis: Step 6 ownership model @69e34047f8ea742ac5f383f864d3717742fce75a (`step6/ownership-model-104.md` sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499); host observations Steps 2-5 cited in the model appendix; Step 2-6 files untouched by Step 7.
- Prior checkpoints (superseded for recheck reliance by the attestation below): freeze pair 53f42227... (205240/205240; ready receipt sha256 53e49fa6...e97b); evidence-round-1 pair 354c3ba7... (213563/213563; recheck receipt sha256 69f697c6...07e1).
- Retained prior sufficient proof: CHECK r2 already judged 104-IR-TEXT-1 met and 104-IR-TEXT-3 met on the round-1 scout observation bound in `evidence-round1-step7.md`; that proof is reused unchanged (no reruns) and the round-1 observation is reproduced verbatim below for completeness. Round 2 gathers only the TEXT-2 frame-allocation/free point.
- Frozen candidate (Step 7, unchanged since freeze; the single deliverable is ir-text-sketch-104.md; scripts are evidence/bookkeeping tools only):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs/originals, not summaries):
  - logs/verify-sketch-step7.log — DO source-bound check (freeze evidence, reused unchanged): exit 0, 6/6 cited sources, ordering/spill-shape checks.
  - logs/compat-step7.log / logs/task-start-compat-step7.log — compat PASS exit 0 (freeze evidence, reused unchanged): 207 tracked paths confined to .pdca/; existing tests not run (none changed; JDK/full gate not claimed).
  - check-report-step7-r2.md — latest prior CHECK verbatim, reproduced in full below (TEXT-1/3 met, TEXT-2 unverified on the frame-memory point).
  - step7-ir-sketch-semantic-observation-round2.md — round-2 scout observation verbatim, reproduced in full below (generator @malloc -> %mem -> coro.begin; coro.free + conditional @free; lowering return of original block / elision absence explicitly unconfirmed; scout verified no SHA).
  - evidence-round2-step7.md — executor identity binding round 2 verbatim, reproduced in full below (executor independently computed sketch sha256 62f3a71c...7cd3; PLAN/model reused unchanged from round-1 binding).
  - step7-ir-sketch-semantic-observation.md + evidence-round1-step7.md — retained sufficient round-1 proof for TEXT-1/3 (hashes in list above; round-1 observation reproduced verbatim below).
- Git policy (frozen): NO commit before independent CHECK acceptance; NO new push/PR/issue-write/merge by this packaging; never main. Step-6 commit 69e34047f is local-only ahead 1 and is NOT covered by any earlier push approval (Steps 1-5 at b856e3110 are the pushed set); any push of the Step-6 commit or a Step-7 commit needs a fresh user show+approve. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48e76e77ffeKCmWgmmHIDys5J, fresh sole writer for Step 7. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: sketch only — no assembled module exists in this candidate; no verifier acceptance, lowering, generated frame layout/spills, direct-or-indirect resume/destroy replacement, allocation elision (explicitly unconfirmed in round 2), buffer-inside-frame alternative, real immediate uv_fs_read rejection, async-error/cancel execution in a generated frame, native handoff in either ordering, measurements or synchronous #62 baseline is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open.

## Prior CHECK r2 (verbatim: check-report-step7-r2.md)

""")
    parts.append(prior_check.rstrip() + "\n\n")
    parts.append("## Round 2 scout observation (verbatim: step7-ir-sketch-semantic-observation-round2.md)\n\n")
    parts.append(scout_obs2.rstrip() + "\n\n")
    parts.append("## Executor identity binding round 2 (verbatim: evidence-round2-step7.md)\n\n")
    parts.append(binding2.rstrip() + "\n\n")
    parts.append("## Retained prior proof — round 1 scout observation (verbatim: step7-ir-sketch-semantic-observation.md)\n\n")
    parts.append(scout_obs1.rstrip() + "\n\n")
    parts.append("## PRIMARY ATTESTATION (literal, supplied by the driver)\n\n")
    parts.append(ATTESTATION + "\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
