#!/usr/bin/env python3
"""Assemble Step 18 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + applicable pdca-coder sections verbatim +
boundary PLAN verbatim + cycle brief. NOT a ready receipt: no primary
freeze attestation yet (status freeze + external copy happen after).
Verifies frozen candidate pins BEFORE writing; holds on mismatch.
End marker is the last line."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
OUT=STEP+"/check-packet-step18-pending-attestation.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
HEAD="89882b0c507611050b570f3dcdaafe3db48c3c90"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step18-boundary.md"
SES="ses_d481fa8eeffecjHp6uiqWj3o46"
PINS={
 "src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
 "run_timing.py":"723ca54f29ab133dbd305f984b6c31a97d4d8bd5ccc9a11b2519927c70dd9068",
 "verify_step18.py":"4028af7042832327152e1d512f877f21b927ef8408e305c87c206f441b9b67cc",
 "probe_wrongseed.py":"bfacfcd5296bf171354ef2fa46ec2483c471b3e0211d45849ed266aaa5fe0cb9",
 "collect_compat18.py":"5632a07cf6e8f570a7f97cabf7829e82655c2e93ddd8681ef52aa7fc6e4ca9b9",
 "observation-step18.md":"aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8",
 "do-report-step18.md":"a3f7793696ae51e4f429a1898f76d77dab2cabad27268eaf7909da20f96a29a5",
 "build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 "build/run-001/o2.ll":"6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b",
 "build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 "build/run-001/o2.o":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925",
 "build/run-001/host-o0":"f654e9da2007e0fc8e9de0bfbdef1b8cdccff043dfe0fb94ab5833ebdb72d23f",
 "build/run-001/host-o2":"f36ebd965a6e83378fc5cc1bd0cb9f2346a795901c5610922ea1c34eab1e9380",
 "logs/run-step18-run-001.log":"862da960eb8d7a77bafcf89ec646cd25c4be6b6c72571b7f398382b78ecd8dd8",
 "logs/run-step18-run-002.log":"1fc24d096202aea29d3900351bb0e03d933ed367d51cde79d92c08d93aaa0b91",
 "logs/run-step18-run-003.log":"84e106984f53aac76d6e83f2b2eeb493cc019c70d6d734002eb4de14ccd3a73b",
 "logs/verify-step18.log":"0489d99488f2b0359b1b89ce7c7ad938723fc68b10aaedebea6f77431a55e410",
 "logs/verify-step18-first-failed.log":"bd32d1c34b6f476fa0d2a9cac6736e5adac5b4862538b47643f5844105532d22",
 "logs/probe-wrongseed-step18.log":"3b8e56b2b8d3a6aee45ab696b0446d8f59c2a1b6b86e2fc16acec1b1b767ddc0",
 "logs/compat-step18.log":"3fea30f068580538045b18ce75e9266917a41f68ff581fbdb3014c9d264a5b4e",
 "logs/task-start-compat-step18.log":"ad9ab2c9bf85e93a9cfb78ec8ad7ab95decf940c1410633139434a17ee1486fe",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract_coder(text):
    lines=text.splitlines(keepends=True); starts=[]
    for i,l in enumerate(lines):
        for h in HEADINGS:
            if l.startswith(h): starts.append((h,i))
    out=[]
    for h,s in starts:
        e=len(lines)
        for j in range(s+1,len(lines)):
            if lines[j].startswith("## ") or lines[j].startswith("### "): e=j; break
        out.append((h,"".join(lines[s:e]).rstrip()+"\n"))
    return out
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel} {sha(p) if os.path.exists(p) else 'MISSING'}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract_coder(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD coder sections {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK packet — Step 18 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections applicable to Step 18 (verbatim)\n")
    for h,s in sections: parts.append("\n"+s)
    parts.append("\n## PLAN Step 18 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append("""mode: candidate

