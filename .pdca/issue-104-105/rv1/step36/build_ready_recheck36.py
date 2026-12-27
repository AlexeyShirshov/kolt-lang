#!/usr/bin/env python3
"""Assemble Step 36 READY RECHECK receipt (evidence round 1
`step36-ownership-record-lifetime`) after primary attestation of the
round-1 checkpoint pair. Includes: literal primary attestation verbatim +
complete check.md verbatim + PLAN-selected pdca-coder/pdca-dotnet sections
verbatim + boundary PLAN verbatim + unchanged #104/#105 scout originals
verbatim + prior CHECK r1 verbatim + round-1 scout observation verbatim +
binding log verbatim + cycle brief. Packaging only: verifies pair
hashes/sizes/cmp, plan hash, refs, frozen packet pins (re-verified against
disk), round-1 hard pins and the round-1 checkpoint log BEFORE writing;
holds on any mismatch. Runs no product build/test. Does not modify
status/counters/candidate."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step36"
OUT=STEP+"/check-receipt-step36-recheck-ready.md"
HEAD="1bfac8f95ab788ebdbb5db333193346bb4626e38"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step36-boundary.md"
PLAN_SHA="96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="f3f51c353eb26562318b1b86a74f970578dff5ab31788f345966411d02d87d1b"
PAIR_SIZE=1634559
ROUND1LOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step36.log"
ROUND1LOG_SHA="cfeaa920ff122123eefdee9dda8b92fac849d3f3a5283cbb9c90197efb3ef616"
PACKET="check-packet-step36-pending-attestation.md"
PACKET_SHA="efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957"
CHECKER="ses_d46bb17eeffekpW2znXS7KP72q"
SCOUT="ses_d46b995daffenkZlvZM2BKJN1e"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46c42e5affeWyKXm1lz4mKQpO")
ATTESTATION="""PRIMARY ATTESTATION — step-36 evidence-round-1 checkpoint pair (N=36/r=1/n=1/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: f3f51c353eb26562318b1b86a74f970578dff5ab31788f345966411d02d87d1b (identical on both copies, primary-computed)
- cmp exit 0; sizes 1634559/1634559; mtimes 2026-12-28 01:54:07 +0500 / 01:54:13 +0500.
- Git: ahead 5 (steps 31–35 local commits, not pushed); only status file modified-uncommitted; no step-36 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to f3f51c35…2d87d1b, superseding a059b0b1… pair.

Proceed with recheck of step 36 (evidence round on the previously unverified 105-TEARDOWN-RACE-3 point): scout observation bound to the frozen candidate — the separate ownership record is static scalar accounting (pointer + state) in preallocated storage, not a holder of the operation resource; the separately acquired GCHandle, token and frames were each released exactly once in BOTH modes before process exit; no new runs performed. No commit before acceptance; no push/PR without fresh approval."""
HARD_PINS={
 "observation-step36.md":"3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73",
 "do-report-step36.md":"8b3aa7320b1f4119f94cd61efa083b82c5cfb6ba33f7ffa615090c65461d8952",
 "check-receipt-step36-ready.md":"9a3c473d57d83f961f50e3feacf0704117489ee6d79702d57277e7cfc9d7137f",
 "check-report-step36-r1.md":"ad285990b454836b8a4b744ddac14165e467cc8697f0c9f2605cba7477956fd6",
 "scout-step36-ownership-record-lifetime.md":"91265ee24fff60f07ba86d8881a8118f9d99b7663936ac416639c555c37065a4",
 "step36-ownership-record-lifetime-round1.md":"b9f0af02f9ed03564df03f02cf95f6dcbe4152c635411250bcf9c223cdc09b98",
 "logs/round1-binding-step36.log":"264b0d44e18aa75abaf1537c22cfa4cad14132df4c80260d7100ba1698245b66",
 "compiler/kolt_own_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 "bridge/bridge.c":"b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 "host/Program.cs":"1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7",
 "logs/verify-step36.log":"c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733",
 "logs/own-summary.log":"30d800d0370962d6a75543014761d85d81f06a5e80143cc5c55e15ab438ac3d9",
}
REFS={
 ".pdca/issue-104-105/rv1/check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 ".pdca/issue-104-105/rv1/scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 ".pdca/issue-104-105/rv1/scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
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
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(path, heading):
    lines=open(path,encoding="utf-8").read().splitlines()
    lvl=len(heading)-len(heading.lstrip("#"))
    start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading:
            start=i; break
    if start is None: raise AssertionError(f"heading not found {heading} in {path}")
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#"):
            l2=len(ln)-len(ln.lstrip("#"))
            if l2<=lvl: break
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    cmp_rc=subprocess.run(["cmp",STATUS,EXTERNAL],cwd=WT,capture_output=True,text=True).returncode
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if cmp_rc!=0: errs.append(f"cmp exit {cmp_rc}")
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXTERNAL)!=PAIR_SHA: errs.append(f"external sha {sha(EXTERNAL)}")
    if os.path.getsize(STATUS)!=PAIR_SIZE or os.path.getsize(EXTERNAL)!=PAIR_SIZE: errs.append("pair sizes")
    if sha(PLAN)!=PLAN_SHA: errs.append("plan sha")
    for rel,h in REFS.items():
        p=os.path.join(WT,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"ref {rel}")
    for rel,h in HARD_PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"hard pin {rel}")
    pkt_path=os.path.join(STEP,PACKET)
    if not os.path.exists(pkt_path) or sha(pkt_path)!=PACKET_SHA: errs.append("pending packet sha")
    pkt_text=open(pkt_path,encoding="utf-8").read() if os.path.exists(pkt_path) else ""
    if not pkt_text.splitlines() or pkt_text.splitlines()[-1]!="<!-- end CHECK handoff -->": errs.append("pending packet end marker")
    pins=dict(re.findall(r"^  - (\S+) sha256=([0-9a-f]{64})$", pkt_text, re.M))
    if len(pins)<100: errs.append(f"packet pins parsed {len(pins)} < 100")
    for rel,h in pins.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"frozen packet pin {rel}")
    if sha(ROUND1LOG)!=ROUND1LOG_SHA: errs.append("round1 copy log sha")
    if PAIR_SHA not in open(ROUND1LOG,encoding="utf-8").read(): errs.append("round1 log pair sha absent")
    check_r1=open(os.path.join(STEP,"check-report-step36-r1.md"),encoding="utf-8").read()
    if "step36-ownership-record-lifetime" not in check_r1 or "not accepted" not in check_r1: errs.append("check r1 content")
    scout=open(os.path.join(STEP,"scout-step36-ownership-record-lifetime.md"),encoding="utf-8").read()
    for tok in ["struct KoltOwnershipRecord","g_ownership[KOLT_TOKEN_REGISTRY_MAX]","Unconfirmed"]:
        if tok not in scout: errs.append(f"scout token {tok[:40]}")
    bind=open(os.path.join(STEP,"logs/round1-binding-step36.log"),encoding="utf-8").read()
    for tok in ["b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490","struct fields pointer+int only: True","TASK_RELEASE_CALLBACK","HOST_OWN_HANDLE_RELEASE","RESULT=PASS"]:
        if tok not in bind: errs.append(f"binding token {tok[:40]}")
    if os.path.exists(OUT): errs.append("recheck receipt already exists (hold, do not overwrite)")
    if errs:
        print("HOLD mismatch:",errs[:30],file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    scout104=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md",encoding="utf-8").read()
    scout105=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md",encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    files=dict(pins)
    files.update(HARD_PINS)
    for fn in sorted(os.listdir(os.path.join(STEP,"logs"))):
        if fn.startswith("round1-"):
            files[f"logs/{fn}"]=sha(os.path.join(STEP,"logs",fn))
    for rel in ["evidence_round1_36.py","round1_status36.py","copy_checkpoint_round1_36.py","build_packet36.py","freeze_status36.py","copy_checkpoint_freeze36.py","make_ready36.py","adapt_ready36.py","build_ready_recheck36.py"]:
        files[rel]=sha(os.path.join(STEP,rel))
    parts=[]
    parts.append("# CHECK receipt — Step 36 RECHECK READY (evidence round 1 `step36-ownership-record-lifetime`; round-1 pair attested by primary)\n")
    parts.append("READY for independent RECHECK by the same checker session named in the brief: the round-1 checkpoint pair below was attested by the primary (literal attestation supplied by driver, reproduced verbatim); packaging verified pair/original/frozen-candidate/round-1 pins before assembling this receipt (mismatch would hold packaging). Counters N=36/r=1/n=1/3 unchanged (evidence-only round 1 spent no attempt). Packaging only: candidate, status and counters unchanged, no new runs.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 36 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Original #104 (complete, unchanged verbatim: scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487)\n\n")
    parts.append(scout104.rstrip()+"\n")
    parts.append("\n## Original #105 (complete, unchanged verbatim: scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54)\n\n")
    parts.append(scout105.rstrip()+"\n")
    parts.append("\n## Prior CHECK r1 (complete, verbatim: check-report-step36-r1.md sha256 ad285990b454836b8a4b744ddac14165e467cc8697f0c9f2605cba7477956fd6)\n\n")
    parts.append(check_r1.rstrip()+"\n")
    parts.append("\n## Round-1 independent scout observation (complete, verbatim: scout-step36-ownership-record-lifetime.md sha256 91265ee24fff60f07ba86d8881a8118f9d99b7663936ac416639c555c37065a4; scout session ses_d46b995daffenkZlvZM2BKJN1e)\n\n")
    parts.append(scout.rstrip()+"\n")
    parts.append("\n## Round-1 identity binding log (complete, verbatim: logs/round1-binding-step36.log sha256 264b0d44e18aa75abaf1537c22cfa4cad14132df4c80260d7100ba1698245b66)\n\n")
    parts.append(bind.rstrip()+"\n")
    parts.append("""
## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."
- First ready receipt (superseded by this recheck receipt, preserved unchanged): `check-receipt-step36-ready.md` sha256 `9a3c473d57d83f961f50e3feacf0704117489ee6d79702d57277e7cfc9d7137f`.
""")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 36 RECHECK (evidence round 1), READY. Intended checker: the same CHECK session {CHECKER} that issued r1 `not accepted` (inline above). Pending packet `check-packet-step36-pending-attestation.md` sha256 {PACKET_SHA} preserved unchanged; first ready receipt `check-receipt-step36-ready.md` sha256 9a3c473d57d83f961f50e3feacf0704117489ee6d79702d57277e7cfc9d7137f preserved unchanged.
- What changed since r1: NOTHING in the candidate. Evidence-only round 1 added proof artifacts (`check-report-step36-r1.md`, scout observation, evidence file, binding log, status bookkeeping); counters N=36/r=1/n=1/3 unchanged, no attempt spent, no builds/reruns. Every frozen packet pin was parsed from the pending packet and re-verified against disk at packaging time (mismatch would have held); candidate pins are identical to the freeze (observation 3057135b…2fb73, compiler 72128018…626c1d, bridge b855b9cd…57490, host 1a372264…6a5ba7).
- Criteria: judge `105-TEARDOWN-RACE-3` on the round-1 ownership-record-lifetime binding below (that was the sole blocking `unverified` at r1; no product defect was confirmed); `105-TEARDOWN-RACE-1`/`105-TEARDOWN-RACE-2` were `met` at r1 on the preserved original evidence (not rerun in round 1 — recheck decides reuse/sufficiency). PLAN/originals inline above; all other #105 requirements preserved, NOT a whole-goal CHECK.
- Round-1 proof (`step36-ownership-record-lifetime`, evidence file `step36-ownership-record-lifetime-round1.md` sha256 b9f0af02f9ed03564df03f02cf95f6dcbe4152c635411250bcf9c223cdc09b98, binding log `logs/round1-binding-step36.log` sha256 264b0d44e18aa75abaf1537c22cfa4cad14132df4c80260d7100ba1698245b66 inline above): independent scout observation (verbatim above, session {SCOUT}) bound by the executor read-only — recomputed frozen pins bridge b855b9cd…57490 / host 1a372264…6a5ba7 / compiler 72128018…626c1d / observation 3057135b…2fb73 / packet efa8971b…bb957 / verify c652fea2…28733 all match the frozen packet. Source anchors (line-verified in binding log): the ownership record is `struct KoltOwnershipRecord {{ void *token; int state; }}` in the preallocated static array `g_ownership[KOLT_TOKEN_REGISTRY_MAX]` (bridge.c:146,170–174); registration writes only the token pointer value and OPEN state (:239, no malloc/calloc in the region); gate decisions are pointer-value registry lookups without token dereference. Separately acquired operation resources are bound in both preserved modes: GCHandle root Alloc (host:340) + Table store (:341) released by Remove+Root.Free (:748–749) — own-resume TASK_RELEASE_CALLBACK ret=1 liveRoots=0 releaseCount=1 (run log:95, second=0 :146), own-teardown HOST_OWN_HANDLE_RELEASE first=1 liveRoots=0 (run log:85, second=0 in HOST_OWN_OBSERVED :99); token calloc (bridge:441) released retire-then-free (:703) first/second 1/0 in both modes; frames destroyed exactly once each on loop owner A (destroys=2). The static record therefore retains only pointer-value+state process-lifetime accounting, not a GCHandle, Task, continuation or frame.
- Identity binding: the round-1 binder re-verified the attested freeze pair `a059b0b1…b439711`, HEAD, and frozen pins (candidate, first ready receipt, packet, verify log) BEFORE writing its evidence and held on mismatch (none); packaging re-verified all packet pins + round-1 hard pins again. Candidate content is therefore the same frozen candidate judged at r1.
- Limits preserved verbatim (do not upgrade): there is NO heap census and NO low-level CLR handle-table trace in the preserved evidence and none was created in round 1 — binding rests on the pinned source identity (static scalar record layout) plus the recorded traces' release counts/timing before process exit; static bridge arrays live for the process by prototype design; ABA/token-pointer reuse is not claimed (token_create resets records on reuse; scenarios create no token after release); general registry thread-safety beyond the tested callback/teardown paths, GC overlap, migration, concurrent completions of independent operations, ack-entry racing, measurements/mixed prototype remain unclaimed preserved requirements of #105.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new runs/commit/remote/publication.
- Evidence root (Step 36): .pdca/issue-104-105/rv1/step36/.
- Counters/defects: N=36, r=1, n=1/3 unchanged (evidence-only round spent no attempt); defect history unchanged — r1 finding `step36-ownership-record-lifetime` recorded as unverified evidence gap, no product defect confirmed, no fix applied.
- Git policy: NO commit before independent recheck acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main.
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES} (DO/evidence writer; CHECK r1 author {CHECKER} distinct, scout {SCOUT} distinct). Independence is the driver's to verify.
- Frozen candidate + round-1 pins (packet pins re-verified, round-1 artifacts pinned at packaging):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - step36-ownership-record-lifetime-round1.md — round-1 evidence report (pinned sources, binding list, preserved limits).
  - scout-step36-ownership-record-lifetime.md — independent scout observation (also inline above).
  - logs/round1-binding-step36.log — read-only binding computations (pair/pins/source anchors/trace line bindings; also inline above).
  - check-report-step36-r1.md — prior CHECK r1 verdict (also inline above).
  - observation-step36.md, do-report-step36.md — original frozen candidate claims/evidence (105-TEARDOWN-RACE-1/2 met at r1; metadata binding, generated IR, own-mode traces, regressions, pinned toolchain).
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log, logs/own-summary.log, logs/regression-own-summary.log, logs/metadata-*.log, logs/sensitivity-summary.log, logs/int-summary.log, logs/unsupported-summary.log, logs/verify-step36.log (293/293 PASS), logs/compat-step36.log, logs/task-start-compat-step36.log, logs/artifact-manifest.log, logs/env-tool-identity.log — original run evidence (unchanged since freeze).
  - ../logs/external-checkpoint-copy-round1-step36.log — cp/cmp exits 0, both sha256 f3f51c35…2d87d1b, sizes 1634559/1634559, HEAD/branch recorded; pair attested above (literal).
  - ../logs/external-checkpoint-copy-freeze-step36.log — original freeze pair a059b0b1…b439711 (superseded by the round-1 pair above for status identity; candidate pins unchanged).
- Limits (unchanged): isolated prototype route only; two deterministic overlap scenarios only; general registry safety, ABA, GC overlap, migration, concurrent independent completions, ack race, measurements/mixed remain unclaimed preserved requirements of #105; round 1 reran nothing and created no heap census.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text, "check.md incomplete"
    assert plan_text.rstrip() in text, "plan incomplete"
    assert ATTESTATION.rstrip() in text, "attestation missing"
    assert scout104.rstrip() in text and scout105.rstrip() in text, "scout incomplete"
    assert check_r1.rstrip() in text, "check r1 incomplete"
    assert scout.rstrip() in text, "round1 scout observation incomplete"
    assert bind.rstrip() in text, "binding log incomplete"
    for s in coder_secs+dotnet_secs: assert s.rstrip() in text, s.splitlines()[0]
    assert PAIR_SHA in text and CHECKER in text and SCOUT in text and "step36-ownership-record-lifetime" in text and "KoltOwnershipRecord" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
