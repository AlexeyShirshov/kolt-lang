#!/usr/bin/env python3
"""Assemble Step 10 READY CHECK receipt from exact sources (no transcription
of contracts). Verifies attested freeze pair, frozen PLAN, exact originals
and frozen candidate hashes before writing; on any mismatch exits 1 writing
nothing (hold). Status/candidate read-only; no tests run here.
Includes complete check.md verbatim + pdca-coder sections for Step 10
verbatim + frozen-plan/original refs + source-bound LLVM object evidence +
literal PRIMARY ATTESTATION supplied by the driver."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP10=os.path.join(RV1,"step10")
OUT=os.path.join(STEP10,"check-receipt-step10-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_PAIR_SHA256="0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86"
PLAN_SHA256="ae32c163a67ebca4fa0ba856a8fa7cfe175b3f2daf8fa3823d73a253e593ae9c"
EXPECTED={
 "obj/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
 "obj/run-001/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
 "obj/run-002/suspend_read_104.o":"c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9",
 "observation-step10.md":"4cc3217151e279d5c1692a5fc73a711341f474d2cee28a8cc1cc35c841aa294b",
 "do-report-step10.md":"942a12c8f24db8667388f8b93d2040e9151102065ac8ad39922e6a6134731934",
 "check-packet-step10-pending-attestation.md":"33ee15b0cb9879391a4505b7ed9fcbc14534531c03cedfc95540597d0f150b8f",
 "logs/run-step10-run-001.log":"c945a72f02530c902b5ef9566ab0311025dbc0c4f281541d7371a229ef3fc90c",
 "logs/run-step10-run-002.log":"cf36e23694c46d42b6f2a3a3f0566e27d677c0f406bcdc046502c09ac94872ce",
 "logs/run-step10-run-003.log":"fe9a9fe84d3a6cd0bc81d1d1cf5258f2779100c9bb78260b596118a2bb2810fc",
 "logs/probe-pre-lowering-object.log":"5b8e70791d0e5382e530be0419af87f82464695607833cf4d72ac9e7b0428c8a",
 "logs/verify-step10.log":"b713cfa39059acc1bf29405c2b95ca53bb0b6b1f93df4564c06c8338e07e0861",
 "logs/compat-step10.log":"39347d678d18cf3e95e4d06ff58f29039266fb7871b6ad13f1d02ecfd578a0c9",
 "logs/task-start-compat-step10.log":"19fe28f3146b0f648c6c6e1eb5997fa7bc9bfc8fec23b05521e10391ba7f7b8c",
}
EXPECTED_RV1={
 "check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 "scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 "scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
 "step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
 "step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df",
 "step9/check-report-step9-accepted.md":"0da912d917178ec5fae99041488e4fa0d0e176b82b31b83d20e56f295f456fb2",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-10 freeze checkpoint pair (N=10/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step10.log`)
- cmp exit 0; sizes 343761/343761; mtimes 2026-12-27 16:58:50 +0500 / 16:58:54 +0500.
- Git: ahead 1 (step-9 local commit bea13d7e8, not pushed); only status file modified-uncommitted; no step-10 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0a5f8bcd…89e6fa86, superseding c394f790… pair.

Proceed with independent CHECK of the frozen step-10 candidate (LLVM 14 relocatable x86-64 object from accepted lowered IR, 3624 bytes, byte-identical across 3 runs, coroutine machine code present, 9 external dependencies recorded, artifact checks 56/56 as reported; linking and execution NOT performed — out of step scope). No commit before acceptance; no push/PR without fresh approval."""
def extract(text):
    lines=text.splitlines(keepends=True); starts=[]
    for i,l in enumerate(lines):
        for h in HEADINGS:
            if l.startswith(h): starts.append(i)
    out=[]
    for s in starts:
        e=len(lines)
        for j in range(s+1,len(lines)):
            if lines[j].startswith("## ") or lines[j].startswith("### "): e=j; break
        out.append("".join(lines[s:e]).rstrip()+"\n")
    return out
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    if sha(STATUS)!=ATTESTED_PAIR_SHA256 or sha(EXTERNAL)!=ATTESTED_PAIR_SHA256:
        print("HOLD: checkpoint pair does not match attested sha256",file=sys.stderr); return 1
    if sha(os.path.join(RV1,"plan-step10-boundary.md"))!=PLAN_SHA256:
        print("HOLD: frozen plan sha256 mismatch",file=sys.stderr); return 1
    for rel,want in EXPECTED.items():
        got=sha(os.path.join(STEP10,rel))
        if got!=want:
            print(f"HOLD: frozen candidate hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    for rel,want in EXPECTED_RV1.items():
        got=sha(os.path.join(RV1,rel))
        if got!=want:
            print(f"HOLD: exact original/basis hash mismatch {rel}: got {got} want {want}",file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD: extracted {len(sections)}/{len(HEADINGS)} sections",file=sys.stderr); return 1
    rel=["obj/suspend_read_104.o","obj/run-001/suspend_read_104.o","obj/run-002/suspend_read_104.o","observation-step10.md","do-report-step10.md","check-packet-step10-pending-attestation.md","emit_object.py","verify_step10.py","probe_pre_object.py","collect_compat.py","collect_task_start_compat.py","open_status.py","freeze_status.py","build_packet.py","build_ready_receipt.py","copy_checkpoint.py","logs/run-step10-run-001.log","logs/run-step10-run-002.log","logs/run-step10-run-003.log","logs/probe-pre-lowering-object.log","logs/verify-step10.log","logs/verify-step10-first-failed.log","logs/compat-step10.log","logs/task-start-compat-step10.log"]
    files={n:sha(os.path.join(STEP10,n)) for n in rel}
    parts=[]
    parts.append("# CHECK receipt — Step 10 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 10 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 10 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86, attested freeze pair)
- Evidence root (Step 10): .pdca/issue-104-105/rv1/step10/
- Form/scope: pdca-incremental campaign issue-104-105, Step 10 only; overlay pdca-coder; ONE reproducible native relocatable object for x86_64-pc-linux-gnu emitted by the pinned LLVM 14 kit from the accepted Step 9 post-lowering module, with defined entry points and external dependencies distinguishable in the object itself. No libuv linkage, no coroutine execution, no new provisioning, no edits to the original generator/production/normal build. #105 not opened.
- Counters (from status; verify against it): Cycle N=10, Plan revision r=1, Attempt n=1/3, contract rv1. Step 9 closed N=9/r=1/n=1/3 (ACT completed, accepted, commit bea13d7e87eb610e4cdf2949517d09c17ffd1ab4); Steps 1–8 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 10 — none (the pre-lowering probe segfault is an exploratory probe outside the candidate, and the verifier's first 51/56 run failed on verifier-side bugs only; both preserved as records, no candidate defect was frozen during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 10 boundary PLAN `.pdca/issue-104-105/rv1/plan-step10-boundary.md` sha256 ae32c163a67ebca4fa0ba856a8fa7cfe175b3f2daf8fa3823d73a253e593ae9c (104-NATIVE-OBJ-1..3; derived from 104-ST2/104-H1/104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 9 @bea13d7e87eb610e4cdf2949517d09c17ffd1ab4 (`step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; accepted verdict `step9/check-report-step9-accepted.md` sha256 0da912d917178ec5fae99041488e4fa0d0e176b82b31b83d20e56f295f456fb2).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 c394f790f26129e0223e3ef0506f98e1dc686de49048abef8a2a7b50467083d7 (cmp exit 0, 327759/327759; log `../logs/external-checkpoint-copy-boundary-step10.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools.
- Frozen candidate (Step 10, source-bound; the object is the small preserved artifact, per-run objects are reproducible runner output):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step10-run-001.log / -002.log / -003.log — three independent emissions with the pinned kit (absolute llc path, `-mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`, recorded LD_LIBRARY_PATH): llc exit 0, RESULT=PASS each; candidate object sha256 c1f72e3d…a39d9 (3624 bytes) identical in all three (cmp exits 0/0 recorded in observation); full llvm-nm/readobj/objdump outputs per run.
  - obj/suspend_read_104.o — ELF64 LE relocatable, EM_X86_64, no program headers; `.text` 1047 bytes; `.data.rel.ro` 24 bytes holding the 3-pointer resumers table with R_X86_64_64 relocations to the outlined bodies.
  - Defined symbols (llvm-nm): global T `suspend_read` (0x0/199), `adapter_coro_done` (0xd0/10), `adapter_resume_or_destroy` (0xe0/39) — exactly the non-internal defines of the accepted post IR; local t `suspend_read.resume` (0x120/227), `.destroy` (0x210/262), `.cleanup` (0x320/247) — exactly its internal defines.
  - Undefined symbols (llvm-nm -u) — exactly 9: `malloc`, `free`, `adapter_submit_read`, `adapter_cleanup_request_once`, `adapter_publish_submit_rejected`, `adapter_outcome_tag`, `adapter_outcome_count`, `adapter_copied_first_byte`, `adapter_store_result_valid`; all 23 .rela.text entries are R_X86_64_PLT32 with exactly these targets. No `uv_*` symbol is present; the seven adapter_* externals have no bodies in the object and are not presented as implemented operations.
  - Disassembly anchors (llvm-objdump -d in run logs): ramp `movl $40` before the malloc PLT32 call and frame-slot stores at offsets 0/8/24/16/32/36; `adapter_coro_done` lowered to load+test+set null-check; `adapter_resume_or_destroy` via `callq *(%rax)` / `callq *8(%rax)`; resume reloads seed from slot 32(%rax) and `addl $41` before outcome validation calls. observation-step10.md maps each anchor to post-IR lines.
  - logs/probe-pre-lowering-object.log — same llc recipe on the accepted PRE-lowering IR: exit -11 (SIGSEGV in X86 DAG->DAG on @suspend_read), no object produced (probe_object_exists=False); distinguishes the post-lowering input from pre/renamed/smoke inputs. Exploratory probe outside the candidate.
  - logs/verify-step10.log — 56/56 candidate-bound assertions PASS (exit 0): input/gen hashes, independent ELF header/section parse of the object bytes, IR↔object defined/undefined symbol-set equality, relocation targets and resumers addresses vs nm, disassembly anchors, run/probe bindings. First failed verifier run (51/56, verifier-side bugs) preserved in logs/verify-step10-first-failed.log.
  - logs/compat-step10.log — backward-compatible vs HEAD bea13d7e8…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 9 product files) empty.
  - logs/task-start-compat-step10.log — cumulative from a35bd10c…: exit 0 PASS; 9 commits (Steps 1–9); 367 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step10 inputs 14 at recording.
  - Versions/target in run logs: llvm-config 14.0.0, llc "Ubuntu LLVM version 14.0.0" (pinned package 1:14.0.0-1ubuntu1.1 per primary log), uname -m x86_64, emission target x86_64-pc-linux-gnu; selection per formal run = 1 llc emission + 9 kit inspections of the actual object (no stale object, no zero-selection).
- DO method notes: emission by the extracted kit `llc` directly on the accepted post-lowering IR file (no generator rerun, no IR edit); `-O0` and `-relocation-model=pic` are the recorded recipe choices of this step (identical argv in all three runs). Context7 (/llvm/llvm-project, version 14) supplied llc/llvm-nm/llvm-readobj usage before first use; all flags confirmed by pinned-kit exit 0. Unresolved externals are expected in a relocatable object and are the explicit link-time remainder, not a defect.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48a54ddbffeinH6B1QvhWbLX9. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single module/target/toolchain (x86_64-pc-linux-gnu, LLVM 14.0.0, -O0/pic recipe); generated coroutine not executed, no linking with any adapter/libuv, no runtime resume/handoff-order evidence, no elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

""")
    parts.append(ATTESTATION+"\n")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
