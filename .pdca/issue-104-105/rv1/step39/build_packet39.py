#!/usr/bin/env python3
"""Assemble Step 39 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
OUT=STEP+"/check-packet-step39-pending-attestation.md"
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step39-boundary.md"
PLAN_SHA="88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d468acdbdffeJOTrvQ3m9pcJ2C")
BOUNDARY_PAIR="2ef6c5318d8984ce1a49cd7223f85b9f4f874d9a69afe2762b80dfefd031cf9e"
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
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!=PLAN_SHA: errs.append("plan sha")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    pins=[]
    for rel in ["observation-step39.md","do-report-step39.md","open_status39.py","scaffold39.py","patch_bridge39.py","patch_host39.py","fix_first_attempt39.py","fix_bridge_delta39.py","run_step39.py","verify_step39.py","collect_compat39.py","compiler/kolt_repeat_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-cancel/CancelHost.csproj","host-sequential/Program.cs","host-sequential/SequentialHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","inspector/Program.cs","inspector/Step39Inspector.csproj"]:
        pins.append(rel)
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if not os.path.isfile(p): continue
            if fn.startswith("native-") or fn.startswith("host-"): continue
            pins.append(f"{sub}/{fn}")
    for root,dirs,filenames in os.walk(os.path.join(STEP,"logs")):
        for fn in sorted(filenames):
            pins.append(os.path.relpath(os.path.join(root,fn),STEP))
    files={}
    for n in pins:
        p=os.path.join(STEP,n)
        if not os.path.exists(p): errs.append(f"missing {n}")
        else: files[n]=sha(p)
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    brief = """mode: candidate