- Packet kind: Step 18 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 89882b0c507611050b570f3dcdaafe3db48c3c90.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 18): .pdca/issue-104-105/rv1/step18/.
- Counters (from status): N=18, r=1, n=1/3; contract rv1. Step 17 closed N=17/r=1/n=2/3 @89882b0c5 preserved. Defect history: none for Step 18 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 18 only, overlay pdca-coder. ONE comparable suspend/resume timing series on the same eight generated matrix variants with controlled completion after acknowledgement instead of file I/O. Native stack, total read costs and #105 out of scope.
- Treatment (exact): common input accepted Step17 post-lowering sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; O0=`opt -passes=default<O0>`+`llc -O0`, O2=`opt -passes=default<O2>`+`llc -O2` (pic x86_64-pc-linux-gnu), pinned LLVM14 absolute paths with LD_LIBRARY_PATH caveat for extracted tools; objects/IR byte-identical to Step17 canonical (pins below). Host identical g++ -O2 both variants, linked WITHOUT -luv/--wrap; seed=63 warmup=500 measured=2000; cell order O0(direct/small,direct/large,indirect/small,indirect/large) then O2 same; sequential processes.
- Hook: adapter_submit_read returns 0 source=HOOK, never calls uv_fs_read; no file in argv; executable/object undefined symbols contain no uv_*; LIBUV_CALLED_TOTAL=0/READ_CALLBACK_TOTAL=0 asserted per cell. Publish happens AFTER pending acknowledgement (yield_confirmed), writes tag=1 count=15 first='h' payload `hook-step18-ok\\n` into the operation record.
- Intervals: entry_ns t0(before entry call)->t1(after suspended return); resume_ns t2(before adapter_resume_or_destroy(handle,false))->t3(after continuation return); pair_ns=entry+resume ns per confirmed pair. gap_ns=t2-t1 (ack/publish prep) excluded; destroy separately timed after t3, excluded; printf TIMING between iterations excluded. Inclusions per interval are enumerated in observation-step18.md and run logs (dispatch, malloc, adapter calls/getters, validation, timestamp capture). Result is not time of one instruction.
- Indirect ENTRY proof: call_entry_indirect machine code `callq *%rax` at O0/O2 (objdump in logs), runtime selected_fn_ptr equals chosen ramp ptr in every TIMING line; resume dispatch via frame table is a separate path inside resume_ns only.
- Criteria sources: boundary PLAN inline above (104-ISO-TIME-1..3; from 104-O2). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d481fa8eeffecjHp6uiqWj3o46. Independence is driver's to verify.
- Known limits (DO claims, CORRECTED n=2, re-verified n=3 per 104-ISO-TIME-3/report-vs-run-logs): timer floor ~21 ns min / calibration median 22-32 ns, observed quantum ~11 ns (limits single-interval resolution only); observed direct-vs-indirect pair-median differences 0-66 ns (2 of 12 p10-p90 intervals disjoint) and O0-vs-O2 differences 0-55 ns with O0>=O2 in all 12 comparisons (2 of 12 disjoint) are reported DESCRIPTIVELY with NO causal attribution to entry mode or optimization level — cell order was fixed and exact in every series (direct/small -> direct/large -> indirect/small -> indirect/large within each variant, O0 processes before O2; comparable direct/indirect processes are never adjacent — another process always intervenes) and whole-process shifts of unexplained cause are preserved in evidence (incl. run-003 O0/direct/large pair median 152 ns, not excluded); native stack/total read costs/#105 not claimed. (This builder alignment applies to future recheck packets; the n=1 pending packet/ready receipt are preserved unchanged.)
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - logs/run-step18-run-001/002/003.log — 190/190 PASS each (opt/llc/objdump/nm exits, host builds, 8 cells exit 0, raw TIMING lines + recomputed stats/sums; denominators 2000 confirmed pairs/cell).
  - logs/verify-step18.log — 278/278 PASS independent recomputation from raw TIMING lines + objdump/nm re-reads (no timing reruns). logs/verify-step18-first-failed.log — verifier's own first 277/278 (probe-log text check bug), candidate unchanged.
  - logs/probe-wrongseed-step18.log — 15/15 expected-negative (generated result_valid=false, exit 1, zero confirmed pairs).
  - logs/compat-step18.log, logs/task-start-compat-step18.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (17 commits, 709 paths .pdca-only).
  - observation-step18.md / do-report-step18.md — boundary definitions, inclusions, tables, limits, reproduction.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for h,s in sections: assert s.rstrip() in text, h
    for n,d in files.items(): assert d in text, n
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} sections={len(sections)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
