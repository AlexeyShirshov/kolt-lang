#!/usr/bin/env python3
"""Assemble Step 25 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder sections verbatim
(exact headings from the brief) + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step25"
OUT=STEP+"/check-packet-step25-pending-attestation.md"
HEAD="b013c37a8661c2b0eda5a68e78336282531a1d40"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step25-boundary.md"
PLAN_SHA="39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d477e6318ffegcJ4HxBXmAsPqQ")
BOUNDARY_PAIR="8df4119afd8298dcc3569703845ae3ba620e44b6dad189a8bce9f3af04fc2517"
# hard pins for the load-bearing candidate files (drift = HOLD)
HARD_PINS={
 "observation-step25.md":"9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
 "do-report-step25.md":None,  # filled below from disk check against freeze expectation is impossible pre-freeze; dynamic pin used, presence required
 "compiler/kolt_native.py":"55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
 "run_step25.py":"5995cf6d3a945ad0788c1acc57e47f78287b3eb0d27494f57adf1cafd9bcf2d8",
 "verify_step25.py":"c886f1076073fe879c385ba34c1e4b60c0fe21b012123c76e71c6d80eb108542",
 "logs/verify-step25.log":"08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa",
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
    for rel,h in HARD_PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p): errs.append(f"missing {rel}")
        elif h is not None and sha(p)!=h: errs.append(f"pin {rel}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    # dynamic pins: all samples, build IR/objects/hosts, bookkeeping scripts, all logs
    pins=[]
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            if fn.startswith("native-"): continue  # executables: pinned via artifact-manifest.log
            pins.append(f"{sub}/{fn}")
    for fn in ["build_observation25.py","collect_compat25.py","open_status25.py"]:
        pins.append(fn)
    for fn in sorted(os.listdir(os.path.join(STEP,"logs"))):
        pins.append(f"logs/{fn}")
    files={n:sha(os.path.join(STEP,n)) for n in HARD_PINS if HARD_PINS[n]}
    for n in pins: files[n]=sha(os.path.join(STEP,n))
    files["do-report-step25.md"]=sha(os.path.join(STEP,"do-report-step25.md"))
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    parts=[]
    parts.append("# CHECK packet — Step 25 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 25 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 25 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 25): .pdca/issue-104-105/rv1/step25/.
- Counters (from status): N=25, r=1, n=1/3; contract rv1. Step 24 closed N=24/r=1/n=1/3 @{HEAD} preserved (accepted diagnostic scope only, #105 whole NOT accepted, KSE0008/KSE0017/binding/suspension unverified, campaign not done); outgoing Step 24 writer ses_d47a6a95fffeQ2LM7S8s5wV62S idle/manual, no live handles. Step 25 opened by fresh sole writer {SES} against primary-attested boundary pair sha256 {BOUNDARY_PAIR} (cmp exit 0, 958753/958753). Defect history for Step 25: none (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 25 only, overlay pdca-coder (selected sections above). ONE executable synchronous slice (105-SRC-NATIVE-1..3): an isolated prototype accepts an actual .kolt function (Int parameters, a local value, Int result), emits generated LLVM IR and a native artifact, and a native call with runtime arguments yields the source function's result; a supported body edit at the same arguments changes both the generated computation and the native result; unsupported constructs are explicitly rejected with no silent stub; reproducible recipe with actual commands, pinned LLVM 14 versions/target and exit codes. Task/suspension/await, CLR interop, the full Reader.ReadAsync() sample, suspension inference and migration are NOT accepted by this step; all remaining 105-T/P/M/E/D/S preserved. No production parser/binder or stage-0 koltc route required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104 artifacts unchanged.
- Criteria sources: boundary PLAN inline above (105-SRC-NATIVE-1..3, from 105-P1/105-T). Full original #105 text preserved (all 105-T/P/M/E/D/S, incl. direct CLR completion, fast/pending paths, both handoff orders, same-coroutine cross-thread resume 7+35=42, races, mixed synchronous prototype) — this slice does not narrow or credit them.
- DO claims to judge: (1) Prototype compiler `compiler/kolt_native.py` is a general recursive-descent emitter for the documented subset (no sample names/per-fixture bodies/hard-coded results in its source — verifier checks this); output written only after full parse/check. (2) v1 (`a*3+b`, `t-7`) and v2 (`a*5+b`, `t+11`) share the identical signature line; IR differs in computation (mul 3/sub 7 vs mul 5/add 11), `opt -passes=verify` and `llc -O0` exit 0 per variant, `nm` shows `T compute`; native results at (7,5),(0,0),(-3,4),(10,-2),(123,456) are v1 `19,-7,-12,21,818` vs v2 `51,11,0,59,1082` — every fixed-argument result changes with the body edit. (3) v3 two-local generality probe: results `40,32,-16` at (7,5),(-3,4),(10,-2). (4) 13 native runs all exit 0 with results recomputed by the verifier's independent evaluator; no-argument probe recorded exit 2 as expected-negative, not a success. (5) Unsupported samples (suspend, Task<Int> return, .await() member, string literal, unknown name) each exit 1 with an `unsupported` diagnostic and no output file. (6) Pinned user-local LLVM 14 absolute tool paths, recorded LD_LIBRARY_PATH, target x86_64-pc-linux-gnu, gcc 11.4.0 host link; Context7 consulted with version caveat recorded. (7) Verify 128/128 PASS; compat + task-start PASS (backward-compatible, delta confined to .pdca/, 1076 tracked paths cumulative).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step25.md — subset boundary, sources, generated IR + controlled-edit diff, native results table, unsupported rejections, pinned toolchain/recipe, limits/non-claims.
  - logs/native-summary.log, logs/run-native-*.log (13 + noargs expected-negative), logs/compile-*.log, logs/opt-verify-*.log, logs/llc-*.log, logs/nm-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per run.
  - logs/unsupported-summary.log — 5 rejections (exit 1, diagnostic, no output).
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — tool versions/hashes, LD_LIBRARY_PATH, artifact provenance.
  - logs/verify-step25.log — 128/128 PASS (independent recomputation); logs/compat-step25.log, logs/task-start-compat-step25.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - do-report-step25.md — DO summary of runs and non-claims.
  - build/native-v{1,2,3} executables are pinned by hash in logs/artifact-manifest.log and rebuilt by the recipe.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for s in coder_secs: assert s.rstrip() in text, s.splitlines()[0]
    for n,d in files.items(): assert d in text, n
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