- Packet kind: Step 39 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD d6c0b47909e047f61903e8e554a44ae569c56eae.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 39): .pdca/issue-104-105/rv1/step39/.
- Counters (from status): N=39, r=1, n=1/3 (first attempt; no corrective rounds); contract rv1. Step 38 closed N=38/r=1/n=3/3 @d6c0b47909e047f61903e8e554a44ae569c56eae preserved (accepted only the await-cost comparison measured one operation per fresh process; the in-process series attempt revealed the bridge lifecycle limit incl. 128-record registry exhaustion — not a speed or token-reuse-safety result; 105-AWAIT-COST-1..3 + 105-E3 met on final recheck, #105 whole NOT accepted, campaign not done); outgoing Step 38 writer ses_d46a1dfe8ffeYyEiumVDQtxLoW idle/manual, no live handles. Step 39 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1790262/1790262; superseding 0753132c pair). Defect history: none for Step 39 (no CHECK finding yet); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed* (first runner attempt: sequential-host build CS0136 local-scope conflicts + pending fixture lacking FaultPending for generic host branches, and a nocall control wrongly run on the coroutine library — host correctly reported the plain-int caller absent there; fixes via recorded fix_first_attempt39.py: sequential block wrapped in a local function RunSequential() with no renames/log-text changes, SequentialHost pointed at the accepted cancel fixture with host-cancel defines, nocall run removed from runner; bridge unchanged by those fixes. First sequential runs: all 200 cycles and 199 predecessor probes passed but the host pre-cleanup Expect wrongly demanded the token-release bridge delta before cleanup — logs/first-failed-seq/, fixed host-expectation-only via fix_bridge_delta39.py. Verifier first pass crashed on its own ownership-function search window (matched a header-comment mention) — logs/first-failed/verify-step39-firstpass.log, verifier anchor fixed to the definition signature, candidate unchanged); campaign history preserved (accepted Steps 1-38 artifacts unchanged, hash-checked).
- Form/scope: pdca-incremental campaign, Step 39 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One reproducible sequential series of more-than-128 completed pending await operations generated from actual Kolt source in one process, without restarting the bridge between operations; in every cycle a real pending Task causes suspension, after confirmed yield its CLR continuation through the native C ABI trampoline resumes the same generated frame exactly once, caller receives one verified result; each cycle releases its own frames, rooted handle and operation resources after last use before the next cycle, completed-operation work records must not accumulate as active, retained service data/storage bounds stated separately (merely raising the 128-record limit is not the lifecycle fix); a completed operation's former opaque-token identity must be rejected without access to, resume/termination of, or interference with the next live operation, without forcing address coincidence or accessing freed memory, sequential result not presented as concurrent ABA proof. Task-only, completed fast path and direct resume without waiting/polling/libuv wakeup/Kolt scheduler preserved; no concurrent token reuse, GC overlap, repeated completed-path cycles, speed or mixed prototype claimed. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-REPEAT-1 from 105-P1..2/105-E2/105-D1; 105-REPEAT-2 from 105-P3..4/105-E2; 105-REPEAT-3 from 105-P4/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Same generated path: compiler `compiler/kolt_repeat_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d byte-identical to accepted Step 37/38 compiler; source `samples/migrationawait.kolt` sha256 40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4; pre-IR sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b byte-identical to accepted Step 38 pre-IR; lowered IR differs only by ModuleID path line; library `build/librepeat.so` sha256 e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3 built with the NEW bridge `bridge/bridge.c` sha256 12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a via recorded patch_bridge39.py from the accepted Step 38 bridge. Canonical host `host/Program.cs` sha256 00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0 byte-identical; canonical controls on the new library: fastcompleted result 42 claim=0 no registration, after result 42 claim=1 exactly one direct resume, obtain Task-only. (2) Identity/lifecycle protocol chosen by DO: fixed pool of 8 token slots x88 B round-robin (704 B static), no per-operation heap token; per-creation generation in struct field +84 (layout stays 88 B, _Static_assert; generated offsets +0..+80 unchanged); live records removed at release; retired snapshots in a bounded 8-entry FIFO ring; ownership records bounded by the 8 pool slots, reset OPEN with the new generation on slot reuse, ACTIVE (OPEN/HELD) counted separately from retained slot records; token_release decided by live-record lookup by pointer value before any dereference (not_live_no_deref), singleton g_released_token guard removed. Bounds independent of cycle count. (3) Sequential series: run-sequential-200-seed7 (pid 772135) and run-sequential-140-seed1000 (pid 772147), each one process/one bridge load (HOST_LIB_LOADED once)/one loop-owner A; per cycle a fresh real pending Task (taskId==cycle), confirmed yield+ack before gate, loop dispatch while pending, gate 35, exactly one CLR continuation -> native trampoline resume of the same frame (probe_after seq=1 on a pool thread), verified result seed+35 distinct per cycle; bridge deltas 1 per cycle for read/is_completed/register/is_canceled/is_faulted/result/release-callback. (4) Cleanup per cycle before the next: destroy child+parent exactly once, tokenRelease 1/0, rooted handle already released by the generated segment (host second=0), retired resume/ack INT_MIN, bridge liveTokens=0 and ownershipActive=0 and liveRoots=0 at every cycle boundary (340/340 cycles); host Table entry removed, sequential mode does not accumulate continuation Tasks in the host list, fixture pending/lastTask overwritten per cycle. End-of-series retained service records: retiredRing=8, ownershipRetained=8, poolSlots=8, live/active 0. (5) Former-token rejection: 199+139 SEQ_PREV_PROBE presentations of the immediately preceding completed token (pointer value+generation only, never dereferenced in managed code) during the next live operation before its ack: resume/ack = INT_MIN stage 10, release = 0 not_live_no_deref, ownership close = 3 (DONE no-op), retiredClaim=1, observed generation unchanged, current operation untouched (claim/outcome/acked 0, frames not done, WaitingForActivation, live/active=1), then completing normally with its own result. Successive pointers distinct by pool round-robin (8 values, stride 88 B); no forced address coincidence; the same slot reused after 8 creations is a new live token by pointer-value identity — no concurrent ABA claim. (6) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; DT_TEXTREL non-blocking as in accepted steps; no new .NET API beyond the accepted host usage (no separate Context7 required); production C# untouched/not the route, .pdca prototype not in the production index, facts verified by reading/compiler/traces. Steps 24-38 artifacts hash-checked unchanged (runner pins + verifier). (7) Preserved DO dev failures (see counters above); final runner exit 0 failures=[], final verify 133/133 PASS (logs/verify-step39.log), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 39 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 39 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step39.md — identity/lifecycle protocol and retained-storage bounds, identical compiler/IR binding, canonical controls on the new bridge, both sequential series with per-cycle Task->token->frame->result linkage, per-cycle cleanup to zero active records, predecessor-probe protocol and its sequential-only limit, preserved dev failures and explicit non-claims.
  - logs/run-sequential-200-seed7.log, logs/run-sequential-140-seed1000.log — the two one-process series (SEQ_BEGIN/YIELD/PREV_PROBE/RESUMED/CLEANUP/CYCLE_OK/SUMMARY/RESULT per cycle, bridge TOKEN_CREATE/RELEASE and stage traces interleaved).
  - logs/run-fastcompleted-001.log, logs/run-after-seed7.log, logs/run-obtain-001.log — canonical completed/pending/obtain controls on the new bridge/library.
  - logs/seq-summary.log — canonical rows + both sequential RESULT lines + lib/bridge/compiler/host hashes.
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/repeat-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, objdump-lib-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log — 2 binding probes exit 1 no output.
  - logs/first-failed/ — first runner attempt (sequential build failure, nocall-on-coro-lib failure) + verifier first-pass crash; logs/first-failed-seq/ — first sequential runs (host bridge-delta expectation timing; all cycles passed).
  - logs/verify-step39.log + logs/verify-step39-stdout.log — 133/133 PASS; logs/compat-step39.log, logs/task-start-compat-step39.log — backward-compatible PASS; logs/step38-pins.log — accepted Step 38 artifacts hash-checked.
  - do-report-step39.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for s in coder_secs+dotnet_secs: assert s.rstrip() in text, s.splitlines()[0]
    for n,d in files.items(): assert d in text, n
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
