#!/usr/bin/env python3
"""Assemble Step 39 FINAL ready recheck receipt (corrective n=3) directly
from exact sources: complete check.md + PLAN-selected coder/dotnet
sections verbatim + boundary PLAN verbatim + final cycle brief with
current candidate pins computed and verified at packaging + verbatim
prior CHECK r1/r2/r3, scout, round-1 evidence report, round1-n2 and
round1-n3 summary logs. Packaging only; holds on mismatch; no runs."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
OUT=STEP+"/check-receipt-step39-final-recheck-ready.md"
PAIR_SHA="0a9bf1a2f6c9f91e1cd4d652f2d0a1e1f2dc35f2ae4b49d37a110c8eac202246"
PAIR_SIZE=1855595
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step39-boundary.md"
PLAN_SHA="88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254"
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
CODER_HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase — DO and CHECK)","### Security boundaries"]
DOTNET_HEADINGS=["## .NET toolchain and commands","### Semantic tooling for C# symbols","### Tests are judged on the applicable complete scope","### Coverage comparison and report reuse","### Freeze order and line endings","### Integration lane","### Test host safety (DO and CHECK)"]
ATTESTATION="""PRIMARY ATTESTATION — step-39 final corrective-attempt checkpoint pair (N=39/r=1/n=3/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0a9bf1a2f6c9f91e1cd4d652f2d0a1e1f2dc35f2ae4b49d37a110c8eac202246 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1855595/1855595; mtimes 2026-12-28 03:13:02 +0500 / 03:13:09 +0500.
- Git: ahead 8 (steps 31–38 local commits, not pushed); only status file modified-uncommitted; no step-39 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0a9bf1a2…ac202246, superseding a9bff48b… pair.

Proceed with final recheck of step 39 (attempt n=3/3): second correction — stale queries now refuse WITHOUT disclosing the current generation and without changing state, live operation completes normally; series 200+140 and verifier 173/173 as reported. Keep dispatch wording plain and brief (provider-filter interruption earlier in this checker session). No commit before acceptance; no push/PR without fresh approval."""
LIMITS="""
## Final recheck scope, history and known limits (judge transparently)
- Final recheck scope is the confirmed defect `105-repeat3-stale-token-alias-on-natural-reuse` at attempt n=3/3 (last permitted attempt). History, labelled separately: n=1 candidate (library e6e04e0b…) CHECK r1 `not accepted` (105-REPEAT-3 unverified) and recheck r2 `not accepted` (unmet, confirmed interference on natural reuse); evidence round 1 (no attempt spent) recorded the interference; fix 1 at n=2 (generation-aware handle + resolve-before-access) passed state-changing probes but CHECK r3 at n=2 found recurrence on the read path (generation query returned current generation 9 for stale handle 0x8); fix 2 at n=3 (bridge-only: generation/is_retired handle-form refusal -1 on generation mismatch, stale traces without record generation) is the candidate under this final recheck. Earlier results (n=1 verifier 133/133, n=2 verifier 157/157) are history only; current verifier result for this candidate is 173/173 (logs/verify-step39.log sha256 0a7f17799cabbca495e0ad6654f89067816e67f186fafa21649c7e598c27abfc).
- Judge on the preserved comparable traces: n=1 interference (logs/round1/, verbatim round-1 report above), n=2 read disclosure (logs/round1-n2/, summary verbatim above: savedGenObserved=9 for stale 0x8), n=3 refusal (logs/round1-n3/, summary verbatim above: savedGenObserved=-1, isRetired=-1, resume/ack INT_MIN stage13 with no mutation, release 0, close -1, live cycle 9 completes normally in every process). Preserved paths on the current candidate: canonical fastcompleted/after/obtain exit 0, sequential 200+140 in one process each with per-cycle cleanup to zero live/active.
- Limits preserved: sequential natural-reuse sequence only (slot 0 cycle1->cycle9; query also seed1000); no concurrent-ABA claim in either direction; no forced address coincidence (existing round-robin pool; handles differ by generation by design); no freed-memory access (pool slot is retained static storage). Generated-internal pointer-form calls after a successful resolve are internal protocol, not an external presentation boundary. No repeated completed-path cycles, GC-overlap, speed/time or mixed-prototype claim.
- Freeze-log pin disclosure (verified at packaging): `logs/external-checkpoint-copy-freeze-step39-n3.log` was written after the status freeze in the same dispatch and binds `source_sha256=0a9bf1a2f6c9f91e1cd4d652f2d0a1e1f2dc35f2ae4b49d37a110c8eac202246` with `RESULT=PASS` (verified by this script; it is included in the computed pins below). Earlier packets/receipts (n1 packet/receipt, n2 packet/recheck receipt in pins) are historical attestation vehicles for their attempts, labelled as such.
"""
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(path,heading):
    lines=open(path,encoding="utf-8").read().splitlines()
    lvl=len(heading)-len(heading.lstrip("#")); start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading: start=i; break
    if start is None: raise AssertionError(heading)
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#") and len(ln)-len(ln.lstrip("#"))<=lvl: break
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
def main():
    errs=[]
    for p in (STATUS,EXT):
        if sha(p)!=PAIR_SHA: errs.append(f"pair sha {p} {sha(p)}")
        if os.path.getsize(p)!=PAIR_SIZE: errs.append(f"pair size {p} {os.path.getsize(p)}")
    c=subprocess.run(["cmp",STATUS,EXT],capture_output=True,text=True)
    if c.returncode!=0: errs.append(f"cmp exit {c.returncode}")
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!=PLAN_SHA: errs.append("plan sha")
    EXPECTED={
        "bridge/bridge.c":"b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
        "compiler/kolt_repeat_native.py":"a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
        "build/librepeat.so":"b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987",
        "observation-step39.md":"e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0",
        "do-report-step39.md":"54700ea36039a7d9397a8134ff31924365d341c89d7e052ecdb94cb167efee0e",
        "logs/verify-step39.log":"0a7f17799cabbca495e0ad6654f89067816e67f186fafa21649c7e598c27abfc",
        "check-report-step39-r1.md":"bd4b1eae34f8f5fd08ff4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b",
        "check-report-step39-r2.md":"c1761eff7c4b0fe2811fd1cb5b8ef1b0b30087db467bae14252ffeaca605cc02",
        "check-report-step39-r3.md":"6a4abefda133bc22f8cc4e5eb373c5b07af925a39ed7c660be81028ea9c1d343",
        "scout-step39-repeat-stale-token.md":"802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d",
        "repeat-stale-token-natural-reuse-round1.md":"7dccab7417aa3e7c27b85182516811749944156f52d7ea1b39385afdaa339437",
        "logs/round1-n3/round1-n3-summary.log":"3f1799d14c43dc50f6bf1bb01876e425281cca63624cb7f6357c4f4446689fc7",
        "logs/round1-n2/round1-n2-summary.log":"894e12c0b699cb9f105b96244196641ca26b9be39c629dddd4256c50106106b3",
        "logs/round1/round1-summary.log":"f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac",
    }
    for rel,want in EXPECTED.items():
        p=os.path.join(STEP,rel)
        if not os.path.isfile(p) or sha(p)!=want: errs.append(f"expected pin mismatch {rel}")
    freezelog=STEP+"/logs/external-checkpoint-copy-freeze-step39-n3.log"
    fl=open(freezelog,encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "RESULT=PASS" not in fl: errs.append("freeze log does not bind pair")
    if errs:
        print("HOLD mismatch:",errs[:20],file=sys.stderr); return 1
    # computed pins: candidate sources/scripts, samples, build top-level, logs recursive, snapshots
    pins=[]
    for rel in ["observation-step39.md","do-report-step39.md","check-report-step39-r1.md","check-report-step39-r2.md","check-report-step39-r3.md","scout-step39-repeat-stale-token.md","repeat-stale-token-natural-reuse-round1.md","compiler/kolt_repeat_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-cancel/CancelHost.csproj","host-sequential/Program.cs","host-sequential/SequentialHost.csproj","round1-probehost/Program.cs","round1-probehost/ProbeHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","inspector/Program.cs","inspector/Step39Inspector.csproj","check-packet-step39-pending-attestation.md","check-packet-step39-pending-attestation-n2.md","check-receipt-step39-ready.md","check-receipt-step39-recheck-ready.md","check-receipt-step39-recheck-n2-ready.md"]:
        pins.append(rel)
    for fn in sorted(os.listdir(STEP)):
        if fn.endswith(".py"): pins.append(fn)
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if os.path.isfile(p): pins.append(f"{sub}/{fn}")
    for root,dirs,filenames in os.walk(os.path.join(STEP,"logs")):
        for fn in sorted(filenames): pins.append(os.path.relpath(os.path.join(root,fn),STEP))
    for snap in ("n1-snapshots","n2-snapshots"):
        for fn in sorted(os.listdir(os.path.join(STEP,snap))): pins.append(f"{snap}/{fn}")
    files={}
    for n in pins:
        if n=="make_ready_final39.py": continue
        p=os.path.join(STEP,n)
        if not os.path.exists(p): errs.append(f"missing {n}")
        else: files[n]=sha(p)
    if errs:
        print("HOLD mismatch:",errs[:20],file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    brief="""mode: candidate

- Packet kind: Step 39 final corrective candidate (attempt n=3/3), READY final recheck receipt (freeze pair attested by primary; dispatch final recheck CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md`. Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD d6c0b47909e047f61903e8e554a44ae569c56eae.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 39): .pdca/issue-104-105/rv1/step39/.
- Counters (from status): N=39, r=1, n=3/3 (current final corrective attempt; n=1/3 and n=2/3 preserved historically in snapshots/packets/receipts and labelled verdicts below); contract rv1. Defect key 105-repeat3-stale-token-alias-on-natural-reuse: confirmed at n=1 (CHECK r1 unverified, recheck r2 unmet — state-changing interference on natural slot reuse cycle1->cycle9); fix 1 at n=2 (generation-aware handle + resolve-before-access) removed state-changing interference; recheck r3 at n=2 confirmed recurrence on the read path (generation query returned current generation 9 for stale handle 0x8) — fix 1 recorded as failed-fix binding, not closed; fix 2 at n=3 (this candidate, bridge-only read/query refusal) is the last permitted attempt. Evidence round 1 spent no attempt.
- Form/scope: pdca-incremental campaign, Step 39 only, overlay pdca-dotnet inheriting pdca-coder (sections above). Criteria source: boundary PLAN inline (105-REPEAT-1 from 105-P1..2/105-E2/105-D1; 105-REPEAT-2 from 105-P3..4/105-E2; 105-REPEAT-3 from 105-P4/105-D2). Full original #105 preserved via scout refs.
- DO claims to judge: (1) Same Kolt source and canonical host as accepted Step 38 (hashes in pins); corrective compiler a1477e10… (generation-aware resume/ack prologues only vs Step 38 IR, verifier confinement); corrective bridge b3cd3118… (fix1 generation-aware handle/resolve + fix2 generation/is_retired query refusal -1 on stale generation, stale traces without record generation); library b2311c2d…. (2) Generation-aware boundary: host handle (generation<<3|slot); generated resume/ack resolve first (stage13 refusal before access on mismatch); every host-presented entry (getters, release, retired queries, ownership close/wait/state, generation) validates presented generation before dereference/state change/disclosure. (3) Comparable regressions: n=1 interference traces (logs/round1/, library e6e04e0b…), n=2 read-disclosure traces (logs/round1-n2/, savedGenObserved=9), n=3 refusal traces (logs/round1-n3/: stale query -1, resume/ack INT_MIN stage13 no mutation, release 0, close -1, live cycle 9 completes normally 50/1043 origin=1 in all six isolated processes). (4) Preserved paths rerun: canonical fastcompleted/after/obtain exit 0; sequential 200+140 one process each >128 cycles with per-cycle cleanup to zero live/active; verifier 173/173 PASS for this candidate (historical n=1 133/133 and n=2 157/157 labelled history in snapshots/logs); compat PASS backward-compatible confined to .pdca/. (5) Pinned LLVM14 absolute tools + LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, x86_64-pc-linux-gnu; DT_TEXTREL non-blocking as accepted steps.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Frozen candidate pins (sha256, computed and verified at packaging):
"""
    parts=[]
    parts.append("# CHECK receipt — Step 39 FINAL recheck READY (corrective n=3/3 freeze pair attested by primary)\n")
    parts.append("READY for independent final recheck CHECK: attested pair below (literal, supplied by driver); packaging verified pair/plan and every pin below against the frozen candidate before assembling this receipt (mismatch would hold packaging). Counters N=39/r=1/n=3/3; earlier attempts/results labelled history only. Packaging only: candidate, status and counters unchanged, no reruns, no tests.\n\n")
    parts.append("## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION+"\n\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 39 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers:
  - observation-step39.md (§§9-10) — corrective history, protocol, probe outcomes, limits.
  - logs/round1-n3/round1-n3-summary.log + run-stale-*.log — post-fix2 refusal/no-disclosure probes with normal completion.
  - logs/round1-n2/round1-n2-summary.log + run-stale-query-*.log — n=2 read-disclosure regression baseline (savedGenObserved=9).
  - logs/round1/round1-summary.log + run-stale-*.log — n=1 interference regression baseline.
  - logs/run-sequential-200-seed7.log, logs/run-sequential-140-seed1000.log, logs/seq-summary.log — preserved-path series on corrected candidate.
  - logs/run-fastcompleted-001.log, logs/run-after-seed7.log, logs/run-obtain-001.log — canonical controls.
  - logs/verify-step39.log (173/173 current; historical n1/n2 logs in snapshots/first-failed), logs/compat-step39.log, logs/task-start-compat-step39.log, logs/step38-pins.log — verifier (current + labelled history), compat, accepted-artifact pins.
  - n1-snapshots/, n2-snapshots/ — preserved pre-fix candidates/evidence (manifests pinned above).
""")
    for title,rel in [("Prior CHECK r1 (verbatim)","check-report-step39-r1.md"),("Prior CHECK r2 recheck (verbatim)","check-report-step39-r2.md"),("Prior CHECK r3 recheck at n=2 (verbatim)","check-report-step39-r3.md"),("Scout natural-reuse report (verbatim)","scout-step39-repeat-stale-token.md"),("Evidence round 1 report — n=1 interference (verbatim)","repeat-stale-token-natural-reuse-round1.md"),("Round1-n2 summary log — n=2 read disclosure (verbatim)","logs/round1-n2/round1-n2-summary.log"),("Round1-n3 summary log — post-fix2 refusal (verbatim)","logs/round1-n3/round1-n3-summary.log")]:
        txt=open(os.path.join(STEP,rel),encoding="utf-8").read()
        parts.append(f"\n## {title}\n\n"+txt.rstrip()+"\n")
    parts.append(LIMITS+"\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    endm="<!-- end CHECK handoff -->"
    assert text.splitlines()[-1]==endm
    assert check_md.rstrip() in text and plan_text.rstrip() in text and ATTESTATION in text
    for s in coder_secs+dotnet_secs: assert s.rstrip() in text, s.splitlines()[0]
    for n,d in files.items(): assert d in text, n
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]==endm
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins={len(files)} pair_sha={PAIR_SHA}")
    return 0
if __name__=="__main__": sys.exit(main())
