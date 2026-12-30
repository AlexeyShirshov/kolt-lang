#!/usr/bin/env python3
"""Assemble Step 25 READY RECHECK receipt (round 1) after primary attestation
of the evidence-round-1 checkpoint pair. Includes: literal primary
attestation verbatim + complete check.md verbatim + PLAN-selected
pdca-coder sections verbatim (exact headings) + boundary PLAN verbatim +
unchanged #104/#105 scout originals verbatim + prior CHECK r1 verbatim +
cycle brief binding the same-path round-1 proof to the unchanged frozen
candidate. Packaging only: verifies pair hashes/sizes/cmp, plan hash,
refs, frozen packet pins (re-verified against disk), round-1 hard pins
and the round-1 checkpoint log BEFORE writing; holds on any mismatch.
Runs no product build/test. Does not modify status/counters/candidate."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step25"
OUT=STEP+"/check-receipt-step25-recheck-ready.md"
HEAD="b013c37a8661c2b0eda5a68e78336282531a1d40"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step25-boundary.md"
PLAN_SHA="39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="e0ed1a85a6dc1d245c85464cee1a53d39ad1d4781fcc55663a0daea4266f2917"
PAIR_SIZE=984479
ROUND1LOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step25.log"
ROUND1LOG_SHA="58dcfd3a57ae2f9cc0fd01c3ee8139841bd000295f2e42af3a2b9453ee2638d5"
PACKET="check-packet-step25-pending-attestation.md"
PACKET_SHA="7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832"
CHECKER="ses_d477a064dffedrK3qbAR6ODGyK"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d477e6318ffegcJ4HxBXmAsPqQ")
ATTESTATION="""PRIMARY ATTESTATION — step-25 evidence-round-1 checkpoint pair (N=25/r=1/n=1/3; counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e0ed1a85a6dc1d245c85464cee1a53d39ad1d4781fcc55663a0daea4266f2917 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step25.log`)
- cmp exit 0; sizes 984479/984479; mtimes 2026-12-27 22:25:16 +0500 / 22:25:18 +0500.
- Git: ahead 2 (steps 23–24 local commits, not pushed); only status file modified-uncommitted; no step-25 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to e0ed1a85…daea4266f2917, superseding b9ab176a… pair.

Proceed with recheck of step 25 (same-path control evidence gathered on the frozen candidate: identical paths, commands, signature and arguments (7,5) in both variants, only the .kolt function body differs in a temp copy; both builds and all 12 commands exit 0; IR changed and native result 19 → 51 — closing the prior bodies+paths confound). No commit before acceptance; no push/PR without fresh approval."""
HARD_PINS={
 "observation-step25.md":"9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
 "do-report-step25.md":"783b21b9d79a11cec30f7e53ee2b49f6101ebc19b05ea0ff4a92f957aa2cb6ea",
 "check-receipt-step25-ready.md":"aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f",
 "check-report-step25-r1.md":"f456714d7d6309bf92f533441ecd3ae3c8d8491ba56789f48f89148cbe3d7b51",
 "step25-body-only-same-path-round1.md":"6c7dfc320f594e14f9447681ca64b55f0ebc50acfec7a5b359b4dd69c13cd604",
 "compiler/kolt_native.py":"55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
 "logs/verify-step25.log":"08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa",
 "logs/round1-artifact-manifest.log":"5b073b4fb169091b4b9d66d8a6907319875bf12bb4caf28f1e44d0ff8aa5fab7",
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
    check_r1=open(os.path.join(STEP,"check-report-step25-r1.md"),encoding="utf-8").read()
    if "step25-body-only-same-path" not in check_r1 or "not accepted" not in check_r1: errs.append("check r1 content")
    ev=open(os.path.join(STEP,"step25-body-only-same-path-round1.md"),encoding="utf-8").read()
    for tok in ["compute.kolt","19","51","1faa9d36ecc7b024645e231afb27d33a9d03f627659e579e4a42c674ae63639f","df46fec10aac29672221c025f5ab08ad3512df1e1d57e32ee78986d1bbd10626"]:
        if tok not in ev: errs.append(f"evidence token {tok[:40]}")
    man=open(os.path.join(STEP,"logs/round1-artifact-manifest.log"),encoding="utf-8").read()
    for tok in ["round1/preserved/v1/compute.ll","round1/preserved/v2/compute.ll","sha256=1faa9d36","sha256=df46fec1"]:
        if tok not in man: errs.append(f"manifest token {tok}")
    if os.path.exists(OUT): errs.append("recheck receipt already exists (hold, do not overwrite)")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    scout104=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md",encoding="utf-8").read()
    scout105=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md",encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    files=dict(pins)
    files.update(HARD_PINS)
    # round-1 artifacts enumerated from disk at packaging time
    for sub in ["round1/preserved/v1","round1/preserved/v2","round1/work"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            rel=f"{sub}/{fn}"
            files[rel]=sha(os.path.join(STEP,rel))
    for fn in sorted(os.listdir(os.path.join(STEP,"logs"))):
        if fn.startswith("round1-bodyonly-"):
            files[f"logs/{fn}"]=sha(os.path.join(STEP,"logs",fn))
    for rel in ["evidence_round1_25.py","round1_status25.py","copy_checkpoint_round1_25.py","build_packet25.py","freeze_status25.py","copy_checkpoint_freeze25.py"]:
        files[rel]=sha(os.path.join(STEP,rel))
    parts=[]
    parts.append("# CHECK receipt — Step 25 RECHECK READY (evidence round 1 `step25-body-only-same-path`; round-1 pair attested by primary)\n")
    parts.append("READY for independent RECHECK by the same checker session named in the brief: the round-1 checkpoint pair below was attested by the primary (literal attestation supplied by driver, reproduced verbatim); packaging verified pair/original/frozen-candidate/round-1 pins before assembling this receipt (mismatch would hold packaging). Counters N=25/r=1/n=1/3 unchanged (evidence-only round 1 spent no attempt). Packaging only: candidate, status and counters unchanged, no new runs.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 25 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Original #104 (complete, unchanged verbatim: scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487)\n\n")
    parts.append(scout104.rstrip()+"\n")
    parts.append("\n## Original #105 (complete, unchanged verbatim: scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54)\n\n")
    parts.append(scout105.rstrip()+"\n")
    parts.append("\n## Prior CHECK r1 (complete, verbatim: check-report-step25-r1.md sha256 f456714d7d6309bf92f533441ecd3ae3c8d8491ba56789f48f89148cbe3d7b51)\n\n")
    parts.append(check_r1.rstrip()+"\n")
    parts.append("""
## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."
- First ready receipt (superseded by this recheck receipt, preserved unchanged): `check-receipt-step25-ready.md` sha256 `aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f`.
""")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 25 RECHECK (evidence round 1), READY. Intended checker: the same CHECK session {CHECKER} that issued r1 `not accepted` (inline above). Pending packet `check-packet-step25-pending-attestation.md` sha256 {PACKET_SHA} preserved unchanged; first ready receipt `check-receipt-step25-ready.md` sha256 aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f preserved unchanged.
- What changed since r1: NOTHING in the candidate. Evidence-only round 1 added proof artifacts under `round1/` + `logs/round1-*` + the evidence file; status bookkeeping recorded CHECK r1 and the round (counters N=25/r=1/n=1/3 unchanged, no attempt spent). Every frozen packet pin was parsed from the pending packet and re-verified against disk at packaging time (mismatch would have held); candidate pins are identical to the freeze (observation 9b0a40c0…c8ec0a26, compiler 55ad73d4…74106da).
- Criteria: judge `105-SRC-NATIVE-2` on the round-1 same-path proof below (that was the sole blocking `unverified` at r1; defect was not confirmed); `105-SRC-NATIVE-1`/`105-SRC-NATIVE-3` were `met` at r1 on the preserved original evidence (not rerun in round 1 — recheck decides reuse/sufficiency). PLAN/originals inline above; all other #105 requirements preserved, NOT a whole-goal CHECK.
- Round-1 proof (`step25-body-only-same-path`, evidence file `step25-body-only-same-path-round1.md` sha256 6c7dfc320f594e14f9447681ca64b55f0ebc50acfec7a5b359b4dd69c13cd604): isolated temporary area `round1/work/`; IDENTICAL input path `round1/work/compute.kolt`, output paths `compute.ll`/`compute.o`/`host.c`/`native-compute`, identical argv at every stage (`python3 .../compiler/kolt_native.py <in> <out.ll>`; `$OPT -disable-output -passes=verify <ll>`; `$LLC -mtriple=x86_64-pc-linux-gnu -filetype=obj -O0 <ll> -o <o>`; `$LLVM_NM <o>`; `/usr/bin/gcc -O2 -std=c11 -Wall -Wextra -Werror <host.c> <o> -o <exe>`; `<exe> 7 5` — argv strings verified byte-identical between variants from the saved logs), identical signature `fun compute(a: Int, b: Int): Int {{` and arguments `(7, 5)`. Between variants ONLY body lines 2-3 of that same temporary input file were edited in place; the host file was generated once from the v1 IR signature and reused unchanged for v2 (sha256 f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce before and after).
- Round-1 raw results: 12/12 runs exit 0; input diff is body-only (`a * 3 + b` / `return t - 7` → `a * 5 + b` / `return t + 11`; input sha256 c1d563af…ff223626 → 5561b818…a8a95, i.e. the frozen sample contents, now via ONE path); IR changed at the same work path (`mul i32 %a, 3` + `sub i32 %v2, 7` → `mul i32 %a, 5` + `add i32 %v2, 11`; preserved IR sha256 1faa9d36ecc7b024645e231afb27d33a9d03f627659e579e4a42c674ae63639f → df46fec10aac29672221c025f5ab08ad3512df1e1d57e32ee78986d1bbd10626); fresh native result at (7, 5): 19 → 51. Preserved per-variant snapshots `round1/preserved/v{{1,2}}/` (kolt/ll/o/host/native); manifest `logs/round1-artifact-manifest.log` sha256 5b073b4fb169091b4b9d66d8a6907319875bf12bb4caf28f1e44d0ff8aa5fab7.
- Identity binding: the round-1 runner re-verified frozen pins (candidate, first ready receipt, packet, IRs, samples, verify log) and the attested freeze pair `b9ab176a…43b7d32e` BEFORE the same-path runs and held on mismatch (none); packaging re-verified all packet pins + round-1 hard pins again. Candidate content is therefore the same frozen candidate judged at r1.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new runs/commit/remote/publication.
- Evidence root (Step 25): .pdca/issue-104-105/rv1/step25/.
- Counters/defects: N=25, r=1, n=1/3 unchanged (evidence-only round spent no attempt); defect history unchanged — r1 finding `105-SRC-NATIVE-2/body-only-same-path` recorded as unverified evidence gap, no product defect confirmed, no fix applied.
- Git policy: NO commit before independent recheck acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main.
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES} (DO/evidence writer; CHECK r1 author {CHECKER} distinct). Independence is the driver's to verify.
- Frozen candidate + round-1 pins (packet pins re-verified, round-1 artifacts pinned at packaging):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - step25-body-only-same-path-round1.md — round-1 proof (identity binding, same-path method, input/IR diffs, raw exits/results, preserved artifacts, limits).
  - logs/round1-bodyonly-{v1,v2}-{compile,opt-verify,llc,nm,link,native-7-5}.log — 12 runs argv/exits/raw outputs; argv byte-identical across variants.
  - round1/preserved/v{1,2}/{compute.kolt,compute.ll,compute.o,host.c,native-compute} + logs/round1-artifact-manifest.log — preserved snapshots and hashes.
  - check-report-step25-r1.md — prior CHECK r1 verdict (also inline above).
  - observation-step25.md, do-report-step25.md — original frozen candidate claims/evidence (105-SRC-NATIVE-1/3 met at r1; subset, IR, 13 native runs, 5 refusals, pinned LLVM 14 toolchain).
  - logs/verify-step25.log (128/128 PASS), logs/native-summary.log, logs/unsupported-summary.log, logs/compat-step25.log, logs/task-start-compat-step25.log, logs/artifact-manifest.log, logs/env-tool-identity.log — original run evidence.
  - ../logs/external-checkpoint-copy-round1-step25.log — cp/cmp exits 0, both sha256 e0ed1a85…daea4266f2917, sizes 984479/984479, HEAD/branch recorded; pair attested above (literal).
  - ../logs/external-checkpoint-copy-freeze-step25.log — original freeze pair b9ab176a…43b7d32e (superseded by the round-1 pair above for status identity; candidate pins unchanged).
- Limits (unchanged): isolated prototype subset only; Task/suspension/CLR interop, full Reader.ReadAsync() and all other #105 requirements unclaimed and preserved; round 1 reran only the bounded same-path action at (7, 5), no other checks.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text, "check.md incomplete"
    assert plan_text.rstrip() in text, "plan incomplete"
    assert ATTESTATION.rstrip() in text, "attestation missing"
    assert scout104.rstrip() in text and scout105.rstrip() in text, "scout incomplete"
    assert check_r1.rstrip() in text, "check r1 incomplete"
    for s in coder_secs: assert s.rstrip() in text, s.splitlines()[0]
    assert PAIR_SHA in text and CHECKER in text and "step25-body-only-same-path" in text and "19" in text and "51" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
