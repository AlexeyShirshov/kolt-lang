#!/usr/bin/env python3
"""Assemble Step 22 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + pdca-coder sections verbatim + boundary PLAN
verbatim + cycle brief. NOT a ready receipt: freeze status write and
external checkpoint copy happen after this packet in the same DO dispatch;
primary attestation of the pair is required before any ready receipt.
Verifies frozen candidate pins BEFORE writing; holds on mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"
OUT=STEP+"/check-packet-step22-pending-attestation.md"
HEAD="ee8e4481942447b6c81e24b2d42489c70ef87876"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step22-boundary.md"
SES="ses_d47cd6d4bffeOHvZNz1oTGDRJ9"
PINS={
 "src/gen22.cpp":"2c05f3bdfbce2e4f4cb380a08de19c9f00409d640bc06a319937e262c06d06c6",
 "src/host22.cpp":"2500611c1dbf2a281a7723b46a73fcb6991c0919f61687ab0638726be2ed88ce",
 "ir/sync_kernel.ll":"552105a9c88af6183a96dbe24fad9fbb5453d2eb69f468d6a3fc271943e5a3b0",
 "build/o0.ll":"938e866055bfed80ac210467da34bfda730f0f28d14ce46f28bcd0f60d565ef0",
 "build/o0.o":"b1b7defae9af339ac75a188e043a1dcfd70ad310000d9689e16b42dc299de644",
 "build/o2.ll":"7276def7b3aba31220341322e66a918d92f8a5aa715ee36b05817e92bd8066c6",
 "build/o2.o":"66debef684559f11ad8ad32516543a23d4019b68019debeeaaf00fabef41bfdc",
 "build/kernel_ref.o":"9d909fdfbcb60e657bf6b0d451af7c697d1329e6fc771e6053b1bdcefae75200",
 "observation-step22.md":"f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873",
 "do-report-step22.md":"4d4aa81eed1018bc396a3f9cc48ea69045d954f96c871ae8e1a51e3415511460",
 "build_run22.py":"3ad811ee96b4db1967bcf149461d50bff1fa015a1492d40749e47b407fde8518",
 "verify_step22.py":"201a9036615ccf22a84bbfc38b49fd74c50ced5abd224eae570efc9d4451e62f",
 "collect_compat22.py":"4586aeeecdb72905176191303563df8907c61c0abe71c5a65934a691baf862ff",
 "open_status22.py":"c928092d7c9f4f242b07a9758573792e68e5d2e5060fb3df8a463f84ba0ba982",
 "logs/run-step22.log":"8f3563123f24657ec9ca6cdfd53391eaedba82885ddff19efc694efd46455fec",
 "logs/run-step22-first-failed.log":"6c5c22c26a568f06d66ad800ba247db3b06ec741113e36b65b23454d2e67a3c7",
 "logs/verify-step22.log":"add22ae0b0b6a504bbd0a4ff45a1ce39879dfb77ad866861f3f1c13001eb2bac",
 "logs/verify-o0.log":"bd08d6fa7cbba6400e226fca9cd99026e6a57edaa978b0a11db9989e41f3cfa8",
 "logs/verify-o2.log":"bd08d6fa7cbba6400e226fca9cd99026e6a57edaa978b0a11db9989e41f3cfa8",
 "logs/compat-step22.log":"a5637a0a62d0a92bb46b86e99dad67f416f8eb316b1f7aff11764730be00bb34",
 "logs/task-start-compat-step22.log":"f2b6a0c2d7247c9979cb64cc434fb4fe63046569e924ff2b8019be506e3c9ce1",
}
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def section(text, heading):
    lines=text.splitlines(True)
    start=None; level=None
    title=heading.lstrip("#").strip()
    for i,l in enumerate(lines):
        s=l.rstrip("\n")
        if s.startswith("#") and s.lstrip("#").strip()==title:
            start=i; level=len(s)-len(s.lstrip("#")); break
    if start is None: raise SystemExit(f"section not found: {heading}")
    end=len(lines)
    for j in range(start+1,len(lines)):
        l=lines[j]
        if l.startswith("#"):
            lv=len(l)-len(l.lstrip("#"))
            if lv<=level and l[lv:lv+1]==" ":
                end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="6936d90d30e541f1e7141260e1b0f1f44f1591ad5724f353c54965f027eae7a5": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    coder=open(CODER).read()
    plan_text=open(PLAN).read()
    parts=[]
    parts.append("# CHECK packet — Step 22 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections (verbatim, exact headings)\n")
    for h in ["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase — DO and CHECK)","### Security boundaries"]:
        parts.append("\n"+section(coder,h))
    parts.append("\n## PLAN Step 22 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 22 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 22): .pdca/issue-104-105/rv1/step22/.
- Counters (from status): N=22, r=1, n=1/3; contract rv1. Step 21 closed N=21/r=1/n=1/3 @ee8e44819 preserved. Defect history: none for Step 22 (no prior CHECK/fix/recurrence); first-attempt runner link failure preserved in evidence (not a CHECK defect key).
- Form/scope: pdca-incremental campaign, Step 22 only, overlay pdca-coder. ONE transition-free synchronous native baseline: LLVM IRBuilder integer kernel, ordinary-P/Invoke-suitable C ABI over preallocated unmanaged storage, native host only. No GC benchmark, no CLR/Kolt integration, no #105, no production/normal-build/existing-test edits, no provisioning. ABI GO/NO-GO conclusions (104-E5) stay outside this step.
- Criteria: 104-SYNC-NATIVE-1..3 in boundary PLAN inline above (from 104-N1/104-N2).
- DO claims to judge (all numbers source-derived, none guessed): (1) generated kernel — gen22.cpp IRBuilder only, exported `sync_kernel_batch(i32* i32 i32 i64*)` matching #62 C/DllImport shape, SysV register evidence in master objdump, storage contract and stamp positions in observation; objects define only `sync_kernel_batch` with `U stamp`. (2) equivalence — 16 cases × O0/O2 vs compiled unmodified #62 kernel.c `batch` plus independent pure-Python recomputation from kernel.c/Program.cs (4096 uint32, j+17, j=i&4095, recurrence, carried seeds, returned state + whole-buffer hash*31 checksum, stamp counts/sentinels/monotonicity); stamp values differ by run time, names differ, negative-n extra case stated. (3) timing — native call boundary only (external stamp, call, external stamp; internal progress stamps inside), warmup then reset x=1 chained measured batches, denominator = refchain-confirmed completed batches per invocation; pooled medians/means/sd/p99/min-max and ~50 ns n=0 harness floor (not subtracted) in observation; O0 = opt default<O0>+llc -O0, O2 = opt default<O2>+llc -O2, host g++ -O2 constant; no equivalence claimed to #62 P/Invoke/GC timing; no speedup threshold.
- Environment: pinned user-local LLVM 14 (1:14.0.0-1ubuntu1.1) absolute paths, LD_LIBRARY_PATH for extracted tools / baked rpath for generator binary recorded in master log; no sudo/provisioning/downloads; Context7 /llvm/llvm-project v14 consulted before API use.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,h in PINS.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - logs/run-step22.log — master argv/exit log (llvm-config/opt/llc versions, gen build+run, kernel_ref gcc build, opt/verify/llc/nm/objdump/readobj per variant, host builds, verify/refchain/timing invocations) RESULT=PASS; logs/run-step22-first-failed.log — preserved first attempt (timing-host link exit 1, runner FileNotFound exit 1) before same-attempt fix.
  - logs/verify-o0.log, logs/verify-o2.log — 16 CASE lines each vs #62 batch.
  - logs/refchain-n{0,256,4096,65536,1048576}.log — #62 C reference final states for timed chains.
  - logs/timing-{o0,o2}-run{001,002,003}-n{0,256,4096,65536,1048576}.log — raw per-batch ns lines (30 invocations).
  - logs/verify-step22.log — 202/202 PASS recomputation/statistics from raw logs.
  - logs/compat-step22.log, logs/task-start-compat-step22.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (21 commits, 891 tracked paths .pdca-only).
  - observation-step22.md / do-report-step22.md — binding, ABI/storage contract, equivalence, timing table and limits, failed runs.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed rerun must preserve exact argv/exits and be recorded as a new run under this evidence root, candidate unchanged unless CHECK routes a defect to DO.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    open(OUT,"w").write("".join(parts))
    print(f"packet={OUT} sha256={sha(OUT)} size={os.path.getsize(OUT)}")
    # read-back checks
    txt=open(OUT).read()
    assert txt.rstrip().endswith("<!-- end CHECK handoff -->")
    assert "## Existing-test compatibility" in txt and "## Security boundaries" in txt
    assert "mode: candidate" in txt
    print("readback OK end-marker last, sections present")
    return 0
if __name__=="__main__": sys.exit(main())
