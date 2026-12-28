#!/usr/bin/env python3
"""Assemble the Step 6 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies the attested freeze pair, frozen PLAN hash and frozen
candidate hashes before writing; on any mismatch it exits 1 and writes
nothing (hold). Candidate and status are read-only inputs; nothing modified.
No evaluation, no attempt, no commit, no publication happens here.

Includes: complete check.md verbatim (Step 6 has no overlay) + frozen-plan/
original refs + source-bound evidence hashes + the literal PRIMARY ATTESTATION
and PUSH FACT supplied by the driver (push is provenance only, not authority).
"""
import hashlib
import os
import sys

BASE = "/home/alex/.agents/skills/pdca"
ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = os.path.join(ROOT, ".pdca/issue-104-105/rv1")
STEP6 = os.path.join(RV1, "step6")
OUT = os.path.join(STEP6, "check-receipt-step6-ready.md")
STATUS = os.path.join(ROOT, ".pdca/status/issue-104-105.md")
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

ATTESTED_PAIR_SHA256 = "c18644d652aa8bb097df4341f6a402f789165ccdcea6b908b03a1b631bbd439a"
PLAN_SHA256 = "389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a"
EXPECTED = {
    "ownership-model-104.md": "404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499",
    "do-report-step6.md": "29bf555a916593aeac673f5679d2fa39e827916c4f8ff11b250297283f11f550",
    "check-packet-step6-pending-attestation.md": "1c48da2499e15a9e2badf9b623ac676cc66f3d7d06670f9e29d1b75c8c37e742",
    "verify_model.py": "de9b878788344acd887a04431f6d9c4759df4dbe1d075ac59cab664dfa855bba",
    "collect_compat.py": "8bf20fbd02ac1f97b4baf023dbbc261673b7c3265e91feb506fdd065810b270f",
    "copy_checkpoint.py": "c83eb080e907c75cc9fb19733690115aa91a6b62a7fe824cf44d4ee755a4d465",
    "build_packet.py": "974181e440e7d41c8672370debad19d95c535c74b5b7cf108185328078d906c0",
    "logs/verify-model-step6.log": "b313676e585f045214d56d7fad2253749f65524e2d2c6e6a789492f706bfa0f9",
    "logs/compat-step6.log": "3968957bb3e48576921eb347d1f07f2c15a9e665df84f8728462038f7c59aacd",
    "logs/task-start-compat-step6.log": "8f1296f9c263a456c210514c71fa419e025fae289a11cb51cbb3dceb29368214",
}

ATTESTATION = """PRIMARY ATTESTATION — step-6 freeze checkpoint pair (N=6/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c18644d652aa8bb097df4341f6a402f789165ccdcea6b908b03a1b631bbd439a; cmp exit 0; sizes 161793/161793; mtimes 2026-12-27 15:27:21 +0500 / 15:27:26 +0500. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step6.log`.
- Git: HEAD b856e3110; only status file modified-uncommitted; no step-6 commit yet.

Attested: same current record accessible externally, byte-identical. Binds to c18644d6…bbd439a, superseding b599e293… pair."""

