#!/usr/bin/env python3
"""Assemble Step 27 READY CHECK receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim +
PLAN-selected pdca-coder/pdca-dotnet sections verbatim (exact headings) +
boundary PLAN verbatim + unchanged complete #104/#105 scout originals
verbatim + cycle brief. Packaging only: verifies pair hashes/sizes/cmp,
plan hash, frozen packet pins (parsed from the pending packet and
re-verified against disk), original hashes, pending-packet end marker
and freeze log BEFORE writing; holds on any mismatch. Runs no product
build/test and no reruns. Does not modify status/counters/candidate.
Static suspension capability and runtime fast-path behavior are kept
as separate claims in the brief."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step27"
OUT=STEP+"/check-receipt-step27-ready.md"
HEAD="f61ca1d8cb7c9216861c04741368175669532bd6"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step27-boundary.md"
PLAN_SHA="7e0b52d92cd7269367092399f4671b681933f9e9496e9cecc5b45abff2da8807"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="f49320cd2569020eb8d79d54988600bdbf8bee599ce9373a92c1e9365d91b142"
PAIR_SIZE=1085565
FREEZELOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step27.log"
FREEZELOG_SHA="5f97e92d025bc9fea273569d34a3008a428571f3efdac397cea23345b4ddb09a"
PACKET="check-packet-step27-pending-attestation.md"
PACKET_SHA="f8452651a7c82284ace3b4ea23182e88dd35dca0ee812fe591bd1db98dfb6ee7"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47576f4cffeF5IoT97Waa0QDs")
ATTESTATION="""PRIMARY ATTESTATION — step-27 freeze checkpoint pair (N=27/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: f49320cd2569020eb8d79d54988600bdbf8bee599ce9373a92c1e9365d91b142 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1085565/1085565; mtimes 2026-12-27 23:06:17 +0500 / 23:06:21 +0500.
- Git: ahead 1 (step-26 local commit f61ca1d8c, not pushed); only status file modified-uncommitted; no step-27 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to f49320cd…5d91b142, superseding 3cd19bb0… pair.

Proceed with independent CHECK of the frozen step-27 candidate (native await fast path for an already-completed CLR Task: returned 42 from seed=7 and the same Task's result 35 without suspension/continuation registration; the suspension-capability conclusion for readValue and the direct caller is reported separately from fast-path behavior, Task-only form remaining non-suspending; incomplete-Task control finished without waiting or extracting a value; executor checks 90/90 as reported; pending lowering and migration NOT accepted by this step). No commit before acceptance; no push/PR without fresh approval."""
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
    for rel,h in [("observation-step27.md","eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058"),
                  ("do-report-step27.md","0a9d75980f87d67f4bde84460e000f85360159efedeff30e7104b8d973564bf8"),
                  ("compiler/kolt_fastawait_native.py","b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1"),
                  ("logs/verify-step27.log","2f9e3a916e77140757e19973ef3c043dcec2ac65302867489f99d511aa0f33ab")]:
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
    for rel in ["build_packet27.py","freeze_status27.py","copy_checkpoint_freeze27.py","build_ready_receipt27.py"]:
        files[rel]=sha(os.path.join(STEP,rel))
    parts=[]
    parts.append("# CHECK receipt — Step 27 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Counters N=27/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 27 boundary (complete, verbatim)\n\n")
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

- Receipt kind: Step 27 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step27-pending-attestation.md` sha256 {PACKET_SHA} preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; every pin below was parsed from that packet and re-verified against disk at packaging time).
- Criteria sources: boundary PLAN inline above (105-FAST-AWAIT-1..3 for this step, from 105-T / 105-P1..4 / 105-D3 / 105-E1). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (pending await lowering and continuation registration, both handoff orders, same-coroutine cross-thread resume 7+35=42, direct CLR completion to native trampoline, failure/cancellation, races, mixed synchronous prototype) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 27): .pdca/issue-104-105/rv1/step27/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 27 only; overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible successful fast path: actual Kolt `readValue` and its direct Kolt `caller` compile to native code; `Reader.ReadAsync()` returns an already-completed `Task<int>`; generated code extracts its result without suspension and uses it together with the pre-await `seed=7` value, returning 42 through the direct caller. The STATIC suspension-capability conclusion and the RUNTIME fast-path behavior are separate claims to judge separately (see below). Pending remains explicitly unsupported in this scope, with no blocking fallback and no migration proof. No pre-created Task, no fixture-name substitution, no CLR-only call, no hand-written body replacement. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- DO claims to judge — STATIC capability (source/IR-derived, NOT an execution claim): (1) Compiler `compiler/kolt_fastawait_native.py` sha256 b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1 is a general parser/emitter for the documented multi-function subset; capability is inferred by fixpoint over the call graph — `directAwait[f]` if f contains `val v = t.await()`, `canSuspend[f]` = directAwait or canSuspend of any callee. In `samples/fastawait.kolt` there is NO `suspend` marker anywhere (and a `suspend fun` probe is rejected exit 1 unsupported), yet: `readValue` directAwait=true/canSuspend=true; `caller` directAwait=false/canSuspend=true (propagated from callee `readValue`); Task-only `obtainTask` canSuspend=false. Evidence: `build/fastawait-capability.json`, capability comment lines in `build/fastawait.ll`, and the same-path nocall variant where the identical caller shape over a no-await `readValue` body yields canSuspend=false everywhere (sensitivity/preserved/nocall/fast-capability.json) — capability follows the source body, not a per-fixture marking. IR shows the structural difference: obtainTask only reads+returns the task; readValue contains the await lowering; caller is a plain `call i32 @readValue(i32 %seed)`.
- DO claims to judge — metadata binding: (2) A Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration. Inspector (System.Reflection.Metadata, metadata-only) over completed, pending and preserved Step 24 assemblies: resolved identity equal in all three — public static, 0 generic params, return TypeRef `Task`1` in `System.Threading.Tasks`, 1 generic arg `System.Int32`; completed raw blob `00001512390108` byte-identical to Step 24, pending blob differs only in the assembly-local coded TypeRef row byte (row 15 `0x3d` vs 14 `0x39`). Descriptor `build/metadata-descriptor.json` built from the completed assembly.
- DO claims to judge — RUNTIME fast path (actual execution, judged separately from the static conclusion above): (3) Generated IR `build/fastawait.ll` sha256 0555f97927f2e48c4afc88ea5b535c1270b693cdca1614f06d25674f032af34e: `readValue` = read_async -> is_completed query -> branch (completed: result_i32 extraction then task_release, then `add i32 %seed, %v3`, ordinary ret; pending: pending_unsupported trap + unreachable), `caller` plain call, `obtainTask` read+ret only; NO llvm.coro intrinsics anywhere; `opt -passes=verify` exit 0, `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0, `llvm-nm` T readValue/caller/obtainTask + U bridge ops, gcc-linked `libfastawait.so` sha256 79618df418466e03e198eff2419146b60f5d675562f79bf5491221a2661dd244 exports all; bridge `bridge/bridge.c` only forwards registered callbacks (no Kolt body logic, no CLR call). (4) Five completed-fixture runs (seed 7 x3, seed 0, seed 10; logs/run-fastawait-001..003.log + seed0/seed10, each exit 0, order machine-verified): the task is created INSIDE the generated call (invocations 0 before and after callback registration, 1 inside) already `completed=True status=RanToCompletion sameAsLast=True` — i.e. successfully completed BEFORE entering the await lowering; exactly ONE completed query and ONE extraction on the same handle/taskId; adapter re-checks `completed_before_extract=True` immediately before the single `.Result` read; bridge counts read/isCompleted/result/release = 1/1/1/1, pending-trap = 0; managed thread id identical at calling/callbacks/return (no forced switch); results 42/35/45 = runtime seed + 35 from the SAME task, added in native IR. No continuation registration, suspension/resume, synchronous wait (.Wait/GetResult/Task.Delay absent from host+bridge), polling (single query) or forced thread switch is claimed or observed on this path — judge the static canSuspend=true separately: it did NOT manifest as an actual suspension in these runs (ordinary ret, no coro intrinsics). (5) Handle lifetime: strong `GCHandle` Normal roots the same task (liveRoots=1 through query+extract; in obtain mode also through forced GC); last use of the handle is the extraction, after which GENERATED code releases it exactly once (ret=1, releaseCount stays 1); host probe second release ret=0, query after release Missing, release(0) no-op. (6) Obtain control in the same module (logs/run-obtain-001.log): generated obtainTask performs bridges 1/0/0/0/0 (no query/extract/generated release), task Completed after return and after forced GC on the same handle — runtime counterpart of the Task-only non-suspending conclusion. (7) Pending control on the SAME generated library (logs/run-pending-control.log): task `completed=False status=WaitingForActivation`, single query false, generated code takes the pending branch to `PENDING_UNSUPPORTED_BRIDGE … exit_code=87`, process exits promptly with 87, NO extraction line and NO generated return — pending lowering is explicitly unsupported; no blocking fallback, no polling loop, no continuation registration, and no migration is proven or credited by this step. (8) Same-path sensitivity (identical argv/input/output paths, signatures, bridge and host binary; only bodies differ): call body invocations=1/bridgeRead=1/result=42 vs const body invocations=0/bridgeRead=0/result=42 with no BRIDGE_ENTER and all-false capability — the printed 42 is not fabricated by host/bridge. (9) Preserved integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 24/25/26 compilers, observations, fixtures and samples hash-checked unchanged. (10) Refusals/binding: eight probes exit 1 `unsupported` with no output (suspend modifier, task-as-Int, await on non-task, unknown call, await in return expression, Reader.OtherAsync, missing metadata descriptor, tampered descriptor). (11) Verify 90/90 PASS (logs/verify-step27.log sha256 2f9e3a916e77140757e19973ef3c043dcec2ac65302867489f99d511aa0f33ab; first pass 85/90 preserved — verifier-only defect, candidate unchanged; first runner failures preserved in logs/first-runner-failed/); compat + task-start PASS, backward-compatible (delta confined to .pdca/).
- Counters: Cycle N=27, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step27/). Step 26 closed N=26/r=1/n=1/3 @{HEAD} preserved (Task-only slice only accepted, #105 whole NOT accepted, ordinary return of opaque handle to pending Task, value 35 read afterwards by managed observer not native await, campaign not done); outgoing Step 26 writer ses_d476c309cffehcgp4mmVAYy3T3 idle/manual, no live handles. Step 27 opened by fresh sole writer {SES} against the primary-attested boundary pair sha256 3cd19bb0661fc244b0f0cfb9ed95c564c42c04484ef602888d70554ce507f7f7.
- Defect history: none for Step 27 (no prior CHECK/fix/recurrence in this step). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 27 fast-path slice; pins parsed from the pending packet and re-verified at packaging, plus post-packet bookkeeping scripts):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - observation-step27.md — route, fixture/metadata binding, capability inference with nocall contrast, generated IR, ordered fast-path traces, handle lifetime, obtain/pending controls, same-path sensitivity, integer slice, refusals, pinned toolchain/recipe, limits/non-claims (static capability kept separate from runtime behavior throughout).
  - logs/fastawait-summary.log + logs/run-fastawait-001..003.log, logs/run-fastawait-seed0.log, logs/run-fastawait-seed10.log — canonical ordered traces (completed before query/extract, single query/extract/release, thread unchanged, seed data flow); logs/run-obtain-001.log — Task-only control; logs/run-pending-control.log + logs/pending-control-summary.log — pending trap exit 87 with no extraction/return.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/{call,nocall}/ — same-path body control with preserved artifacts incl. capability JSONs.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/fastawait-capability.json — exact resolved CLR declaration on three assemblies + inferred capability.
  - logs/compile-*.log, logs/opt-verify-*.log, logs/llc-*.log, logs/nm-*.log, logs/nm-lib-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per stage; logs/unsupported-summary.log — 8 rejections.
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes (LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH, dotnet SDK 10.0.401, gcc 11.4.0), Step 24/25/26 preservation pins, artifact provenance.
  - logs/first-runner-failed/, logs/verify-step27-first-failed.log — preserved first failures.
  - logs/verify-step27.log — 90/90 PASS independent recomputation from logs/artifacts; logs/compat-step27.log and logs/task-start-compat-step27.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step27.log — cp/cmp exits 0, both sha256 f49320cd…5d91b142, sizes 1085565/1085565, HEAD/branch recorded; pair attested above (literal).
  - do-report-step27.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route and the interop boundary); experimental subset forms (`task.await()` as whole val initializer, `OpaqueTask`, capability JSON) are documented prototype syntax, not a language claim, and the capability inference is that of the prototype compiler over its subset — static canSuspend must not be read as an actual suspension in the fast-path runs; extraction goes through the managed adapter at generated-code request after a native completed-gate (not a direct native CLR-object read and not a general await mechanism); the completed fixture is the tracked successor of the Step 24 fixture with identical resolved declaration metadata (Step 24 artifact itself unchanged and hash-checked) and the pending fixture is the Step 26 controllable-completion successor; handle rooting/release observed for exactly one obtain/use/release cycle per process (no churn/concurrency stress); pending-await lowering, continuation registration on pending tasks, cross-thread migration of the same coroutine, both handoff orderings, failure/cancellation paths and races are NOT asserted by this slice.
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
    assert PAIR_SHA in text and "105-FAST-AWAIT-1" in text and "seed=7" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
