#!/usr/bin/env python3
"""Assemble Step 25 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step25-ready.md")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(text):
    lines=text.splitlines(keepends=True)
    start=next(i for i,l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end=len(lines)
    for j in range(start+1,len(lines)):
        if lines[j].startswith("## "): end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    if os.path.exists(OUT):
        print(f"HOLD: {OUT} already exists",file=sys.stderr); return 1
    section=extract(open(ACT_MD,encoding="utf-8").read())
    R=lambda *a: sha(os.path.join(*a))
    refs={
      "plan":R(ROOT,"plan-step25-boundary.md"),
      "obs":R(STEP,"observation-step25.md"),
      "do":R(STEP,"do-report-step25.md"),
      "verdict_r1":R(STEP,"check-report-step25-r1.md"),
      "verdict":R(STEP,"check-report-step25-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step25.md"),
      "ready":R(STEP,"check-receipt-step25-ready.md"),
      "recheck_ready":R(STEP,"check-receipt-step25-recheck-ready.md"),
      "packet":R(STEP,"check-packet-step25-pending-attestation.md"),
      "evidence_r1":R(STEP,"step25-body-only-same-path-round1.md"),
      "verify":R(STEP,"logs/verify-step25.log"),
      "compat":R(STEP,"logs/compat-step25.log"),
      "taskstart":R(STEP,"logs/task-start-compat-step25.log"),
      "native_summary":R(STEP,"logs/native-summary.log"),
      "unsupported":R(STEP,"logs/unsupported-summary.log"),
      "manifest_r1":R(STEP,"logs/round1-artifact-manifest.log"),
      "freeze_log":sha(ROOT+"/logs/external-checkpoint-copy-freeze-step25.log"),
      "round1_log":sha(ROOT+"/logs/external-checkpoint-copy-round1-step25.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 25, N=25/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 25 only (first executable synchronous Kolt→native slice of #105, opened by separate PLAN decision after accepted Step 24 diagnostic); cycle N=25, plan revision r=1, attempt n=1/3 (first CHECK not accepted evidence-only, recheck accepted after round 1; counters unchanged throughout, no corrective attempt spent); overlay pdca-coder; criteria 105-SRC-NATIVE-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step25-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step25-ready.md sha256={refs['ready']} and check-receipt-step25-recheck-ready.md sha256={refs['recheck_ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=24→N=25 recorded by outgoing Step 24 writer ses_d47a6a95fffeQ2LM7S8s5wV62S before opening; Step 24 closed N=24/r=1/n=1/3 accepted diagnostic scope only, #105 whole NOT accepted, KSE0008/KSE0017/binding/suspension unverified and syntax refusal not called a CLR-binding error, campaign NOT done; historical STOP/campaign retrospective preserved).
- DO result (pinned): `observation-step25.md` sha256={refs['obs']}, `do-report-step25.md` sha256={refs['do']} — isolated prototype compiler `compiler/kolt_native.py` sha256 55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da (general recursive-descent emitter for the documented Int subset; no sample names/per-fixture bodies/hard-coded results), actual .kolt v1/v2/v3 → generated LLVM IR (x86_64-pc-linux-gnu) → `opt -passes=verify` exit 0 → `llc -O0` objects (`T compute`) → generated C hosts (symbol/arity from IR) → 13 native runs exit 0 with results recomputed by independent verifier (`logs/verify-step25.log` sha256={refs['verify']} 128/128 PASS; `logs/native-summary.log` sha256={refs['native_summary']}`); controlled body edit v1→v2 changed IR (mul3/sub7→mul5/add11) and every result at fixed arguments; five unsupported samples rejected exit 1 `unsupported` diagnostic with no output (`logs/unsupported-summary.log` sha256={refs['unsupported']}`); pinned user-local LLVM 14.0.0 absolute tools with recorded LD_LIBRARY_PATH, gcc 11.4.0 host link only, Context7 LangRef consulted (version caveat recorded); compat + task-start PASS (`logs/compat-step25.log` sha256={refs['compat']}`, `logs/task-start-compat-step25.log` sha256={refs['taskstart']}`, 1076 tracked paths all .pdca/). Evidence-only round 1 (`step25/step25-body-only-same-path-round1.md` sha256={refs['evidence_r1']}; manifest `logs/round1-artifact-manifest.log` sha256={refs['manifest_r1']}`): identical input/output paths, argv, signature, C host and arguments (7, 5) in both variants in one temporary work area, only body lines 2-3 of the same temporary input edited — IR mul3/sub7→mul5/add11 (preserved work IR sha256 1faa9d36…3639f → df46fec1…bbd10626), fresh native 19→51, 12/12 runs exit 0. No other checks rerun; candidate unchanged (pins verified before the round-1 runs).
- CHECK reports (as returned, pinned verbatim): r1 `check-report-step25-r1.md` sha256={refs['verdict_r1']} (ses_d477a064dffedrK3qbAR6ODGyK; verdict `not accepted` at N=25/r=1/n=1/3 — 105-SRC-NATIVE-1 met, 105-SRC-NATIVE-2 `unverified` (original v1/v2 runs differed in input AND output paths; no-literal-names check does not exclude kernel selection by another path feature), 105-SRC-NATIVE-3 met; no product defect confirmed; route CHECK→DO evidence-only round 1 `step25-body-only-same-path`); recheck accepted `check-report-step25-accepted.md` sha256={refs['verdict']} (same CHECK session; verdict `accepted` — 105-SRC-NATIVE-1 met, 105-SRC-NATIVE-2 met (same-path control: paths/commands/signature/C host/(7,5) identical, body-only edit changed IR and fresh native result 19→51, 12/12 exit 0), 105-SRC-NATIVE-3 met; r1 finding closed, no product defect confirmed; overflow not checked; route CHECK→ACT). Accepted scope is the synchronous slice only.
- Independence (separate pinned record): `check-independence-actual-runs-step25.md` sha256={refs['indep']} (literal primary attestation, live host DB re-read: DO ses_d477e6318ffegcJ4HxBXmAsPqQ pdca-executor opencode-go/muse-ember-1.1#max 76 assistant records vs CHECK ses_d477a064dffedrK3qbAR6ODGyK pdca-check openai/gpt-6.2-sol#high 12 assistant records (initial + recheck); 0 errors in either session; no alternate model/variant or failover — independence satisfied on actuals).
- Counters/defect history: N=25/r=1/n=1/3 (opened at n=1 by fresh sole writer ses_d477e6318ffegcJ4HxBXmAsPqQ against primary-attested boundary pair sha256 8df4119afd8298dcc3569703845ae3ba620e44b6dad189a8bce9f3af04fc2517; CHECK r1 not accepted evidence-only on key 105-SRC-NATIVE-2/body-only-same-path (first occurrence Step 25, no prior fix/recurrence), round 1 closed the gap on the unchanged candidate with no new attempt and no fix applied, recheck accepted; defect history for the key records the unverified finding and its closure, no product defect confirmed); Steps 1-24 closed history preserved in status.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 25 record; round-1 pair sha256 e0ed1a85a6dc1d245c85464cee1a53d39ad1d4781fcc55663a0daea4266f2917, cmp exit 0, 984479/984479); packets/receipts `check-packet-step25-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step25-ready.md` sha256={refs['ready']}, `check-receipt-step25-recheck-ready.md` sha256={refs['recheck_ready']}`; logs `logs/verify-step25.log` sha256={refs['verify']}`, `logs/native-summary.log` sha256={refs['native_summary']}`, `logs/unsupported-summary.log` sha256={refs['unsupported']}`, `logs/compat-step25.log` sha256={refs['compat']}`, `logs/task-start-compat-step25.log` sha256={refs['taskstart']}`, `logs/round1-artifact-manifest.log` sha256={refs['manifest_r1']}`; checkpoint logs `../logs/external-checkpoint-copy-freeze-step25.log` sha256={refs['freeze_log']}`, `../logs/external-checkpoint-copy-round1-step25.log` sha256={refs['round1_log']}`.
- Acceptance scope/limits: accepted Step 25 covers ONLY the synchronous source-dependent slice (real .kolt integer function → generated LLVM IR → native execution with runtime arguments; same-paths body-only control changed IR and result; five unsupported constructs explicitly rejected). It does NOT credit Task/await, suspension inference, CLR interop, the full Reader.ReadAsync() sample, direct CLR completion, fast/pending paths, cross-thread resumption (7+35=42), races, the mixed synchronous prototype, overflow behaviour, or migration — all remaining #105 requirements stay preserved. It does NOT mark the campaign done (whole-goal CHECK remains) and does not by itself select/open Step 26 (planner boundary decision after ACT). No step-25 commit exists yet (local autocommit only after this retrospective closes ACT; push/PR require fresh user show+approve).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->", "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "## Contract: pdca/references/check.md" not in text, "candidate-check contract must not be in retrospective packet"
    assert "105-SRC-NATIVE-2" in text and "step25-body-only-same-path" in text
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