PUSH_FACT = """PUSH FACT (user-approved, for your records): at user's explicit instruction «пуш комиты» + approval of the exact shown list (5 commits, 180 files, +24733, all under .pdca/), primary pushed exactly b856e31105eb7d0534d9c5784fbd6e87968d1a75 to origin/experiment/104-105-native-async (new remote branch, ls-remote confirmed). No PR created, no merge, step-6 uncommitted work NOT included. Campaign continues locally; later step commits are NOT pre-approved for push — each future push needs fresh show+approve."""


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    # Hold on any source mismatch: verify attested pair + frozen plan + candidate first.
    if sha(STATUS) != ATTESTED_PAIR_SHA256 or sha(EXTERNAL) != ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested sha256", file=sys.stderr)
        return 1
    if sha(os.path.join(RV1, "plan-step6-boundary.md")) != PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch", file=sys.stderr)
        return 1
    for rel_name, want in EXPECTED.items():
        got = sha(os.path.join(STEP6, rel_name))
        if got != want:
            print(f"HOLD: frozen candidate hash mismatch {rel_name}: got {got} want {want}", file=sys.stderr)
            return 1
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    rel = [
        "ownership-model-104.md", "verify_model.py", "collect_compat.py",
        "copy_checkpoint.py", "build_packet.py", "do-report-step6.md",
        "check-packet-step6-pending-attestation.md",
        "logs/verify-model-step6.log", "logs/compat-step6.log",
        "logs/task-start-compat-step6.log",
    ]
    files = {name: sha(os.path.join(STEP6, name)) for name in rel}
    parts = []
    parts.append("# CHECK receipt — Step 6 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen documentary candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no evaluation runs here, no commit, no publication).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip() + "\n")
    parts.append("Step 6 has no overlay; no overlay sections are included.\n")
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 6 candidate freeze READY for CHECK (primary-attested freeze pair); packaging only.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 c18644d652aa8bb097df4341f6a402f789165ccdcea6b908b03a1b631bbd439a, attested freeze pair)
- Evidence root (Step 6): .pdca/issue-104-105/rv1/step6/
- Form/scope: pdca-incremental campaign issue-104-105, Step 6 only; no overlay; ONE documentary ownership model for frame/request/buffer of the future generated #104 coroutine (yield boundary, resume/destroy rights, safe buffer reuse in both completion orderings — model, not execution proof). No product code, no IR deliverable, no tests, no build changes, no claims on executable lowering or races, no provisioning/publication. #105 not opened.
- Counters (from status; verify against it): Cycle N=6, Plan revision r=1, Attempt n=1/3, contract rv1. Step 5 closed N=5/r=1/n=1/3 (ACT completed, accepted, commit b856e31105eb7d0534d9c5784fbd6e87968d1a75); Steps 1-4 closed history preserved.
- Defect history: Step 6 — none. Campaign Steps 1-5 history preserved in status.
- Criteria sources (exact refs): Step 6 boundary PLAN `.pdca/issue-104-105/rv1/plan-step6-boundary.md` sha256 389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a (104-OWN-1..3; derived from 104-ST4, 104-E2, 104-H1..2, 104-E5 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 5 host @b856e31105eb7d0534d9c5784fbd6e87968d1a75 (`step5/src/host.cpp` sha256 d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169; `step5/check-report-step5-accepted.md`); Steps 2-4 accepted hosts/checks cited in the model appendix; Step 2-5 files untouched by Step 6.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 b599e293895b498bb1cc1b0a617ae51934b883bb212af7dbf28c02f0ec7d0b4b (cmp exit 0, 146973/146973; log `../logs/external-checkpoint-copy-boundary-step6.log`).
- Frozen candidate (Step 6; the single deliverable is ownership-model-104.md; scripts are evidence/bookkeeping tools only):
""")
    for name, digest in files.items():
        parts.append(f"  - {name} sha256={digest}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/verify-model-step6.log — DO structural/citation check: root/HEAD/branch match, 12/12 cited accepted sources hash-match and are cited in the model appendix, all required 104-OWN/OWN-R/OWN-I/OWN-U strings present; exit 0. DO evidence only, not an independent verdict, checker, or execution proof.
  - logs/compat-step6.log — backward-compatible comparison vs accepted Step 5 HEAD b856e311...: exit 0 PASS; tracked touches confined to .pdca/status/issue-104-105.md; git diffs over step2/, step3/, step4/, step5/ empty; no existing test/product/build file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step6.log — cumulative comparison from task-start a35bd10c25993937e578e981adc92c2c908fc7a4 (in the first packet): exit 0 PASS; 5 cumulative commits (Steps 1-5); 180 committed/worktree tracked paths all confined to .pdca/status + .pdca/issue-104-105/; uncommitted tracked = status only; untracked non-ignored 0; ignored step6 inputs enumerated in log.
  - ownership-model-104.md — sole deliverable: phase ownership table for frame/request/buffer; immediate rejection vs accepted operation; cancel requested/accepted/finished distinguished; confirmed-yield boundary; both outcome orderings with outcome custodian and single-transition claimant; loop-affine operations for #104; formal buffer-reuse point; host observations bound to accepted Steps 2-5 with limits; OWN-R runtime obligations, OWN-I future checker invariants, OWN-U untested execution claims kept separate.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO new push/PR/issue-write/merge by this packaging; never main. The PUSH FACT below is provenance only (a previously completed, separately user-approved push of b856e311... by primary) and is not authority to publish more; later step commits are NOT pre-approved for push. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48f82518ffem8jgvzxOTiEjit, fresh sole writer for Step 6. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: model only — no generated frame exists in this candidate; no executable lowering, native handoff, race, already-executing/refused cancel, real immediate uv_fs_read rejection, multi-operation or cross-thread behaviour is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION + "\n\n")
    parts.append("## PUSH FACT (literal, supplied by the driver; provenance only)\n\n")
    parts.append(PUSH_FACT + "\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text = "".join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
