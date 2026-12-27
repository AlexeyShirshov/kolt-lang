#!/usr/bin/env python3
"""Assemble Step 26 READY CHECK receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim +
PLAN-selected pdca-coder/pdca-dotnet sections verbatim (exact headings) +
boundary PLAN verbatim + unchanged complete #104/#105 scout originals
verbatim + cycle brief. Packaging only: verifies pair hashes/sizes/cmp,
plan hash, frozen packet pins (parsed from the pending packet and
re-verified against disk), original hashes, pending-packet end marker
and freeze log BEFORE writing; holds on any mismatch. Runs no product
build/test and no reruns. Does not modify status/counters/candidate."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step26"
OUT=STEP+"/check-receipt-step26-ready.md"
HEAD="84ab475fca4be204e7c899d75e1e1676336166f1"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step26-boundary.md"
PLAN_SHA="9a8c5eb17c04d44b385f30709684544b8c2386eeda1926f29cef87c2e28b08ee"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="23760905cc031c62defc16df79f28af63f023c0b787cba61045f670e3d18b098"
PAIR_SIZE=1027470
FREEZELOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step26.log"
FREEZELOG_SHA="1e623f04d12fe92214f32e2917cbea054084b21f7fb18d65484811c4e5f5e54e"
PACKET="check-packet-step26-pending-attestation.md"
PACKET_SHA="75596ae6afa6b39336d53a2431484963a44192e03b66f474442374133c3b0a73"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d476c309cffehcgp4mmVAYy3T3")
ATTESTATION="""PRIMARY ATTESTATION — step-26 freeze checkpoint pair (N=26/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 23760905cc031c62defc16df79f28af63f023c0b787cba61045f670e3d18b098 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step26.log`)
- cmp exit 0; sizes 1027470/1027470; mtimes 2026-12-27 22:42:52 +0500 / 22:42:52 +0500.
- Git: ahead 1 (step-25 local commit 84ab475fc, not pushed); only status file modified-uncommitted; no step-26 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 23760905…e3d18b098, superseding 95bbb110… pair.

Proceed with independent CHECK of the frozen step-26 candidate (Kolt-generated native code called the real CLR Reader.ReadAsync() and returned a handle while the Task was Pending, in 3 runs; the same Task survived a forced GC, completed with value 35, and a repeated handle release was not counted; no-call control did not invoke the fixture; await and cross-thread migration NOT checked — out of step scope, as reported). No commit before acceptance; no push/PR without fresh approval."""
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
    pkt_path=os.path.join(STEP,PACKET)
    if not os.path.exists(pkt_path) or sha(pkt_path)!=PACKET_SHA: errs.append("pending packet sha")
    pkt_text=open(pkt_path,encoding="utf-8").read() if os.path.exists(pkt_path) else ""
    pkt_lines=pkt_text.splitlines()
    if not pkt_lines or pkt_lines[-1]!="<!-- end CHECK handoff -->": errs.append("pending packet end marker")
    pins=dict(re.findall(r"^  - (\S+) sha256=([0-9a-f]{64})$", pkt_text, re.M))
    if len(pins)<70: errs.append(f"packet pins parsed {len(pins)} < 70")
    for rel,h in pins.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"frozen pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    for rel,h in [("observation-step26.md","688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6"),
                  ("do-report-step26.md","ebe5c0c21bb7d8f41e2ef875f48b749ad041c776e8c3a43c5e2dd085d33a2da4"),
                  ("compiler/kolt_task_native.py","0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537"),
                  ("logs/verify-step26.log","454b194da28c1c86dfde962d34ab15010959a42989e2650b64f05574f2fdc627")]:
        if pins.get(rel)!=h: errs.append(f"hard pin {rel} in packet")
    if sha(FREEZELOG)!=FREEZELOG_SHA: errs.append("freeze log sha")
    if PAIR_SHA not in open(FREEZELOG,encoding="utf-8").read(): errs.append("freeze log pair sha absent")
    if os.path.exists(OUT): errs.append("ready receipt already exists (hold, do not overwrite)")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    scout104=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md",encoding="utf-8").read()
    scout105=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md",encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    files=dict(pins)
    for rel in ["build_packet26.py","freeze_status26.py","copy_checkpoint_freeze26.py"]:
        files[rel]=sha(os.path.join(STEP,rel))
    parts=[]
    parts.append("# CHECK receipt — Step 26 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Counters N=26/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.\n")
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
    parts.append("""
## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."
""")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 26 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step26-pending-attestation.md` sha256 {PACKET_SHA} preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; every pin below was parsed from that packet and re-verified against disk at packaging time).
- Criteria sources: boundary PLAN inline above (105-TASK-ONLY-1..3 for this step, from 105-T / 105-P1..4 / 105-D4). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (await/suspension inference, direct CLR completion, fast/pending paths, both handoff orders, same-coroutine cross-thread resume 7+35=42, races, mixed synchronous prototype) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 26): .pdca/issue-104-105/rv1/step26/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 26 only; overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE Task-only path: a function from actual .kolt source calls `InteropProbe.Reader.ReadAsync(): Task<int>` from GENERATED native code and returns an opaque handle to the still-pending Task WITHOUT suspension; the handle roots the same managed Task while the caller may use it and is released exactly once after last use. No pre-created Task, no fixture-name substitution, no CLR-only call, no hand-written body replacement. Await/migration and all remaining 105-T/P/M/E/D/S are NOT credited. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- DO claims to judge — OBSERVED (from run logs, source-bound): (1) Compiler `compiler/kolt_task_native.py` sha256 0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537 is a general parser/emitter for the documented two-shape subset (Step 25 Int slice unchanged in semantics + Task-only shape); a Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration. Metadata inspector (System.Reflection.Metadata, metadata-only) over BOTH the pending fixture dll (sha256 ed322d6358a3b6c4113be4e5bf0cfa7f657c9a1baa34c69429271293a2e2c67d) and the preserved Step 24 dll: resolved identity equal — public static, 0 generic params, return TypeRef `Task`1` in `System.Threading.Tasks`, 1 generic arg `System.Int32`; raw signature blobs differ only in the assembly-local coded TypeRef row byte (pending row 15 `0x3d`, Step 24 row 14 `0x39`) because the pending fixture references more types; first raw-blob binding failures preserved in logs/first-runner-failed/. (2) Generated IR `build/obtain-task.ll` sha256 e931b90b5296b8d0a25d4a99f1a7716387441966827f0b32d9d069ce9469cab1 declares `@kolt_clr_reader_read_async` and `obtainTask` calls it then returns ordinarily (no llvm.coro intrinsics); `opt -passes=verify` exit 0, `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0, `llvm-nm` shows `T obtainTask` / `U kolt_clr_reader_read_async`, gcc-linked `libtask.so` exports both; bridge `bridge/bridge.c` only forwards the registered callback (no Kolt body logic, no CLR call). (3) Runtime traces (3 fresh processes, logs/run-task-001..003.log, each exit 0, order machine-verified): InvocationCount 0 before AND after callback registration (no pre-created Task), 1 only inside the generated call (`CALLBACK_AFTER_READER invocations=1 pending=True sameAsLast=True`); generated function returns at `state=Pending` strictly before `HOST_COMPLETING_GATE` (return-before-completion; no suspension/wait/poll/await continuation on the obtain path); same handle still Pending after forced GC; after the fixture gate the same handle is Completed with result 35 (managed-observer read only, labelled not a native await); release first ret=1, second ret=0 with releaseCount staying 1, query after release = Missing. (4) Same-path sensitivity (identical argv/input/output paths, signature, bridge and host binary; only body lines of sensitivity/work/task.kolt differ): call body invocations=1/bridgeCalls=1 with call in IR vs `return 0` body invocations=0/bridgeCalls=0, no BRIDGE_ENTER, IR without the call. (5) Preserved integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 25 compiler/observation/sample and Step 24 fixture source/dll hash-checked unchanged. (6) Refusals/binding: six probes exit 1 `unsupported` with no output (suspend fun, task.await(), Reader.OtherAsync(), Int member access to the task, missing metadata descriptor, tampered descriptor). (7) Verify 49/49 PASS (logs/verify-step26.log sha256 454b194da28c1c86dfde962d34ab15010959a42989e2650b64f05574f2fdc627; first pass 47/49 preserved, verifier-only defects, candidate unchanged); compat + task-start PASS, backward-compatible (delta confined to .pdca/).
- Counters: Cycle N=26, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step26/). Step 25 closed N=25/r=1/n=1/3 @{HEAD} preserved (synchronous integer slice only accepted, #105 whole NOT accepted, calls/Task/suspension not checked, campaign not done); outgoing Step 25 writer ses_d477e6318ffegcJ4HxBXmAsPqQ idle/manual, no live handles. Step 26 opened by fresh sole writer {SES} against the primary-attested boundary pair sha256 95bbb1104db0e30226bd9fc29ce51cf5fde5d62a07c54521842d2f71367e2291.
- Defect history: none for Step 26 (no prior CHECK/fix/recurrence in this step). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 26 Task-only slice; pins parsed from the pending packet and re-verified at packaging, plus post-packet bookkeeping scripts):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - observation-step26.md — route, fixture/metadata binding (incl. coded-row explanation), generated IR, ordered return-before-completion traces, handle lifetime, same-path control, integer slice, refusals, pinned toolchain/recipe, limits/non-claims.
  - logs/task-summary.log + logs/run-task-001..003.log — canonical ordered traces; logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/{call,nocall}/ — same-path body control with preserved artifacts.
  - logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json — exact resolved CLR declaration on both assemblies.
  - logs/compile-*.log, logs/opt-verify-*.log, logs/llc-*.log, logs/nm-*.log, logs/nm-lib-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per stage; logs/unsupported-summary.log — 6 rejections.
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes (LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH, dotnet SDK 10.0.401, gcc 11.4.0), Step 24/25 preservation pins, artifact provenance.
  - logs/first-runner-failed/, logs/sensitivity-summary-first-misparse.log, logs/verify-step26-first-failed.log — preserved first failures.
  - logs/verify-step26.log — 49/49 PASS independent recomputation from logs/artifacts; logs/compat-step26.log and logs/task-start-compat-step26.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step26.log — cp/cmp exits 0, both sha256 23760905…e3d18b098, sizes 1027470/1027470, HEAD/branch recorded; pair attested above (literal).
  - do-report-step26.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route and the interop boundary); experimental subset forms (`import InteropProbe.Reader`, `OpaqueTask`, `return 0`) are documented prototype syntax, not a language claim; the pending fixture is the controllable-completion successor of the Step 24 fixture with identical resolved declaration metadata (Step 24 artifact itself unchanged and hash-checked); handle rooting/release observed for exactly one obtain/use/release cycle per process (no churn/concurrency stress); result-35 read after completion is a managed-observer read, not a native await; no continuation registration, suspension inference, cross-thread migration, completed fast-path, failure/cancellation paths or races are asserted by this slice.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text, "check.md incomplete"
    assert plan_text.rstrip() in text, "plan incomplete"
    assert ATTESTATION.rstrip() in text, "attestation missing"
    assert scout104.rstrip() in text, "scout104 incomplete"
    assert scout105.rstrip() in text, "scout105 incomplete"
    for s in coder_secs+dotnet_secs: assert s.rstrip() in text, s.splitlines()[0]
    assert PAIR_SHA in text and "105-TASK-ONLY-1" in text and "Pending" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
