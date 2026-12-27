#!/usr/bin/env python3
"""Assemble Step 26 READY RECHECK receipt (evidence round 1
`step26-clr-root-lifecycle`) after primary attestation of the round-1
checkpoint pair. Includes: literal primary attestation verbatim +
complete check.md verbatim + PLAN-selected pdca-coder/pdca-dotnet
sections verbatim + boundary PLAN verbatim + unchanged #104/#105 scout
originals verbatim + prior CHECK r1 verbatim + round-1 independent scout
observation verbatim + binding log verbatim + cycle brief. Packaging
only: verifies pair hashes/sizes/cmp, plan hash, refs, frozen packet
pins (re-verified against disk), round-1 hard pins and the round-1
checkpoint log BEFORE writing; holds on any mismatch. Runs no product
build/test. Does not modify status/counters/candidate."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step26"
OUT=STEP+"/check-receipt-step26-recheck-ready.md"
HEAD="84ab475fca4be204e7c899d75e1e1676336166f1"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step26-boundary.md"
PLAN_SHA="9a8c5eb17c04d44b385f30709684544b8c2386eeda1926f29cef87c2e28b08ee"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="23841128a77c90cc88dba98acaafeaf41ada506a982aa1eee09a79fbfb1b795a"
PAIR_SIZE=1038062
ROUND1LOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step26.log"
ROUND1LOG_SHA="bb962858b418cd707b307960623dfd0921d669d83fabe73087f6aa3daf8aa995"
PACKET="check-packet-step26-pending-attestation.md"
PACKET_SHA="75596ae6afa6b39336d53a2431484963a44192e03b66f474442374133c3b0a73"
CHECKER="ses_d4765c474ffeXUR43BqCyf2DrD"
SCOUT="ses_d47645c65ffeKOwZTCIKDBhJx8"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d476c309cffehcgp4mmVAYy3T3")
ATTESTATION="""PRIMARY ATTESTATION — step-26 evidence-round-1 checkpoint pair (N=26/r=1/n=1/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 23841128a77c90cc88dba98acaafeaf41ada506a982aa1eee09a79fbfb1b795a (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step26.log`)
- cmp exit 0; sizes 1038062/1038062; mtimes 2026-12-27 22:48:02 +0500 / 22:48:02 +0500.
- Git: ahead 1 (step-25 local commit 84ab475fc, not pushed); only status file modified-uncommitted; no step-26 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 23841128…fb1b795a, superseding 23760905… pair.

Proceed with recheck of step 26 (evidence round: scout observation bound to the frozen build and the three saved traces — adapter source shows GCHandle.Alloc receiving exactly the Task returned by ReadAsync(), first release deleting the entry and calling Free(), repeated release exiting without a second Free(); traces are consistent with that order but are not a low-level CLR trace and do not cover concurrent release — limits preserved). No commit before acceptance; no push/PR without fresh approval."""
HARD_PINS={
 "observation-step26.md":"688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6",
 "do-report-step26.md":"ebe5c0c21bb7d8f41e2ef875f48b749ad041c776e8c3a43c5e2dd085d33a2da4",
 "check-receipt-step26-ready.md":"2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f",
 "check-report-step26-r1.md":"babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6",
 "step26-clr-root-lifecycle-observation.md":"3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7",
 "step26-clr-root-lifecycle-round1.md":"8f00cae859c24834a086796b3db0d39e22c703d172155b2860d541cf4348b3ff",
 "logs/round1-binding-step26.log":"de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f",
 "compiler/kolt_task_native.py":"0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537",
 "host/Program.cs":"9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7",
 "build/host-out/TaskOnlyHost.dll":"16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e",
 "logs/verify-step26.log":"454b194da28c1c86dfde962d34ab15010959a42989e2650b64f05574f2fdc627",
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
    if len(pins)<70: errs.append(f"packet pins parsed {len(pins)} < 70")
    for rel,h in pins.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"frozen packet pin {rel}")
    if sha(ROUND1LOG)!=ROUND1LOG_SHA: errs.append("round1 copy log sha")
    if PAIR_SHA not in open(ROUND1LOG,encoding="utf-8").read(): errs.append("round1 log pair sha absent")
    check_r1=open(os.path.join(STEP,"check-report-step26-r1.md"),encoding="utf-8").read()
    if "step26-clr-root-lifecycle" not in check_r1 or "not accepted" not in check_r1: errs.append("check r1 content")
    scout=open(os.path.join(STEP,"step26-clr-root-lifecycle-observation.md"),encoding="utf-8").read()
    for tok in ["GCHandle.Alloc(task, GCHandleType.Normal)","Unconfirmed","sameAsLast=True"]:
        if tok not in scout: errs.append(f"scout token {tok[:40]}")
    bind=open(os.path.join(STEP,"logs/round1-binding-step26.log"),encoding="utf-8").read()
    for tok in ["16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e","src-anchors-order","binding PASS","src-no-lock-observed"]:
        if tok not in bind: errs.append(f"binding token {tok[:40]}")
    if os.path.exists(OUT): errs.append("recheck receipt already exists (hold, do not overwrite)")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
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
    for rel in ["evidence_round1_26.py","round1_status26.py","copy_checkpoint_round1_26.py","build_packet26.py","freeze_status26.py","copy_checkpoint_freeze26.py","build_ready_receipt26.py"]:
        files[rel]=sha(os.path.join(STEP,rel))
    parts=[]
    parts.append("# CHECK receipt — Step 26 RECHECK READY (evidence round 1 `step26-clr-root-lifecycle`; round-1 pair attested by primary)\n")
    parts.append("READY for independent RECHECK by the same checker session named in the brief: the round-1 checkpoint pair below was attested by the primary (literal attestation supplied by driver, reproduced verbatim); packaging verified pair/original/frozen-candidate/round-1 pins before assembling this receipt (mismatch would hold packaging). Counters N=26/r=1/n=1/3 unchanged (evidence-only round 1 spent no attempt). Packaging only: candidate, status and counters unchanged, no new runs.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 26 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Original #104 (complete, unchanged verbatim: scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487)\n\n")
    parts.append(scout104.rstrip()+"\n")
    parts.append("\n## Original #105 (complete, unchanged verbatim: scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54)\n\n")
    parts.append(scout105.rstrip()+"\n")
    parts.append("\n## Prior CHECK r1 (complete, verbatim: check-report-step26-r1.md sha256 babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6)\n\n")
    parts.append(check_r1.rstrip()+"\n")
    parts.append("\n## Round-1 independent scout observation (complete, verbatim: step26-clr-root-lifecycle-observation.md sha256 3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7; scout session ses_d47645c65ffeKOwZTCIKDBhJx8)\n\n")
    parts.append(scout.rstrip()+"\n")
    parts.append("\n## Round-1 identity binding log (complete, verbatim: logs/round1-binding-step26.log sha256 de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f)\n\n")
    parts.append(bind.rstrip()+"\n")
    parts.append("""
## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."
- First ready receipt (superseded by this recheck receipt, preserved unchanged): `check-receipt-step26-ready.md` sha256 `2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f`.
""")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 26 RECHECK (evidence round 1), READY. Intended checker: the same CHECK session {CHECKER} that issued r1 `not accepted` (inline above). Pending packet `check-packet-step26-pending-attestation.md` sha256 {PACKET_SHA} preserved unchanged; first ready receipt `check-receipt-step26-ready.md` sha256 2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f preserved unchanged.
- What changed since r1: NOTHING in the candidate. Evidence-only round 1 added proof artifacts (`check-report-step26-r1.md`, scout observation, evidence file, binding log, status bookkeeping); counters N=26/r=1/n=1/3 unchanged, no attempt spent, no builds/reruns. Every frozen packet pin was parsed from the pending packet and re-verified against disk at packaging time (mismatch would have held); candidate pins are identical to the freeze (observation 688520dc…2cd2bf6, compiler 0ed87be4…b164537, host/Program.cs 9fc25b69…03c7).
- Criteria: judge `105-TASK-ONLY-3` on the round-1 lifecycle binding below (that was the sole blocking `unverified` at r1; no product defect was confirmed); `105-TASK-ONLY-1`/`105-TASK-ONLY-2` were `met` at r1 on the preserved original evidence (not rerun in round 1 — recheck decides reuse/sufficiency). PLAN/originals inline above; all other #105 requirements preserved, NOT a whole-goal CHECK.
- Round-1 proof (`step26-clr-root-lifecycle`, evidence file `step26-clr-root-lifecycle-round1.md` sha256 8f00cae859c24834a086796b3db0d39e22c703d172155b2860d541cf4348b3ff, binding log `logs/round1-binding-step26.log` sha256 de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f inline above): independent scout observation (verbatim above, session {SCOUT}) bound by the executor read-only — inspected `host/Program.cs` sha256 9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7 matches the frozen packet pin; assembled `build/host-out/TaskOnlyHost.dll` sha256 16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e sits beside the apphost used in all three trace argvs, and `build-host.log` (exit 0) binds that build to the same pinned csproj. Source anchors (line-verified): the single `task` variable flows `Reader.ReadAsync()` -> `GCHandle.Alloc(task, GCHandleType.Normal)` -> `Entry{{Root, Task, TaskId}}` store returning that entry's id; `Release` removes the entry BEFORE `e.Root.Free()` and a missing id returns 0 without touching any root, so a repeated release cannot free the same root again. Preserved traces (no rerun: logs/run-task-001..003.log, each exit 0) consistently show sameAsLast=True, Pending after return and after forced GC, Completed/result=35 on the same handle, release ret=1 then ret=0 with releaseCount staying 1, then Missing.
- Identity binding: the round-1 binder re-verified the attested freeze pair `23760905…e3d18b098`, HEAD, frozen pins (candidate, first ready receipt, packet, descriptor, fixture dll, verify log) BEFORE writing its evidence and held on mismatch (none); packaging re-verified all packet pins + round-1 hard pins (incl. host DLL sha256 above) again. Candidate content is therefore the same frozen candidate judged at r1.
- Limits preserved verbatim (do not upgrade): there is NO low-level CLR GCHandle allocate/free trace in the preserved evidence and none was created in round 1 — binding rests on the pinned source identity of the single task variable plus the assembled adapter's recorded traces, consistent with that order; GC survival alone does not isolate the adapter root from fixture references (r1 finding); no lock/synchronisation around the adapter Table is observed in source, so concurrent Release behaviour is NOT established and not claimed; traces do not cover concurrent release. Full GC guarantees, await and cross-thread resumption remain out of scope and uncredited.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new runs/commit/remote/publication.
- Evidence root (Step 26): .pdca/issue-104-105/rv1/step26/.
- Counters/defects: N=26, r=1, n=1/3 unchanged (evidence-only round spent no attempt); defect history unchanged — r1 finding `105-TASK-ONLY-3/clr-root-lifecycle` recorded as unverified evidence gap, no product defect confirmed, no fix applied.
- Git policy: NO commit before independent recheck acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main.
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES} (DO/evidence writer; CHECK r1 author {CHECKER} distinct, scout {SCOUT} distinct). Independence is the driver's to verify.
- Frozen candidate + round-1 pins (packet pins re-verified, round-1 artifacts pinned at packaging):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - step26-clr-root-lifecycle-round1.md — round-1 evidence report (pinned sources, binding list, preserved limits).
  - step26-clr-root-lifecycle-observation.md — independent scout observation (also inline above).
  - logs/round1-binding-step26.log — read-only binding computations (pair/pins/DLL/source anchors/trace fragments; also inline above).
  - check-report-step26-r1.md — prior CHECK r1 verdict (also inline above).
  - observation-step26.md, do-report-step26.md — original frozen candidate claims/evidence (105-TASK-ONLY-1/2 met at r1; metadata binding, generated IR, 3 traces, same-path control, integer slice, refusals, pinned toolchain).
  - logs/run-task-001..003.log, logs/task-summary.log, logs/metadata-*.log, logs/sensitivity-summary.log, logs/int-summary.log, logs/unsupported-summary.log, logs/verify-step26.log (49/49 PASS), logs/compat-step26.log, logs/task-start-compat-step26.log, logs/artifact-manifest.log, logs/env-tool-identity.log — original run evidence (unchanged since freeze).
  - ../logs/external-checkpoint-copy-round1-step26.log — cp/cmp exits 0, both sha256 23841128…fb1b795a, sizes 1038062/1038062, HEAD/branch recorded; pair attested above (literal).
  - ../logs/external-checkpoint-copy-freeze-step26.log — original freeze pair 23760905…e3d18b098 (superseded by the round-1 pair above for status identity; candidate pins unchanged).
- Limits (unchanged): isolated prototype route only; Task-only obtain path with interactive-style fixture gate; await/continuation, suspension inference, cross-thread migration, completed fast-path, failure/cancellation and races remain unclaimed preserved requirements of #105; round 1 reran nothing and created no low-level CLR trace.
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
    assert PAIR_SHA in text and CHECKER in text and SCOUT in text and "step26-clr-root-lifecycle" in text and "GCHandle.Alloc" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
