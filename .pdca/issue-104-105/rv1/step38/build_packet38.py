#!/usr/bin/env python3
"""Assemble Step 38 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step38"
OUT=STEP+"/check-packet-step38-pending-attestation.md"
HEAD="3d3f70aeffffb5a791ba7bd175c7a718d532781f"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step38-boundary.md"
PLAN_SHA="f51a308e373e05c5d76349c88692f614ee458ffb561a72aa56c13ed6d685c66f"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46a1dfe8ffeYyEiumVDQtxLoW")
BOUNDARY_PAIR="9357d9bf8342c5eadb7825c6e031dc2fd020c0d0c1f0193549f2deec7707a326"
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
    for rel in ["observation-step38.md","do-report-step38.md","observation-step38-n1.md","do-report-step38-n1.md","observation-step38-n2.md","do-report-step38-n2.md","check-report-step38-r1.md","check-report-step38-r2.md","check-packet-step38-pending-attestation-n1.md","check-packet-step38-pending-attestation-n2.md","check-receipt-step38-ready-n1.md","check-receipt-step38-recheck-ready-n2.md","status-n1-frozen.md","status-n2-frozen.md","check-blocker-recheck38-transport.md","run_step38.py","verify_step38.py","collect_compat38.py","scaffold38.py","open_status38.py","corrective_open38.py","corrective_open3_38.py","freeze_status38.py","freeze_round2_38.py","freeze_round3_38.py","copy_checkpoint_freeze38.py","make_ready38.py","make_ready_recheck38.py","patch_ready_recheck38.py","patch_freeze38_round3.py","patch_costhost38.py","patch_runner38.py","debug_fields38.py","compiler/kolt_cost_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-cancel/CancelHost.csproj","costhost/Program.cs","host-cost-completed/CostCompletedHost.csproj","host-cost-pending/CostPendingHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","inspector/Program.cs","inspector/Step38Inspector.csproj"]:
        pins.append(rel)
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if not os.path.isfile(p): continue
            if fn.startswith("native-") or fn.startswith("host-"): continue
            pins.append(f"{sub}/{fn}")
    for root,dirs,filenames in os.walk(os.path.join(STEP,"logs")):
        for fn in sorted(filenames):
            p=os.path.join(root,fn)
            pins.append(os.path.relpath(p,STEP))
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

- Packet kind: Step 38 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 3d3f70aeffffb5a791ba7bd175c7a718d532781f.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 38): .pdca/issue-104-105/rv1/step38/.
- Counters (from status): N=38, r=1, n=3/3 (current corrective round 2; n=1/3 first attempt and n=2/3 corrective attempt preserved historically); contract rv1. Step 37 closed N=37/r=1/n=1/3 @3d3f70aeffffb5a791ba7bd175c7a718d532781f preserved (accepted only overlapping deliveries of two independent Tasks in two observed runs; neither proves general thread-safety, ABA safety or forced-GC overlap behavior; 105-MULTI-COMPLETE-1..3 met, #105 whole NOT accepted, campaign not done); outgoing Step 37 writer ses_d46b0cd5cffePXPyCwh60lsI1q idle/manual, no live handles. Step 38 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1718967/1718967; superseding 8c204f59 pair). Defect history for Step 38: key step38-e3-feasibility-and-remaining-work — first occurrence at N=38/r=1/n=1 in CHECK ses_d4699acb6ffeKV3uBieiqQOv9K (check-report-step38-r1.md pinned verbatim): 105-AWAIT-COST-1..3 met, mandatory 105-E3 feasibility/remaining-work conclusion unmet, no prior fixes; corrective DO at n=2 (report-only fix 1) added observation §9 and the do-report corrective section, preserving CHECK limits (+248 B is a process-median difference not an isolated continuation/resume-callback measurement; completed median 0 does not prove individual callbacks allocate zero), with frozen candidate inputs/source/IR/raw measurements unchanged and no reruns (n=1 report snapshots preserved as observation-step38-n1.md/do-report-step38-n1.md). Recheck CHECK at n=2 (check-report-step38-r2.md pinned verbatim) closed that key (105-E3 met) and confirmed a NEW key step38-await-cost-2/pending-callback-zero-attribution (first occurrence at n=2, not a recurrence): §3 of the n=2 snapshot attributed zero allocations to pending resume callbacks from the completed series, although pending is_completed runs before yield and the post-resume group is is_canceled/is_faulted/result/release, which the process-wide counter does not isolate. Corrective round 2 at n=3 (report-only fix 1 for the new key, this packet) corrects ONLY that §3 attribution in observation + do-report (withdrawn wording recorded, unobserved contribution not zero), preserving §9, all raw measurements/logs, source/IR and candidate behavior, with no reruns (n=2 snapshots preserved as observation-step38-n2.md/do-report-step38-n2.md). Preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed* (first in-process loop construction failed on the accepted bridge single-token-cycle-per-process envelope — 500/1000 completed token releases per batch via g_released_token address reuse, pending OWNERSHIP_RESUME_UNKNOWN after the 128-record registry cap — snapshots in logs/first-failed-loop/; measurement construction changed to one measured operation per fresh process with token-free warmup, candidate path unchanged; verifier first pass 66/71 and second 66/70 failed only verifier/report anchors — cmpxchg counted in comments, short token_create disassembly window, continuationEnterDelta looked up in BATCH instead of SERIES, unicode minus in a reported number, idle delta wrongly assumed zero everywhere — snapshots in logs/first-failed/, verifier/report anchors fixed, candidate unchanged; corrective verifier first pass 77/78 failed only a line-wrapped phrase lookup in the verifier, snapshot verify-step38-corrective-firstpass.log, verifier anchor fixed, candidate unchanged); campaign history preserved (accepted Steps 1-37 artifacts unchanged).
- Form/scope: pdca-incremental campaign, Step 38 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One comparative cost report on identical generated computation/result from the already accepted successful completed and pending paths (not step37 numeric outcomes as baseline): repeated post-warmup series with confirmed-operation denominators, observed allocations/op split managed/native where observable, added await/interop contribution against a comparable obtain-only baseline without subtracting incomparable totals, rooted handles created/op and observed peak live handles, ABI entry crossings/op by direction native->managed and managed->CLR-continuation->native (unit = entry into a cross-language call, ordinary return not another call), opaque tokens distinguished from rooted handles, operation boundary through cleanup, threads/coverage and instrumentation overhead, variance and unobserved contributions explicit (not zero). No speedup threshold; no ABA/GC-overlap/migration/mixed claim. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-AWAIT-COST-1 from 105-E3/105-P2/105-D1; 105-AWAIT-COST-2 from 105-E3; 105-AWAIT-COST-3 from 105-E3/105-P3..4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Same generated path both series: compiler `compiler/kolt_cost_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 byte-identical to accepted Step 37; pre-IR sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b byte-identical to Step 37; library `build/libcostawait.so` sha256 6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32 identical to the accepted Step 37 library hash; canonical traces on the same library: fastcompleted (already-completed Task, no suspension/registration, result 42, claim=0) and after (genuine suspension after confirmed yield+ack, gate completion, direct CLR continuation -> native trampoline resume exactly once, result 42, claim=1) in logs/run-fastcompleted-001.log and logs/run-after-seed7.log. (2) Measurement construction: quiet host `costhost/Program.cs` (no Console in callbacks/ops, verifier-checked) measuring GC.GetTotalAllocatedBytes(true) process-wide precise deltas around exactly one measured operation per fresh process after token-free warmup (30 obtains + direct callback calls + dummy ContinueWith + null-token trampoline probe); operation boundary through cleanup (destroy x2, token_release 1, table empty); denominator = confirmed operations only. (3) Managed allocations/op (200 processes/mode): await-completed median 120 mean 120.000 (120x200); obtain-completed median 120 mean 123.480; await-pending median 392 mean 392.920 (392x194, 368x4, 456, 608); obtain-pending median 144 mean 146.080. Added await contribution vs comparable obtain-only on the same fixture: completed median 0 (mean -3.480, obtain outliers), pending median 248 (mean 246.840); incomparable totals are not subtracted. Sub-split of the pending 248 inside registration/resume segments is explicitly unobserved, not zero. (4) Native requested bytes/op: await modes token calloc 88 + child frame malloc 40 + parent frame malloc 32 = 160, freed in cleanup; obtain 0; allocator rounding, runtime native allocations and stdio buffer explicitly unobserved (not zero); bridge registries are static 128-record arrays. (5) Handles/tokens: rooted handles created 1/op and releaseCount 1/op in all four series, observed peak live 1, end empty; opaque token_create 1/op in await modes, 0 in obtain, counted separately from rooted handles. (6) ABI crossings/op (entry unit, returns not counted): native->managed completed 4, pending 7, obtain 1; managed->native generated path completed 1, pending 2 (host->caller + continuation->trampoline), obtain 1; host-protocol managed->native completed 7, pending 9, obtain 0 — all verified per-process from bridge/host counter deltas in logs/cost-runs/. (7) Threads/coverage: completed all callbacks on the loop thread (pool delta 0, 200/200); pending read/is_completed/register on dedicated loop-owner A (3) and resume callbacks is_canceled/is_faulted/result/release on a CLR pool thread (4, 200/200), canonical same-library trace shows afterTid != aTid; quiet host does not print the continuation TID (stated limit). (8) Variance/instrumentation: idle snapshot delta 0 in 778/800 processes, 80..4200 in 22 (runtime background); bridge printf/fflush is native instrumentation whose time cost is not measured and which allocates no managed memory; canonical printing-host string allocations are explicitly outside this quiet measurement (not zero). (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, target x86_64-pc-linux-gnu; DT_TEXTREL non-blocking as in accepted steps; Context7 /dotnet/runtime consulted before the allocation APIs; codegraph first for production C# (production untouched, .pdca prototype not in index). Steps 24-37 artifacts hash-checked unchanged (runner pins + verifier). (10) Preserved DO dev failures: first in-process loop (logs/first-failed-loop/, diagnosis in observation §2), verifier passes 66/71 and 66/70 (logs/first-failed/); final runner exit 0 failures=[], final verify for the CURRENT attempt (n=3) 83/83 PASS (logs/verify-step38.log sha256 e014785cea4eacb1a36bebd2d30f03b0f028eccf29f60870d362a640a153923c); historical results labelled separately — n=1: 71/71 (sha256 cadc9527d37307441998207207ad80db94d97dc4aee5abae7c3015dd3daf7194, preserved in logs/first-failed/verify-step38-n1.log), n=2: 78/78 (preserved in logs/first-failed/verify-step38-n2.log), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 38 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 38 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step38.md — cost report: identical generated path, canonical completed/pending traces, per-process measurement construction and its accepted-envelope reason, managed/native allocation tables, added-contribution decomposition, handles/tokens/ABI tables, thread coverage, variance/instrumentation/unobserved items, preserved dev failures and explicit non-claims (speedup threshold, ABA, GC overlap, migration, mixed prototype, early/inline completion).
  - logs/run-fastcompleted-001.log — canonical completed fast path (no suspension/registration/claim; bridges 1/1/1/1).
  - logs/run-after-seed7.log — canonical pending direct-resume path (ack before gate, one claim/resume, result 42, bridges read/isCompleted/result/release/register/isFaulted/isCanceled).
  - logs/run-obtain-001.log — canonical Task-only obtain (read only).
  - logs/cost-runs/cost-await-completed-000..199.log, cost-await-pending-000..199.log, cost-obtain-completed-000..199.log, cost-obtain-pending-000..199.log — 800 single-operation processes (SERIES/BATCH/RESULT per log with bridge deltas, gen/proto managed->native deltas, peak live roots, callback thread splits, idle snapshot delta).
  - logs/cost-summary.log — canonical rows + per-mode confirmed counts and gc distributions.
  - logs/first-failed-loop/cost-await-completed.log, logs/first-failed-loop/cost-await-pending.log — preserved first in-process loop failure (500/1000 token releases; OWNERSHIP_RESUME_UNKNOWN after registry cap).
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/costawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, objdump-lib-*.log, link-*.log — argv/exit per stage (frame sizes $40/$32 in objdump, token calloc $88 in lib objdump); logs/unsupported-summary.log — 2 binding probes exit 1 no output.
  - logs/first-failed/verify-step38-firstpass.log, verify-step38-secondpass.log — preserved verifier dev passes (verifier/report anchors only).
  - logs/verify-step38.log + logs/verify-step38-stdout.log — 83/83 PASS (current attempt n=3; historical n=1 71/71 and n=2 78/78 preserved separately in logs/first-failed/); logs/compat-step38.log, logs/task-start-compat-step38.log — backward-compatible PASS; logs/step37-pins.log — accepted Step 37 artifacts hash-checked; check-report-step38-r1.md + check-report-step38-r2.md — verbatim CHECK reports for both corrective rounds.
  - do-report-step38.md — DO summary of runs and non-claims.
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
