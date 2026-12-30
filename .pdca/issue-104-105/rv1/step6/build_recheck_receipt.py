#!/usr/bin/env python3
"""Assemble the Step 6 READY RECHECK receipt from exact sources (no transcription
of contracts or pinned originals). Verifies the attested evidence pair, frozen
PLAN, unchanged candidate and pinned round-1 originals before writing; on any
mismatch it exits 1 and writes nothing (hold). Status/product/counters are
read-only inputs; no evaluation, test, commit or publication happens here.

Includes: complete check.md verbatim (no overlay for Step 6) + Cycle brief +
prior CHECK r1 verbatim + round-1 scout observation verbatim + executor
identity binding verbatim + literal PRIMARY ATTESTATION supplied by driver.
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = os.path.join(ROOT, ".pdca/issue-104-105/rv1")
STEP6 = os.path.join(RV1, "step6")
OUT = os.path.join(STEP6, "check-receipt-step6-recheck-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "e4cca0c0bba51952079259e30d83b1f7403eb836649301004a56b2a2751874db"
PLAN_SHA256 = "389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a"
EXPECTED = {
    "ownership-model-104.md": "404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499",
    "do-report-step6.md": "29bf555a916593aeac673f5679d2fa39e827916c4f8ff11b250297283f11f550",
    "check-packet-step6-pending-attestation.md": "1c48da2499e15a9e2badf9b623ac676cc66f3d7d06670f9e29d1b75c8c37e742",
    "check-receipt-step6-ready.md": "0b8e1a2a7c070ecc79f98184b02780e8286a2faf1fae4cfaa944a858983ad413",
    "check-report-step6-r1.md": "87089ad624ae91cacf0b6e2d2bcbc6d4fb953a84027a5b69b656ba97e77a7d24",
    "step6-ownership-model-semantic-observation.md": "c3fc36f9250590decdbaaffeb723f72ec401a779e3bd29409d9b96d01a29748b",
    "evidence-round1-step6.md": "dac6b7a83224d4fddea2f5def27a6d721f851bf98bebe1ce8822bb63e91f48f6",
    "verify_model.py": "de9b878788344acd887a04431f6d9c4759df4dbe1d075ac59cab664dfa855bba",
    "collect_compat.py": "8bf20fbd02ac1f97b4baf023dbbc261673b7c3265e91feb506fdd065810b270f",
    "copy_checkpoint.py": "c83eb080e907c75cc9fb19733690115aa91a6b62a7fe824cf44d4ee755a4d465",
    "build_packet.py": "974181e440e7d41c8672370debad19d95c535c74b5b7cf108185328078d906c0",
    "build_ready_receipt.py": None,  # filled below from disk before verification of others
    "logs/verify-model-step6.log": "b313676e585f045214d56d7fad2253749f65524e2d2c6e6a789492f706bfa0f9",
    "logs/compat-step6.log": "3968957bb3e48576921eb347d1f07f2c15a9e665df84f8728462038f7c59aacd",
    "logs/task-start-compat-step6.log": "8f1296f9c263a456c210514c71fa419e025fae289a11cb51cbb3dceb29368214",
}

ATTESTATION = """PRIMARY ATTESTATION — step-6 evidence-round-1 checkpoint pair (N=6/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e4cca0c0bba51952079259e30d83b1f7403eb836649301004a56b2a2751874db; cmp exit 0; sizes 171106/171106; mtimes 2026-12-27 15:32:55 +0500 / 15:32:57 +0500. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round1-step6.log`.
- Git: tracking origin/experiment/104-105-native-async (upstream corrected by primary after the approved push of steps 1–5; no longer shows stale ahead-vs-release); only status file modified-uncommitted; no step-6 commit yet; no new publications.

Attested: same current record accessible externally, byte-identical. Binds to e4cca0c0…1874db, superseding c18644d6… pair.

Proceed with recheck of step 6 (semantic ownership observations bound to unchanged document/plan). No commit before acceptance; no publication."""


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    if sha(STATUS) != ATTESTED_PAIR_SHA256 or sha(EXTERNAL) != ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested sha256", file=sys.stderr)
        return 1
    if sha(os.path.join(RV1, "plan-step6-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    EXPECTED["build_ready_receipt.py"] = sha(os.path.join(STEP6, "build_ready_receipt.py"))
    for rel_name, want in EXPECTED.items():
        got = sha(os.path.join(STEP6, rel_name))
        if got != want:
            print(f"HOLD: frozen candidate hash mismatch {rel_name}: got {got} want {want}", file=sys.stderr)
            return 1
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    prior_check = open(os.path.join(STEP6, "check-report-step6-r1.md"), encoding="utf-8").read()
    scout_obs = open(os.path.join(STEP6, "step6-ownership-model-semantic-observation.md"), encoding="utf-8").read()
    binding = open(os.path.join(STEP6, "evidence-round1-step6.md"), encoding="utf-8").read()
    rel = list(EXPECTED.keys())
    files = {name: sha(os.path.join(STEP6, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 6 RECHECK READY (evidence-round-1 checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: unchanged frozen documentary candidate; evidence-round-1 checkpoint pair attested by primary (literal attestation below). Ready for driver routing to independent recheck. Candidate, status and counters are preserved unchanged by this packaging (no status/product/counter change, no evaluation runs here, no commit, no publication).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("Step 6 has no overlay; no overlay sections are included.\n")
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate (recheck after evidence-only round 1)

- Receipt kind: Step 6 RECHECK ready (primary-attested evidence-round-1 pair); packaging only.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 e4cca0c0bba51952079259e30d83b1f7403eb836649301004a56b2a2751874db, attested evidence-round-1 pair)
- Evidence root (Step 6): .pdca/issue-104-105/rv1/step6/
- Form/scope: pdca-incremental campaign issue-104-105, Step 6 only; no overlay; ONE documentary ownership model for frame/request/buffer of the future generated #104 coroutine (yield boundary, resume/destroy rights, safe buffer reuse in both completion orderings — model, not execution proof). No product code, no IR deliverable, no tests, no build changes, no claims on executable lowering or races, no provisioning/publication. #105 not opened.
- Counters (from status; verify against it): Cycle N=6, Plan revision r=1, Attempt n=1/3, contract rv1. Evidence-only round 1 spent no attempt and changed no counters. Step 5 closed N=5/r=1/n=1/3 (ACT completed, accepted, commit b856e31105eb7d0534d9c5784fbd6e87968d1a75); Steps 1-4 closed history preserved.
- Defect history: Step 6 — none (CHECK r1 found no confirmed candidate defects; evidence gap only). Campaign Steps 1-5 history preserved in status.
- Criteria sources (exact refs): Step 6 boundary PLAN `.pdca/issue-104-105/rv1/plan-step6-boundary.md` (parent directory `rv1/`, not `step6/`) sha256 389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a (104-OWN-1..3 at lines 11-17; derived from 104-ST4, 104-E2, 104-H1..2, 104-E5 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status). Note: the scout did not independently confirm this PLAN (its preserved §Unconfirmed says so); the executor confirmed it and binds it in the executor binding below — do not attribute PLAN confirmation to the scout.
- Accepted basis: Step 5 host @b856e31105eb7d0534d9c5784fbd6e87968d1a75 (`step5/src/host.cpp` sha256 d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169; `step5/check-report-step5-accepted.md`); Steps 2-4 accepted hosts/checks cited in the model appendix; Step 2-5 files untouched by Step 6.
- Freeze checkpoint attested by primary (superseded for recheck reliance by the evidence attestation below): pair sha256 c18644d652aa8bb097df4341f6a402f789165ccdcea6b908b03a1b631bbd439a (cmp exit 0, 161793/161793; log `../logs/external-checkpoint-copy-freeze-step6.log`); ready receipt `check-receipt-step6-ready.md` sha256 0b8e1a2a7c070ecc79f98184b02780e8286a2faf1fae4cfaa944a858983ad413.
- Frozen candidate (Step 6, unchanged since freeze; the single deliverable is ownership-model-104.md; scripts are evidence/bookkeeping tools only):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs/originals, not summaries):
  - logs/verify-model-step6.log — DO structural/citation check (freeze evidence, reused unchanged): exit 0, 12/12 cited sources.
  - logs/compat-step6.log / logs/task-start-compat-step6.log — compat PASS exit 0 (freeze evidence, reused unchanged): 180 tracked paths confined to .pdca/; existing tests not run (none changed; JDK/full gate not claimed).
  - check-report-step6-r1.md — prior CHECK verbatim, reproduced in full below.
  - step6-ownership-model-semantic-observation.md — round-1 scout observation verbatim, reproduced in full below (including its §Unconfirmed limits: scout did not compute the model hash, did not read Steps 3-5 host sources/traces directly, and did not confirm the PLAN).
  - evidence-round1-step6.md — executor identity binding verbatim, reproduced in full below (executor independently computed model sha256 404a55ca...a2499 and confirmed the exact frozen PLAN in the parent `rv1/` directory; candidate/counters unchanged).
- Git policy (frozen): NO commit before independent CHECK acceptance; NO new push/PR/issue-write/merge by this packaging; never main. A previously completed, separately user-approved push of b856e311... by primary is recorded as provenance in the first ready receipt only and is not authority to publish more. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48f82518ffem8jgvzxOTiEjit, fresh sole writer for Step 6. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: model only — no generated frame exists in this candidate; no executable lowering, native handoff, race, already-executing/refused cancel, real immediate uv_fs_read rejection, multi-operation or cross-thread behaviour is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open.

## Prior CHECK r1 (verbatim: check-report-step6-r1.md)

""")
    parts.append(prior_check.rstrip() + "\n\n")
    parts.append("## Round 1 scout observation (verbatim: step6-ownership-model-semantic-observation.md)\n\n")
    parts.append(scout_obs.rstrip() + "\n\n")
    parts.append("## Executor identity binding (verbatim: evidence-round1-step6.md)\n\n")
    parts.append(binding.rstrip() + "\n\n")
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
