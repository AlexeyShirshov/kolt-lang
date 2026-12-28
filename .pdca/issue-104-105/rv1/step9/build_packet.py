#!/usr/bin/env python3
"""Assemble Step 9 CHECK packet from exact sources (no transcription):
complete pdca/references/check.md verbatim + pdca-coder sections named in
the Step 9 dispatch (verbatim heading-to-heading) + Cycle brief.
Output is PENDING primary attestation of the freeze checkpoint pair."""
import hashlib, os, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP9="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step9"
OUT=os.path.join(STEP9,"check-packet-step9-pending-attestation.md")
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
    rel=["src/gen.cpp","ir/pre-lowering.ll","ir/post-lowering.ll","observation-step9.md","do-report-step9.md","run_gen.py","verify_step9.py","collect_compat.py","collect_task_start_compat.py","probe_opt.py","open_status.py","logs/run-step9-run-001.log","logs/run-step9-run-002.log","logs/run-step9-run-003.log","logs/run-step9-run-004.log","logs/run-step9-run-005.log","logs/run-step9-run-006.log","logs/probe-v1plain.log","logs/probe-v2.log","logs/probe-optverify-pre.log","logs/probe-optverify-post.log","logs/verify-step9.log","logs/verify-step9-first-failed.log","logs/compat-step9.log","logs/task-start-compat-step9.log"]
    files={n:sha(os.path.join(STEP9,n)) for n in rel}
    parts=[]
    parts.append("# CHECK packet — Step 9 (PENDING primary attestation of freeze checkpoint pair; NOT a ready receipt)\n")
    parts.append("Status of this packet: candidate frozen by DO; dispatch to CHECK only after fresh primary attestation of the freeze checkpoint pair (source status sha256 == external copy sha256, cmp exit 0). Until then it is a candidate-bound packet, not a ready-for-CHECK receipt.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 9 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 9 candidate freeze (pending attestation; not ready).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 9): .pdca/issue-104-105/rv1/step9/
- Form/scope: pdca-incremental campaign issue-104-105, Step 9 only; overlay pdca-coder; ONE standalone C++20 IRBuilder generator for minimal suspend-read #104 emitting a verifier-accepted module with actual IR before/after coroutine lowering (switched-resume ABI; value computed before suspension used after resumption). No C++ co_await, no Clang IR input, no hand-written state machine; no native object, libuv linkage or coroutine execution yet; no production/normal-build changes, no new provisioning. #105 not opened.
- Counters (from status; verify against it): Cycle N=9, Plan revision r=1, Attempt n=1/3, contract rv1. Step 8 closed N=8/r=1/n=1/3 (ACT completed, accepted, commit 23aae832347dfe257dc92bf3c0d0e12037a05f44); Steps 1–7 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 9 — none (pre-freeze build/run failures 001–004 are preserved run records, not confirmed candidate defects; candidate was not frozen during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 9 boundary PLAN `.pdca/issue-104-105/rv1/plan-step9-boundary.md` sha256 fc1994ad1c7b232b2bfd3de95ac7f102e64347c3a8beddc1a3bf95ef7199be96 (104-LLVM-IR-1..3; derived from 104-ST1..3/104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 6 ownership model @69e34047f8ea742ac5f383f864d3717742fce75a (`step6/ownership-model-104.md` sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499) and Step 7 IR sketch @a00a39152ec8acb780f174b810626bc964515fc7 (`step7/ir-text-sketch-104.md` sha256 62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3); host evidence Steps 2–5/8 untouched.
- Boundary checkpoint attested by primary: pair sha256 d9993e80b0595cd701f4a2207cf28e14fa24465f0a0cea8c65c7ef8843170207 (cmp exit 0, 292565/292565; log `../logs/external-checkpoint-copy-boundary-step9.log`); supersedes pre-STOP pair. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools, rpath baked into the built generator in run logs.
- Frozen candidate (Step 9, source-bound; generator binaries under step9 are reproducible runner output, IR snapshots/runs are the bound evidence):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step9-run-005.log / -006.log — fresh builds with the pinned kit (absolute llvm-config, std=c++20 after filtering -std=c++14 from cxxflags, baked rpath, generator run with LD_LIBRARY_PATH unset): build exit 0, generator exit 0, VERIFY_PRE_OK + VERIFY_POST_OK, RESULT=PASS; pre IR sha256 9981efbd…18e (5046 bytes), post sha256 7f7fbbc1…df (17868 bytes); runs 005/006 IR byte-identical (cmp exits recorded in observation).
  - ir/pre-lowering.ll — generator-built switched-resume form: coro.id/alloc/size/begin (lines 55-67), %expected=seed+41 at line 68 before coro.save (69), adapter_submit_read (70) and coro.suspend (81); resume validation truncates %expected at line 99; submit-rejected branch (74-78); final suspend (107); coro.free+conditional free (117-123); helpers coro.done/resume/destroy (130-147).
  - ir/post-lowering.ll — actually lowered form: %suspend_read.Frame type, resumers constant, ramp analysis/malloc(40) with spill stores for seed/op/buf, outlined .resume/.destroy/.cleanup (no presplit attr on ramp), resume reload of seed slot + rematerialized %expected5 (add 41, trunc, compare copied byte), final-suspend ResumeFn=null, helper done as load-null check and resume/destroy as indirect fastcc calls via frame slots. observation-step9.md lines this out and separates generator allocation (malloc in ramp; conditional free in cleanup form) and adapter declarations (submit/outcome/cleanup/store, unlinked, unexecuted) from lowering-owned frame state and outlined functions.
  - logs/probe-optverify-pre.log / -post.log — external kit opt `-passes=verify` exit 0 on both candidate snapshots (in addition to in-process verifyModule).
  - logs/verify-step9.log — 49/49 candidate-bound source/IR/log assertions PASS (exit 0); first failed run of the checker script itself preserved as logs/verify-step9-first-failed.log (47/49, checker-side anchor/count errors only).
  - logs/run-step9-run-001.log … -004.log — preserved failures/negative control: compile errors (LLVM 14 API), segfault from wrong overload/end signature, and run-004 suffixed-name form that verifies but does not split (probes/run-004/post-lowering.ll still presplit, no .resume outline). Textbook/opt probes (logs/probe-textbook*.log, probe-v2*.log, probe-opt1.log) isolate the plain-name cause; probe-v1plain.log PASS with post IR identical to candidate.
  - logs/compat-step9.log — backward-compatible vs HEAD 23aae832…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs empty.
  - logs/task-start-compat-step9.log — cumulative from a35bd10c…: exit 0 PASS; 8 commits (Steps 1–8); 291 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step9 inputs 61.
  - Versions/target in run logs: llvm-config 14.0.0 (pinned 1:14.0.0-1ubuntu1.1 per primary log), g++ 11.4.0, target x86_64-pc-linux-gnu; selection per formal run = 1 build + 1 generator invocation producing both snapshots (no stale binary, no zero-selection).
- DO method notes: switched-resume ABI chosen by DO; lowering run in-process via legacy PassManager (CoroEarly→CoroSplit→CoroElide→CoroCleanup) after Context7 consultation (version caveat noted) and LLVM 14 header verification. The plain-name rename for coro.begin/free is a DO implementation decision bound to preserved probe evidence (suffixed names verify but are not outlined by this kit's CoroSplit). Adapter calls are declarations only — no libuv linkage, no coroutine execution in this step (explicit remainder).
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48b52031ffel4brs5MifKk3sa. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single generator/module/target (x86_64-pc-linux-gnu, LLVM 14.0.0); generated coroutine not executed, no native object/libuv linking, no runtime resume/handoff-order evidence, no occurrence/elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open; packet pending primary attestation (see header) — do not dispatch as ready until attested.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)}")
    return 0
if __name__=="__main__": sys.exit(main())
