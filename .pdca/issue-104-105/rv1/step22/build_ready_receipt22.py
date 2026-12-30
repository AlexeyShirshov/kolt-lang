#!/usr/bin/env python3
"""Assemble Step 22 READY CHECK receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim +
pdca-coder sections verbatim + boundary PLAN verbatim + cycle brief.
Packaging only: verifies status pair hashes/sizes, plan hash, frozen
candidate pins, #62/original hashes and pending-packet end marker BEFORE
writing; holds on mismatch. Runs no product build/test and no
verify/compat rerun. Does not modify status/counters/product."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"
OUT=STEP+"/check-receipt-step22-ready.md"
HEAD="ee8e4481942447b6c81e24b2d42489c70ef87876"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step22-boundary.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="0d051f086873ab992bb995be7f1b1785e902d0c416d11369229a1b08b4bf15e0"
PAIR_SIZE=854910
SES="ses_d47cd6d4bffeOHvZNz1oTGDRJ9"
ATTESTATION="""PRIMARY ATTESTATION — step-22 freeze checkpoint pair (N=22/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0d051f086873ab992bb995be7f1b1785e902d0c416d11369229a1b08b4bf15e0 (identical on both copies, primary-computed)
- cmp exit 0; sizes 854910/854910; mtimes 2026-12-27 20:55:47 +0500 / 20:55:49 +0500.
- Git: ahead 3 (steps 19–21 local commits, not pushed); only status file modified-uncommitted; no step-22 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0d051f08…8b4bf15e0, superseding 1eb220af… pair.

Proceed with independent CHECK of the frozen step-22 candidate (synchronous IRBuilder integer kernel executed from a native host via C ABI; O0 and O2 each verified on 16 cases — returned state, buffer checksum and progress marks match the #62 reference computed from source files; timings stored as ns per batch without managed/native transition; GC benchmark NOT repeated; artifact checks 202/202 as reported). No commit before acceptance; no push/PR without fresh approval."""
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
 "check-packet-step22-pending-attestation.md":"b8bc7b517dd4e78062065d30aca64609bede71b158e17b9b7ae0c4f127e05b6f",
 "build_run22.py":"3ad811ee96b4db1967bcf149461d50bff1fa015a1492d40749e47b407fde8518",
 "verify_step22.py":"201a9036615ccf22a84bbfc38b49fd74c50ced5abd224eae570efc9d4451e62f",
 "collect_compat22.py":"4586aeeecdb72905176191303563df8907c61c0abe71c5a65934a691baf862ff",
 "open_status22.py":"c928092d7c9f4f242b07a9758573792e68e5d2e5060fb3df8a463f84ba0ba982",
 "freeze_status22.py":"4a5ed5305aefca9366d83de62983acfaf72b628a8fd4126befde991dfc88d25e",
 "copy_checkpoint_freeze22.py":"ed99ded6cff1a1122a3f93fb17f88078cceaa3a63bd0e8e589f2a8983a92cbc0",
 "build_packet22.py":"ed88a69154b15f09f6d58be2c5cfee747c6c8f2ce642cb46b99cf9d7801537e4",
 "logs/run-step22.log":"8f3563123f24657ec9ca6cdfd53391eaedba82885ddff19efc694efd46455fec",
 "logs/run-step22-first-failed.log":"6c5c22c26a568f06d66ad800ba247db3b06ec741113e36b65b23454d2e67a3c7",
 "logs/verify-step22.log":"add22ae0b0b6a504bbd0a4ff45a1ce39879dfb77ad866861f3f1c13001eb2bac",
 "logs/verify-o0.log":"bd08d6fa7cbba6400e226fca9cd99026e6a57edaa978b0a11db9989e41f3cfa8",
 "logs/verify-o2.log":"bd08d6fa7cbba6400e226fca9cd99026e6a57edaa978b0a11db9989e41f3cfa8",
 "logs/compat-step22.log":"a5637a0a62d0a92bb46b86e99dad67f416f8eb316b1f7aff11764730be00bb34",
 "logs/task-start-compat-step22.log":"f2b6a0c2d7247c9979cb64cc434fb4fe63046569e924ff2b8019be506e3c9ce1",
}
REFS={
 ".pdca/issue-62/rv1/gc/kernel.c":"66c775cc5b606c44f7e0f7371b8b213f208e6ae5ff9cdccedafe03607f43e224",
 ".pdca/issue-62/rv1/gc/Program.cs":"7fa0ae130b63b2c0c618f262202831bdd8a3bbabb51ed57d4d5de954936ece3f",
 ".pdca/issue-62/rv1/gc/report.md":"175f13a8e728d99536fb2ad2447916a1f857a7a284b430619b95d2f688309767",
 ".pdca/issue-104-105/rv1/check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 ".pdca/issue-104-105/rv1/scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 ".pdca/issue-104-105/rv1/scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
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
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXTERNAL)!=PAIR_SHA: errs.append(f"external sha {sha(EXTERNAL)}")
    if os.path.getsize(STATUS)!=PAIR_SIZE or os.path.getsize(EXTERNAL)!=PAIR_SIZE: errs.append("pair sizes")
    if sha(PLAN)!="6936d90d30e541f1e7141260e1b0f1f44f1591ad5724f353c54965f027eae7a5": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    for rel,h in REFS.items():
        p=os.path.join(WT,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"ref {rel}")
    pkt_lines=open(os.path.join(STEP,"check-packet-step22-pending-attestation.md")).read().splitlines()
    if not pkt_lines or pkt_lines[-1]!="<!-- end CHECK handoff -->": errs.append("pending packet end marker")
    freezelog=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step22.log"
    if sha(freezelog)!="14091ac4bc075eeb558233e3aa3837e0ed3e1dcfe04e1855db78d2629d637184": errs.append("freeze log sha")
    if PAIR_SHA not in open(freezelog).read(): errs.append("freeze log pair sha absent")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    coder=open(CODER).read()
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 22 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=22/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections (verbatim, exact headings)\n")
    for h in ["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase — DO and CHECK)","### Security boundaries"]:
        parts.append("\n"+section(coder,h))
    parts.append("\n## PLAN Step 22 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 22 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step22-pending-attestation.md` sha256 b8bc7b517dd4e78062065d30aca64609bede71b158e17b9b7ae0c4f127e05b6f preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here). #62 reference sources (exact refs, hashes verified at packaging): `.pdca/issue-62/rv1/gc/kernel.c` sha256 66c775cc5b606c44f7e0f7371b8b213f208e6ae5ff9cdccedafe03607f43e224, `.pdca/issue-62/rv1/gc/Program.cs` sha256 7fa0ae130b63b2c0c618f262202831bdd8a3bbabb51ed57d4d5de954936ece3f, `.pdca/issue-62/rv1/gc/report.md` sha256 175f13a8e728d99536fb2ad2447916a1f857a7a284b430619b95d2f688309767.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging dispatch; no new tests/commit/provisioning/remote/publication.
- Evidence root (Step 22): .pdca/issue-104-105/rv1/step22/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 22 only; overlay pdca-coder. ONE transition-free synchronous native baseline: LLVM IRBuilder integer kernel, ordinary-P/Invoke-suitable C ABI over preallocated unmanaged storage, native host only. No GC benchmark, no CLR/Kolt integration, no #105, no production/normal-build/existing-test edits, no provisioning. ABI GO/NO-GO conclusions (104-E5) stay outside this step.
- Criteria: 104-SYNC-NATIVE-1..3 in boundary PLAN inline above (from 104-N1/104-N2).
- DO claims to judge (all numbers source-derived, none guessed): (1) generated kernel — gen22.cpp IRBuilder only, exported `sync_kernel_batch(i32* i32 i32 i64*)` matching #62 C/DllImport shape, SysV register evidence in master objdump, storage contract and stamp positions in observation; objects define only `sync_kernel_batch` with `U stamp`. (2) equivalence — 16 cases × O0/O2 vs compiled unmodified #62 kernel.c `batch` plus independent pure-Python recomputation from kernel.c/Program.cs (4096 uint32, j+17, j=i&4095, recurrence, carried seeds, returned state + whole-buffer hash*31 checksum, stamp counts/sentinels/monotonicity); stamp values differ by run time, names differ, negative-n extra case stated. (3) timing — native call boundary only (external stamp, call, external stamp; internal progress stamps inside), warmup then reset x=1 chained measured batches, denominator = refchain-confirmed completed batches per invocation; pooled medians/means/sd/p99/min-max and ~50 ns n=0 harness floor (not subtracted) in observation; O0 = opt default<O0>+llc -O0, O2 = opt default<O2>+llc -O2, host g++ -O2 constant; no equivalence claimed to #62 P/Invoke/GC timing; no speedup threshold.
- Environment: pinned user-local LLVM 14 (1:14.0.0-1ubuntu1.1) absolute paths, LD_LIBRARY_PATH for extracted tools / baked rpath for generator binary recorded in master log; no sudo/provisioning/downloads; Context7 /llvm/llvm-project v14 consulted before API use.
- Counters: Cycle N=22, Plan revision r=1, Attempt n=1/3, contract rv1. Step 21 closed N=21/r=1/n=1/3 @ee8e4481942447b6c81e24b2d42489c70ef87876 preserved; Steps 1-21 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: Step 22 candidate — none (no prior CHECK/fix/recurrence in this step; first-attempt runner link failure preserved in evidence, not a CHECK defect key). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 22):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step22.log — master argv/exit log (llvm-config/opt/llc versions, gen build+run, kernel_ref gcc build, opt/verify/llc/nm/objdump/readobj per variant, host builds, verify/refchain/timing invocations) RESULT=PASS exit 0; logs/run-step22-first-failed.log — preserved first attempt (timing-host link exit 1, runner FileNotFound exit 1) before same-attempt fix.
  - logs/verify-o0.log, logs/verify-o2.log — 16 CASE lines each vs #62 batch (returned state, buffer checksum, stamp slots/sentinels/monotonicity; values are CLOCK_MONOTONIC of that run).
  - logs/refchain-n{0,256,4096,65536,1048576}.log — #62 C reference final states for timed chains (source-derived checksums, never guessed).
  - logs/timing-{o0,o2}-run{001,002,003}-n{0,256,4096,65536,1048576}.log — raw per-batch ns lines, 30 invocations.
  - logs/verify-step22.log — 202/202 PASS recomputation/statistics from raw logs (exit 0).
  - logs/compat-step22.log — backward-compatible vs HEAD: PASS exit 0, only status modified vs HEAD.
  - logs/task-start-compat-step22.log — cumulative from a35bd10c25993937e578e981adc92c2c908fc7a4: PASS exit 0; 21 commits, 891 tracked paths .pdca-only.
  - ../logs/external-checkpoint-copy-freeze-step22.log — cp/cmp exits 0, both sha256 0d051f08…8b4bf15e0, sizes 854910/854910, HEAD/branch recorded; pair attested above (literal).
  - observation-step22.md / do-report-step22.md — binding, ABI/storage contract, equivalence, timing table and limits, failed runs.
- Known limits: timings bound to pinned LLVM 14 objects/host, stated sizes and this host/run conditions; ~50 ns n=0 harness floor not subtracted; stamp values are run timestamps (positions/counts compared, values not); O0/O2 host constant g++ -O2; no #62 transition/GC timing equivalence; ABI GO/NO-GO and integration conclusions remain #104 remainder; #105 not opened.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION.rstrip() in text
    assert PAIR_SHA in text
    for h in ["## Existing-test compatibility","Code evidence requirements","Semantic probes","Coverage evidence lifecycle","Build and test command forms","Test run safety","Security boundaries"]:
        assert h in text, h
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
