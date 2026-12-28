#!/usr/bin/env python3
"""Assemble Step 59 evidence-round-1 READY recheck receipt. Packaging only:
verifies the attested evidence-round checkpoint pair, PLAN/originals, both
prior CHECK pins and every regenerated candidate pin (incl. evidence-round1
artifacts), then emits a READY receipt (complete check.md + applicable
pdca-coder/pdca-dotnet sections + frozen PLAN verbatim inline, round-1
cycle brief/pins/evidence pointers, originals and prior CHECKs bound by
hash) under a READY header with the literal primary attestation. Holds
(exit 1, no write) on any mismatch. No status/candidate changes, no runs."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step59"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
OUT=STEP+"/check-receipt-step59-evidence-round1-recheck-ready.md"
PAIR_SHA="7b64a60db9bf52111d455adf4f873c185f85ab39bd88c1d3d7da1301c8ac2d01"
PAIR_SIZE=2863419
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step59-boundary.md"
PLAN_SHA="00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"
HEAD="3213a1e1f9ebca838cc5398a1ec4518bf9353486"
FREEZELOG_SHA="ad45ccda504854a62131cf567d6a5f6ff2e7a52bb06a618885e63127d91b0b9d"
FREEZE_SCRIPT_SHA="cd8324aa674f902703c5bba618be9fe7b85c391888f489c60bc7a75b9f41333c"
COPY_SCRIPT_SHA="95e2679f6f6d9d5a1a54d4b7b14eef9a3caa2b07b71406b0aef556549f38c30e"
CHECK_R1_SHA="030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1"
CHECK_RECHECK_SHA="187fe538a1d791bd4a8ca000afdf9379daf9b5bf66db7b4ce8732e760f06ab2a"
ORIGINALS=[
    (WT+"/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md","e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md","182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md","9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
CODER_HEADINGS=[
    "## Existing-test compatibility",
    "### Code evidence requirements",
    "### Semantic probes",
    "### Coverage evidence lifecycle",
    "### Build and test command forms",
    "### Test run safety (every phase — DO and CHECK)",
    "### Security boundaries",
]
DOTNET_HEADINGS=[
    "## .NET toolchain and commands",
    "### Semantic tooling for C# symbols",
    "### Tests are judged on the applicable complete scope",
    "### Coverage comparison and report reuse",
    "### Freeze order and line endings",
    "### Integration lane",
    "### Test host safety (DO and CHECK)",
]
ATTESTATION="""PRIMARY ATTESTATION — step-59 evidence-round-1 checkpoint pair (still N=59/r=1/n=2/3; candidate unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 7b64a60db9bf52111d455adf4f873c185f85ab39bd88c1d3d7da1301c8ac2d01 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2863419/2863419; mtimes 2026-12-28 08:46:11 +0500 / 08:46:13 +0500.
- Git: ahead 28 (steps 31–58 local commits, not pushed); only status file modified-uncommitted; no step-59 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 7b64a60d…01c8ac2d01, superseding 1b515fc0… pair.

Proceed with recheck of step 59 (evidence round): the same frozen predicate applied to the two saved n=1 traces rejected both precisely for the actual early root release before both attempts ended — tying the refusal to early release specifically, on the unchanged candidate. No commit before acceptance; no push/PR without fresh approval."""
LIMITS="""
## Ready recheck scope, prior verdicts, baseline-predicate evidence and known limits (judge transparently)
- Ready scope is the unchanged CORRECTIVE Step 59 candidate at N=59/r=1/n=2/3 plus evidence-only round 1. Prior verdict history bound by hash: CHECK r1 at n=1/3 (`check-report-step59-r1.md` sha256 `030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1`) — not accepted, 105-GC-OVERLAP-1/2 met, -3 unmet on confirmed defect `105-GC-OVERLAP-3/root-release-before-both-attempts-end` (first occurrence, no prior fix); corrective fix 1 at n=2/3 (host-only deferred rooted-handle release); recheck CHECK at n=2/3 (`check-report-step59-n2-recheck.md` sha256 `187fe538a1d791bd4a8ca000afdf9379daf9b5bf66db7b4ce8732e760f06ab2a`) — criteria 105-GC-OVERLAP-1..3 met on the corrected traces and the defect finding refuted for n=2, but the pdca-coder Code-evidence row unverified for lack of a same-executable-test receipt rejecting the preserved n=1 trace for the early release specifically; route was CHECK -> DO evidence-only. This round-1 receipt exists to close exactly that binding gap and nothing else; counters did not move.
- BASELINE-PREDICATE EVIDENCE (judge from saved logs, no reruns needed; the application was NOT rerun and the candidate NOT rebuilt/edited — bindings before/after identical): the same frozen executable predicate `own_predicate59.py` sha256 `4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26` that accepted both corrected n=2 traces (exit 0 receipts `logs/regression-gc-own-resume-seed7.log` sha256 `381495bb…`, `logs/regression-gc-own-resume-seed0.log` sha256 `44cfe4a4…`, reused as-is) was applied with exact argv `python3 <abs own_predicate59.py> gc-own-resume <abs n1-snapshots/logs/run-gc-own-resume-seed{7,0}.log>` to both preserved n=1 traces: exit 1 on seed7 (`evidence-round1/logs/predicate-n1-seed7.log` sha256 `a9e29ba4…`) and exit 1 on seed0 (`evidence-round1/logs/predicate-n1-seed0.log` sha256 `8649c87b…`). The diagnostic on both includes the explicit causal reason `immediate TASK_RELEASE_CALLBACK present in gc-own trace (rooted handle freed before both attempts ended — the n=1 defect)` in addition to absent deferred/handle-release markers, so the refusal is tied to the early release itself and not merely to missing n=2 markers.
- ORDER READOUT (same preserved traces, separate diagnostic script `root_release_order_readout59.py` sha256 `b1a16426…`, no predicate/candidate change; `evidence-round1/logs/order-readout.log` sha256 `c54803e5…`): for each seed the actual n=1 event order is `:103 TASK_RELEASE_CALLBACK liveRoots=0 releaseCount=1` < `:107 OWNERSHIP_RESUME_RELEASED` < `:108 CLR_CONTINUATION_AFTER_TRAMPOLINE` < `:109 OWNERSHIP_TEARDOWN_WAIT_RETURNED` < `:114 HOST_OWN_TEARDOWN_JOINED`, with `TASK_RELEASE_CALLBACK_DEFERRED` and `HOST_GCOVERLAP_HANDLE_RELEASE` absent; checks release_before_trampoline_return / before_wait_return / before_join all True on both seeds. The corrected n=2 traces show the inverse required order (DEFERRED with the root live, single actual release after trampoline return and teardown join, before destroys) — compare `logs/run-gc-own-resume-seed{7,0}.log`. n=1 traces/results are labelled baseline/history only; do not credit them as current-candidate evidence.
- CORRECTED CANDIDATE (unchanged in this round): compiler/bridge/IR/lib byte-identical to n=1 and accepted Step 36; host fix 1 defers the rooted-handle release in gc-own-resume mode until after trampoline return and teardown wait/join; forced gen2 GC inside the callback/teardown overlap and the single-resume result (42/35) are preserved as judged met at recheck; executor verification remains verify59 327/327 PASS exit 0 over saved artifacts, compat PASS confined to .pdca/. Retained controls (own/gc/late/cancel/fault/after/race, fastcompleted, obtain) earn no gc-overlap credit.
- NOT proven and not to be credited: the second ordering under forced GC; concurrent ABA; other interthread combinations; simultaneous resume/destroy; GC stress/immediate Task collection; migration from distinct TIDs; concurrent independent completions; general registry safety; release ordering in non-gc modes; timings/measurements/mixed prototype; any behaviour beyond the exercised callback-wins scenario and environment (x86_64-pc-linux-gnu, dotnet 10.0.401, pinned LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). #105 whole remains open.
- Freeze disclosure (verified at packaging): the pins in this receipt were regenerated live at packaging and include the evidence-round1 artifacts (runner/readout scripts, predicate logs, readout, bindings, summary, evidence report, freeze/copy scripts and the round-1 freeze copy log), whose hashes are re-verified by the pin loop; disclosed constants re-verified live regardless of pin inclusion: freeze copy log `evidence-round1/logs/external-checkpoint-copy-freeze-step59-round1.log` sha256 `ad45ccda504854a62131cf567d6a5f6ff2e7a52bb06a618885e63127d91b0b9d` (binds `source_sha256=7b64a60db9bf52111d455adf4f873c185f85ab39bd88c1d3d7da1301c8ac2d01`, cp/cmp exit 0), `freeze_status59_round1.py` sha256 `cd8324aa674f902703c5bba618be9fe7b85c391888f489c60bc7a75b9f41333c`, `copy_checkpoint_freeze59_round1.py` sha256 `95e2679f6f6d9d5a1a54d4b7b14eef9a3caa2b07b71406b0aef556549f38c30e`. This receipt's own builder `make_ready59_round1.py` is post-freeze packaging. The n=2 corrective pair (1b515fc0…) and n=1 pair (fa4db56d…) are superseded for reliance by the attested round-1 pair above; their packets/receipts remain bound history in the pins.
"""

def sha(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest()

def extract(path, heading):
    lines=open(path,encoding="utf-8").read().splitlines()
    lvl=len(heading)-len(heading.lstrip("#"))
    start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading:
            start=i; break
    if start is None:
        raise AssertionError(f"heading not found {heading} in {path}")
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#"):
            if len(ln)-len(ln.lstrip("#"))<=lvl:
                break
        out.append(ln)
    while out and out[-1]=="":
        out.pop()
    return "\n".join(out)+"\n"

def main():
    errs=[]
    status_pre=sha(STATUS)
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
    for p,want in ORIGINALS:
        if not os.path.isfile(p) or sha(p)!=want: errs.append(f"original pin mismatch {p}")
    for rel,want in [("check-report-step59-r1.md",CHECK_R1_SHA),("check-report-step59-n2-recheck.md",CHECK_RECHECK_SHA)]:
        if sha(os.path.join(STEP,rel))!=want: errs.append(f"prior CHECK pin mismatch {rel}")
    freezelog=STEP+"/evidence-round1/logs/external-checkpoint-copy-freeze-step59-round1.log"
    fl=open(freezelog,encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "[cp]" not in fl or "[cmp]" not in fl or "-> exit 0" not in fl:
        errs.append("round1 freeze copy log does not bind attested pair")
    if not os.path.isfile(freezelog) or sha(freezelog)!=FREEZELOG_SHA: errs.append("freeze log sha mismatch")
    if sha(STEP+"/evidence-round1/freeze_status59_round1.py")!=FREEZE_SCRIPT_SHA: errs.append("freeze script sha mismatch")
    if sha(STEP+"/evidence-round1/copy_checkpoint_freeze59_round1.py")!=COPY_SCRIPT_SHA: errs.append("copy script sha mismatch")
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    secs=[extract(CODER,h) for h in CODER_HEADINGS]+[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    # tail from frozen n=2 pending packet, updated for round 1
    pkt=open(STEP+"/check-packet-step59-n2-pending-attestation.md",encoding="utf-8").read()
    if pkt.splitlines()[-1]!="<!-- end CHECK handoff -->": errs.append("source packet last line")
    tmarker="## Cycle brief"
    assert pkt.count(tmarker)==1
    tail=pkt.split(tmarker,1)[1]
    endm="<!-- end CHECK handoff -->"
    tail=tmarker+tail.rstrip()[: -len(endm)].rstrip()+"\n"
    def sub1(pat,new,text):
        text2,n=re.subn(pat,new,text,count=1,flags=re.M)
        assert n==1, pat[:80]
        return text2
    tail=sub1(r"^- Packet kind:.*$",
      "- Packet kind: Step 59 corrective candidate (n=2) + evidence-only round 1, READY recheck receipt (evidence-round freeze pair attested by primary; dispatch independent recheck CHECK from this receipt).", tail)
    tail=sub1(r"^- Counters \(from status\):.*$",
      "- Counters (from status): N=59, r=1, n=2/3 (evidence-only round 1 does not move counters); contract rv1. Prior verdicts: CHECK r1 at n=1/3 not accepted (105-GC-OVERLAP-3 unmet, confirmed defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end, first occurrence, no prior fix; check-report-step59-r1.md sha256 "+CHECK_R1_SHA+") -> corrective fix 1 at n=2 -> recheck CHECK at n=2/3 not accepted only on the pdca-coder Code-evidence unverified row with criteria OVERLAP-1..3 met and the defect refuted for n=2 (check-report-step59-n2-recheck.md sha256 "+CHECK_RECHECK_SHA+") -> evidence-only round 1 (action step59-root-release-baseline-predicate): same frozen predicate rejects both preserved n=1 traces exit 1 for the actual early release, readout proves the :103<:108<:109<:114 order. Step 58 closed @3213a1e1f9ebca838cc5398a1ec4518bf9353486 preserved; sole writer ses_d454d272cffe5ZBglPmRfVZfKQ; candidate unchanged in this round (bindings before/after equal in evidence-round1 logs).", tail)
    tail=sub1(r"^- DO claims to judge:.*$",
      "- DO claims to judge: (1) Corrected candidate unchanged from the attested n=2 freeze (compiler/bridge/IR/lib byte-identical to n=1; host fix 1 deferred rooted-handle release in gc-own-resume only; verify 327/327 PASS as reported). (2) Baseline-predicate evidence (round 1 core): the identical frozen predicate own_predicate59.py sha256 4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26 applied with exact argv python3 <abs predicate> gc-own-resume <abs n1-snapshots/logs/run-gc-own-resume-seed{7,0}.log> exits 1 on BOTH preserved n=1 traces, with the explicit reason immediate TASK_RELEASE_CALLBACK present (rooted handle freed before both attempts ended — the n=1 defect) plus absent deferred/handle-release markers and order violations (evidence-round1/logs/predicate-n1-seed{7,0}.log). (3) Order readout from the same traces: :103 immediate release (liveRoots=0) < :107 ownership release < :108 trampoline return < :109 teardown wait return < :114 teardown join; DEFERRED/HANDLE_RELEASE markers absent; all early-release checks True on both seeds (evidence-round1/logs/order-readout.log) — tying each rejection to the actual early-release order, not merely to absent n=2 markers. (4) Positive n=2 receipts reused without application rerun: regression-gc-own-resume-seed{7,0}.log exit 0 PASS with the same predicate on the corrected traces. (5) Controls/regressions and compat unchanged from the attested n=2 candidate; n=1 traces/results are labelled baseline/history only. (6) Preserved dev iterations: n=1 verifier first pass 319/323; n=2 runner attempt 1 predicate-only failure and verifier first pass 325/327 (deferred=true literal), instrumentation-only fixes; evidence round itself had no failed run (expected rejections exit 1 by design, recorded as such).", tail)
    # pins regenerated live over the current candidate incl. evidence-round1
    pins=[]
    def add(rel):
        p=os.path.join(STEP,rel)
        if os.path.isfile(p) and rel!="check-receipt-step59-evidence-round1-recheck-ready.md":
            pins.append(rel)
    for fn in sorted(os.listdir(STEP)):
        if fn.endswith(".py") or fn.endswith(".md"): add(fn)
    for d in ["compiler","bridge","host","host-completed","host-fault","host-cancel","host-race",
              "fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race",
              "inspector","samples","n1-snapshots","evidence-round1"]:
        base=os.path.join(STEP,d)
        for root,dirs,files in os.walk(base):
            dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
            for f in sorted(files): add(os.path.relpath(os.path.join(root,f),STEP))
    bdir=os.path.join(STEP,"build")
    for f in sorted(os.listdir(bdir)):
        if os.path.isfile(os.path.join(bdir,f)): add("build/"+f)
    for root,dirs,files in os.walk(os.path.join(STEP,"sensitivity","preserved")):
        for f in sorted(files): add(os.path.relpath(os.path.join(root,f),STEP))
    for root,dirs,files in os.walk(os.path.join(STEP,"logs")):
        for f in sorted(files):
            if f.endswith(".log"): add(os.path.relpath(os.path.join(root,f),STEP))
    pins=sorted(set(pins))
    pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(STEP,rel))}" for rel in pins)
    tail=sub1(r"- Frozen candidate pins \(sha256\):\n(?:.*\n)*?(?=- Evidence pointers)",
              "- Frozen candidate pins (sha256):\n"+pin_lines+"\n", tail)
    evidence="""- Evidence pointers (full logs under evidence root):
  - evidence-round1/evidence-report-step59-round1.md — round-1 evidence report (literal recheck CHECK pin, frozen-predicate argv/exits/diagnostics on both n=1 traces, order readout summary, reused positive n=2 receipts, bindings unchanged).
  - evidence-round1/logs/predicate-n1-seed7.log, evidence-round1/logs/predicate-n1-seed0.log — frozen predicate (own_predicate59.py sha256 4d5a2085…) on the preserved n=1 traces: exit 1 both, explicit immediate-release reason + absent deferred/handle markers + order violations; exact argv/UTC/exit in each log.
  - evidence-round1/logs/order-readout.log — readout from the same n=1 traces: TASK_RELEASE_CALLBACK :103 < OWNERSHIP_RESUME_RELEASED :107 < AFTER_TRAMPOLINE :108 < WAIT_RETURNED :109 < JOINED :114, DEFERRED/HANDLE_RELEASE absent, early-release checks True both seeds.
  - evidence-round1/logs/evidence-summary.log, logs/bindings-before.log, logs/bindings-after.log — round summary, candidate bindings identical before/after (host/compiler/bridge/predicate/lib + both trace generations).
  - logs/regression-gc-own-resume-seed7.log, logs/regression-gc-own-resume-seed0.log — POSITIVE n=2 receipts reused as-is (same predicate exit 0 PASS on corrected traces; application not rerun in this round).
  - logs/run-gc-own-resume-seed7.log, logs/run-gc-own-resume-seed0.log — corrected n=2 traces (DEFERRED root-live -> trampoline return -> wait/join -> single HANDLE_RELEASE -> destroys); judge OVERLAP-1..3 here.
  - n1-snapshots/logs/run-gc-own-resume-seed7.log, n1-snapshots/logs/run-gc-own-resume-seed0.log — preserved n=1 NEGATIVE baseline traces (immediate release :103 before :108/:109/:114), labelled history only; n1-snapshots/manifest.log binds the n=1 preservation.
  - check-report-step59-r1.md — literal CHECK r1 verdict (not accepted, OVERLAP-3 defect); check-report-step59-n2-recheck.md — literal recheck verdict (criteria met / defect refuted, evidence row unverified -> this round).
  - observation-step59-n2.md, do-report-step59-n2.md, observation-step59.md (n=1 original) — corrective and original evidence reports.
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — retained Step 36 regressions (no credit).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log, logs/run-late-seed7.log, logs/run-late-seed0.log, logs/run-cancel-seed7.log, logs/run-cancel-seed0.log, logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log, logs/run-after-seed7.log, logs/run-after-seed0.log, logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log, logs/run-fastcompleted-001.log, logs/run-obtain-001.log — retained regressions/controls on the same library (no gc-overlap credit).
  - logs/own-summary.log, logs/regression-own-summary.log, logs/sensitivity-summary.log, logs/int-summary.log, logs/unsupported-summary.log, sensitivity/preserved/ — summaries, receipts, body sensitivity, integer slice, rejections.
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — resolved CLR declaration + capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage.
  - logs/first-failed/ — preserved n=1 verifier first pass, n=2 runner attempt 1 and n=2 verifier first pass; instrumentation-only fixes as recorded.
  - logs/verify-step59.log — 327/327 PASS; logs/compat-step59.log, logs/task-start-compat-step59.log — backward-compatible PASS.
"""
    tail=sub1(r"- Evidence pointers \(full logs under evidence root\):\n(?:.*\n)*?(?=- CHECK independence/evidence note:)", evidence, tail)
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    orig_block=("\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready59_round1.py): "
        + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p,w in ORIGINALS)
        + "; frozen PLAN sha256 " + PLAN_SHA
        + "; prior CHECK r1 (n=1/3, not accepted) check-report-step59-r1.md sha256 " + CHECK_R1_SHA
        + "; prior recheck CHECK (n=2/3, evidence-row unverified) check-report-step59-n2-recheck.md sha256 " + CHECK_RECHECK_SHA + ".\n")
    header="""# CHECK receipt — Step 59 evidence round 1 READY recheck (freeze pair attested by primary)
READY for independent recheck CHECK: the evidence-round checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/prior-CHECK hashes and every candidate pin regenerated live (incl. evidence-round1) before assembling this receipt (mismatch would hold packaging). Counters N=59/r=1/n=2/3 from status (evidence-only round does not move counters). Packaging only: candidate, status and counters unchanged, no reruns, no tests. n=1 traces/results are labelled baseline/history only.

## Primary attestation (literal, supplied by driver)

"""
    text=(header+ATTESTATION+"\n\n===== pdca references/check.md =====\n"+check_md
        +"\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n"+"\n".join(secs[:len(CODER_HEADINGS)])
        +"\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n"+"\n".join(secs[len(CODER_HEADINGS):])
        +"\n## PLAN Step 59 boundary (complete, verbatim)\n\n"+plan_text
        +orig_block+"\n"+tail+LIMITS+"\n<!-- end CHECK handoff -->\n")
    assert text.splitlines()[-1]==endm
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION in text
    for s in secs:
        assert s.rstrip() in text, s.splitlines()[0]
    for rel in pins:
        assert sha(os.path.join(STEP,rel)) in text, rel
    for p,want in ORIGINALS:
        assert want in text, p
    assert FREEZE_SCRIPT_SHA in text and COPY_SCRIPT_SHA in text and FREEZELOG_SHA in text
    assert CHECK_R1_SHA in text and CHECK_RECHECK_SHA in text
    if sha(STATUS)!=status_pre:
        print("HOLD: status changed during packaging", file=sys.stderr)
        return 1
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]==endm
    assert sha(STATUS)==PAIR_SHA
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA} status_unchanged=True")
    return 0

if __name__=="__main__":
    sys.exit(main())
