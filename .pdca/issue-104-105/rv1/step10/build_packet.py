#!/usr/bin/env python3
"""Assemble Step 10 CHECK packet from exact sources (no transcription):
complete pdca/references/check.md verbatim + pdca-coder sections named in
the Step 10 dispatch (verbatim heading-to-heading) + Cycle brief.
Output is PENDING primary attestation of the freeze checkpoint pair."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP10="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step10"
OUT=os.path.join(STEP10,"check-packet-step10-pending-attestation.md")
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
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
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"ERROR extracted {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    rel=["obj/suspend_read_104.o","obj/run-001/suspend_read_104.o","obj/run-002/suspend_read_104.o","observation-step10.md","do-report-step10.md","emit_object.py","verify_step10.py","probe_pre_object.py","collect_compat.py","collect_task_start_compat.py","open_status.py","logs/run-step10-run-001.log","logs/run-step10-run-002.log","logs/run-step10-run-003.log","logs/probe-pre-lowering-object.log","logs/verify-step10.log","logs/verify-step10-first-failed.log","logs/compat-step10.log","logs/task-start-compat-step10.log"]
    files={n:sha(os.path.join(STEP10,n)) for n in rel}
    parts=[]
    parts.append("# CHECK packet — Step 10 (PENDING primary attestation of freeze checkpoint pair; NOT a ready receipt)\n")
    parts.append("Status of this packet: candidate frozen by DO; dispatch to CHECK only after fresh primary attestation of the freeze checkpoint pair (source status sha256 == external copy sha256, cmp exit 0). Until then it is a candidate-bound packet, not a ready-for-CHECK receipt.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 10 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 10 candidate freeze (pending attestation; not ready).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 10): .pdca/issue-104-105/rv1/step10/
- Form/scope: pdca-incremental campaign issue-104-105, Step 10 only; overlay pdca-coder; ONE reproducible native relocatable object for x86_64-pc-linux-gnu emitted by the pinned LLVM 14 kit from the accepted Step 9 post-lowering module, with defined entry points and external dependencies distinguishable in the object itself. No libuv linkage, no coroutine execution, no new provisioning, no edits to the original generator/production/normal build. #105 not opened.
- Counters (from status; verify against it): Cycle N=10, Plan revision r=1, Attempt n=1/3, contract rv1. Step 9 closed N=9/r=1/n=1/3 (ACT completed, accepted, commit bea13d7e87eb610e4cdf2949517d09c17ffd1ab4); Steps 1–8 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 10 — none (the pre-lowering probe segfault is an exploratory probe outside the candidate, and the verifier's first 51/56 run failed on verifier-side bugs only; both preserved as records, no candidate defect was frozen during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 10 boundary PLAN `.pdca/issue-104-105/rv1/plan-step10-boundary.md` sha256 ae32c163a67ebca4fa0ba856a8fa7cfe175b3f2daf8fa3823d73a253e593ae9c (104-NATIVE-OBJ-1..3; derived from 104-ST2/104-H1/104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 9 @bea13d7e87eb610e4cdf2949517d09c17ffd1ab4 (`step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; accepted verdict `step9/check-report-step9-accepted.md` sha256 0da912d917178ec5fae99041488e4fa0d0e176b82b31b83d20e56f295f456fb2).
- Boundary checkpoint attested by primary: pair sha256 c394f790f26129e0223e3ef0506f98e1dc686de49048abef8a2a7b50467083d7 (cmp exit 0, 327759/327759; log `../logs/external-checkpoint-copy-boundary-step10.log`); supersedes a1d9bf90… pair. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools.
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
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48a54ddbffeinH6B1QvhWbLX9. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single module/target/toolchain (x86_64-pc-linux-gnu, LLVM 14.0.0, -O0/pic recipe); generated coroutine not executed, no linking with any adapter/libuv, no runtime resume/handoff-order evidence, no elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open; packet pending primary attestation (see header) — do not dispatch as ready until attested.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
