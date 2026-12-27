#!/usr/bin/env python3
"""Assemble Step 39 READY recheck receipt (corrective n=2) from the frozen
corrective PENDING packet plus verbatim prior CHECK r1/r2, scout,
round-1 evidence report and round1-n2 summary. Packaging only:
verifies attested pair, frozen packet and every pin in it plus
round pins; holds (exit 1, no write) on mismatch. No runs/tests."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET=STEP+"/check-packet-step39-pending-attestation-n2.md"
OUT=STEP+"/check-receipt-step39-recheck-n2-ready.md"
PAIR_SHA="a9bff48b0f8a409470ff722d7c664b26f892da9d66e6f14fda05e92eba1514b7"
PAIR_SIZE=1842865
PACKET_SHA="0195840cae10d77a2c0e810454ebd65e9b008a98c2b6a6c69ed7819477b9866d"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step39-boundary.md"
PLAN_SHA="88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254"
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
CODER_HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase — DO and CHECK)","### Security boundaries"]
DOTNET_HEADINGS=["## .NET toolchain and commands","### Semantic tooling for C# symbols","### Tests are judged on the applicable complete scope","### Coverage comparison and report reuse","### Freeze order and line endings","### Integration lane","### Test host safety (DO and CHECK)"]
ATTESTATION="""PRIMARY ATTESTATION — step-39 corrective-attempt checkpoint pair (N=39/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a9bff48b0f8a409470ff722d7c664b26f892da9d66e6f14fda05e92eba1514b7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1842865/1842865; mtimes 2026-12-28 03:08:45 +0500 / 03:08:53 +0500.
- Git: ahead 8 (steps 31–38 local commits, not pushed); only status file modified-uncommitted; no step-39 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a9bff48b…ba1514b7, superseding af3fb6a3… pair.

Proceed with recheck of step 39 (corrective attempt n=2/3, after the resumed review directed this route): generation-aware token boundary on the corrected candidate — stale probes rejected before any access or state change, live operation completes normally; series 200+140 and verifier 157/157 as reported. Note the earlier provider-filter interruption in this checker session: keep the dispatch wording plain and brief. No commit before acceptance; no push/PR without fresh approval."""
LIMITS="""
## Recheck scope, fix history and known limits (judge transparently)
- Recheck scope is the confirmed defect `105-repeat3-stale-token-alias-on-natural-reuse` (first occurrence at n=1, no prior fix; evidence round 1 spent no attempt) and the corrected candidate at n=2/3. Prior verdicts verbatim above: r1 `not accepted` (105-REPEAT-3 unverified), recheck r2 `not accepted` (105-REPEAT-3 unmet on unchanged n=1 library e6e04e0b…). Fix 1 at n=2: generation-aware opaque handle (generation<<3|slot); generated resume/ack resolve first (stage=13 refusal before ownership/frame access on generation mismatch); every host-presented bridge entry validates presented generation before dereference/state change. Judge whether stale presentations after natural slot reuse are now refused with no access/mutation while the live operation completes normally, on the preserved-path evidence in the packet body.
- Pre-fix interference traces are preserved verbatim above (round-1 report) and in logs/round1/ on library e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3 (n=1 snapshots in n1-snapshots/); post-fix refusal evidence is in logs/round1-n2/ (summary verbatim above): saved cycle-1 handle 0x8 (gen1 slot0) at live cycle 9 (0x48 gen9 slot0) — resume/ack INT_MIN stage13 with outcome/acked/claim unchanged, release 0, close -1, query generation 9 != saved 1, then normal completion (50 seed7 / 1043 seed1000-query). Series 200+140 and canonical controls rerun on corrected library 7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666, verifier 157/157 as reported in the packet body.
- Limits preserved: evidence covers the sequential natural-reuse sequence only (slot 0 cycle1->cycle9; query also seed1000); no concurrent-ABA claim in either direction, no forced address coincidence (existing round-robin pool), no freed-memory access. Generated-internal pointer-form calls after a successful resolve are internal protocol, not an external presentation boundary. No repeated completed-path cycles, GC-overlap, speed/time or mixed-prototype claim.
- Freeze-log pin disclosure (verified at packaging): `logs/external-checkpoint-copy-freeze-step39-n2.log` was written after the corrective packet was built, so it is not among the packet pins; its body binds `source_sha256=a9bff48b0f8a409470ff722d7c664b26f892da9d66e6f14fda05e92eba1514b7` with `RESULT=PASS` (verified by this script). Freeze scripts created after the packet (`freeze_status39_n2.py`, `copy_checkpoint_freeze39_n2.py`) are packaging bookkeeping likewise not packet-pinned. DT_TEXTREL recorded as in accepted steps.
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
    if sha(PACKET)!=PACKET_SHA: errs.append(f"packet sha {sha(PACKET)}")
    packet=open(PACKET,encoding="utf-8").read()
    if packet.splitlines()[-1]!="<!-- end CHECK handoff -->": errs.append("packet last line")
    pins=re.findall(r"^  - (.+) sha256=([0-9a-f]{64})$",packet,re.M)
    if len(pins)<150: errs.append(f"pins parsed {len(pins)}")
    for rel,expected in pins:
        p=os.path.join(STEP,rel)
        if not os.path.isfile(p): errs.append(f"pin missing {rel}")
        elif sha(p)!=expected: errs.append(f"pin mismatch {rel}")
    ROUND_PINS={
        "check-report-step39-r1.md":"bd4b1eae34f8f5fd08ff4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b",
        "check-report-step39-r2.md":"c1761eff7c4b0fe2811fd1cb5b8ef1b0b30087db467bae14252ffeaca605cc02",
        "scout-step39-repeat-stale-token.md":"802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d",
        "repeat-stale-token-natural-reuse-round1.md":"7dccab7417aa3e7c27b85182516811749944156f52d7ea1b39385afdaa339437",
        "logs/round1-n2/round1-n2-summary.log":sha(STEP+"/logs/round1-n2/round1-n2-summary.log"),
        "build/librepeat.so":"7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666",
    }
    for rel,expected in ROUND_PINS.items():
        p=os.path.join(STEP,rel)
        if rel=="logs/round1-n2/round1-n2-summary.log": continue  # dynamic sha recorded below
        if not os.path.isfile(p) or sha(p)!=expected: errs.append(f"round pin mismatch {rel}")
    freezelog=STEP+"/logs/external-checkpoint-copy-freeze-step39-n2.log"
    fl=open(freezelog,encoding="utf-8").read() if os.path.isfile(freezelog) else ""
    if f"source_sha256={PAIR_SHA}" not in fl or "RESULT=PASS" not in fl: errs.append("freeze copy log does not bind pair")
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    if check_md.rstrip() not in packet: errs.append("check.md not verbatim in packet")
    if plan_text.rstrip() not in packet: errs.append("plan not verbatim in packet")
    secs=[extract(CODER,h) for h in CODER_HEADINGS]+[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    for s in secs:
        if s.rstrip() not in packet: errs.append(f"section not verbatim: {s.splitlines()[0]}")
    check1=open(STEP+"/check-report-step39-r1.md",encoding="utf-8").read()
    check2=open(STEP+"/check-report-step39-r2.md",encoding="utf-8").read()
    scout=open(STEP+"/scout-step39-repeat-stale-token.md",encoding="utf-8").read()
    ev=open(STEP+"/repeat-stale-token-natural-reuse-round1.md",encoding="utf-8").read()
    summ2=open(STEP+"/logs/round1-n2/round1-n2-summary.log",encoding="utf-8").read()
    if errs:
        print("HOLD mismatch:",errs[:20],file=sys.stderr); return 1
    marker="## Contract: pdca/references/check.md (complete, verbatim)"
    body=packet[packet.index(marker):]
    endm="<!-- end CHECK handoff -->"
    assert body.rstrip().endswith(endm)
    body=body.rstrip()[:-len(endm)].rstrip()+"\n"
    old_kind="Packet kind: Step 39 CORRECTIVE candidate freeze (attempt n=2), PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation)."
    assert body.count(old_kind)==1
    body=body.replace(old_kind,"Packet kind: Step 39 CORRECTIVE candidate freeze, READY recheck receipt (corrective freeze pair attested by primary; dispatch recheck CHECK from this receipt).",1)
    assert "N=39, r=1, n=2/3" in body
    assert "157/157" in body
    header="""# CHECK receipt — Step 39 READY recheck (corrective n=2 freeze pair attested by primary)
READY for independent recheck CHECK: attested pair below (literal, supplied by driver); packaging verified pair/plan/frozen corrective packet hash, every packet pin and the round pins before assembling this receipt (mismatch would hold packaging). Counters N=39/r=1/n=2/3; defect key 105-repeat3-stale-token-alias-on-natural-reuse (first occurrence n=1, no prior fix, fix 1 at n=2). Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

"""
    round_pins_text="\n".join(f"  - {rel} sha256={expected}" for rel,expected in ROUND_PINS.items())
    text=(header+ATTESTATION+"\n\n"+body
          +"\n## Round pins (verified at packaging)\n\n"+round_pins_text+"\n"
          +"\n## Prior CHECK r1 (verbatim)\n\n"+check1.rstrip()+"\n"
          +"\n## Prior CHECK r2 recheck (verbatim)\n\n"+check2.rstrip()+"\n"
          +"\n## Scout natural-reuse report (verbatim)\n\n"+scout.rstrip()+"\n"
          +"\n## Evidence round 1 report — pre-fix interference (verbatim)\n\n"+ev.rstrip()+"\n"
          +"\n## Round1-n2 summary log (verbatim)\n\n"+summ2.rstrip()+"\n"
          +LIMITS+"\n<!-- end CHECK handoff -->\n")
    assert text.splitlines()[-1]==endm
    assert check_md.rstrip() in text and plan_text.rstrip() in text and ATTESTATION in text
    assert check1.rstrip() in text and check2.rstrip() in text and scout.rstrip() in text and ev.rstrip() in text and summ2.rstrip() in text
    for s in secs: assert s.rstrip() in text, s.splitlines()[0]
    for rel,expected in pins: assert expected in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]==endm
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} round_pins={len(ROUND_PINS)} pair_sha={PAIR_SHA}")
    return 0
if __name__=="__main__": sys.exit(main())
