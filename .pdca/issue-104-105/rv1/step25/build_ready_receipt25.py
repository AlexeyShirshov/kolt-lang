#!/usr/bin/env python3
"""Assemble Step 25 READY CHECK receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim +
PLAN-selected pdca-coder sections verbatim (exact headings) + boundary
PLAN verbatim + unchanged complete #104/#105 scout originals verbatim +
cycle brief. Packaging only: verifies pair hashes/sizes/cmp, plan hash,
frozen packet pins (parsed from the pending packet and re-verified
against disk), original hashes, pending-packet end marker and freeze
log BEFORE writing; holds on any mismatch. Runs no product build/test
and no reruns. Does not modify status/counters/candidate/product."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step25"
OUT=STEP+"/check-receipt-step25-ready.md"
HEAD="b013c37a8661c2b0eda5a68e78336282531a1d40"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step25-boundary.md"
PLAN_SHA="39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e"
PAIR_SIZE=976103
FREEZELOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step25.log"
FREEZELOG_SHA="fd2198bbd491f35559b74d0423ab2ff57f240df42ed82a05486577d3ba180baa"
PACKET="check-packet-step25-pending-attestation.md"
PACKET_SHA="7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d477e6318ffegcJ4HxBXmAsPqQ")
ATTESTATION="""PRIMARY ATTESTATION — step-25 freeze checkpoint pair (N=25/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e (identical on both copies, primary-computed)
- cmp exit 0; sizes 976103/976103; mtimes 2026-12-27 22:20:39 +0500 / 22:20:42 +0500.
- Git: ahead 2 (steps 23–24 local commits, not pushed); only status file modified-uncommitted; no step-25 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to b9ab176a…43b7d32e, superseding 8df4119a… pair.

Proceed with independent CHECK of the frozen step-25 candidate (a real .kolt function with integer arguments compiled to LLVM IR and executed natively; control body edit changed BOTH IR and result for the same arguments (7,5): 19 → 51 — distinguishing source compilation from a ready-made stub; five unsupported constructs rejected with diagnostics and no output artifact; Task, suspension and CLR interop NOT checked — out of step scope, as reported). No commit before acceptance; no push/PR without fresh approval."""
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
    # frozen pins parsed from the pending packet; each re-verified against disk
    pins=dict(re.findall(r"^  - (\S+) sha256=([0-9a-f]{64})$", pkt_text, re.M))
    if len(pins)<70: errs.append(f"packet pins parsed {len(pins)} < 70")
    for rel,h in pins.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"frozen pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    for rel,h in [("observation-step25.md","9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26"),
                  ("do-report-step25.md","783b21b9d79a11cec30f7e53ee2b49f6101ebc19b05ea0ff4a92f957aa2cb6ea"),
                  ("compiler/kolt_native.py","55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da"),
                  ("logs/verify-step25.log","08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa")]:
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
    files=dict(pins)
    # bookkeeping scripts created after the pending packet; pinned here at receipt time
    for rel in ["build_packet25.py","freeze_status25.py","copy_checkpoint_freeze25.py"]:
        files[rel]=sha(os.path.join(STEP,rel))
    parts=[]
    parts.append("# CHECK receipt — Step 25 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/rendered-original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Counters N=25/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 25 boundary (complete, verbatim)\n\n")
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

- Receipt kind: Step 25 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step25-pending-attestation.md` sha256 {PACKET_SHA} preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; every pin below was parsed from that packet and re-verified against disk at packaging time).
- Criteria sources: boundary PLAN inline above (105-SRC-NATIVE-1..3 for this step, from 105-P1/105-T). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (direct CLR completion, fast/pending paths, both handoff orders, same-coroutine cross-thread resume 7+35=42, races, mixed synchronous prototype) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 25): .pdca/issue-104-105/rv1/step25/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 25 only; overlay pdca-coder (selected sections above). ONE executable synchronous slice: an isolated prototype accepts an actual .kolt function (Int parameters, a local value, Int result), emits generated LLVM IR and a native artifact, and a native call with runtime arguments yields the source function's result; a supported body edit at the same arguments changes both the generated computation and the native result; unsupported constructs are explicitly rejected with no silent stub. Task/suspension/await, CLR interop, the full Reader.ReadAsync() sample, suspension inference and migration are NOT accepted by this step. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104 artifacts unchanged.
- DO claims to judge — OBSERVED (from run logs, source-bound): (1) Prototype compiler `compiler/kolt_native.py` sha256 55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da is a general recursive-descent emitter over the documented subset (Int params/result, val/var locals, int literals, parentheses, unary +/-, binary + - *; output written only after full parse/check); verifier checks its source contains no sample names/per-fixture bodies/hard-coded expected results. (2) Source edit binding: v1 `val t = a * 3 + b; return t - 7` and v2 `val t = a * 5 + b; return t + 11` share the identical signature line `fun compute(a: Int, b: Int): Int {{`; generated IR differs in computation (v1 `mul i32 %a, 3` + `sub i32 %v2, 7`, sha256 76fb9f1363767a6e736862b9237b138461ca112dd2ce6be9986a7cb0f5de4450; v2 `mul i32 %a, 5` + `add i32 %v2, 11`, sha256 bf2f7bca83c992ef36d5a233c1becb891eaabe0ca5fff344a8bac786c8aa4b24); per variant `opt -passes=verify` exit 0, `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0, `llvm-nm` shows `T compute`, `llvm-objdump -d` disassembles `<compute>:`, gcc-linked generated host (symbol/arity parsed from the IR `define`) exit 0. (3) Native runtime results (independent-evaluator-recomputed by verifier): v1 at (7,5),(0,0),(-3,4),(10,-2),(123,456) = 19,-7,-12,21,818; v2 at the same arguments = 51,11,0,59,1082 — every fixed-argument result changes with the body edit, distinguishing source compilation from a ready-made stub or fixture-name kernel selection; v3 two-local generality probe = 40,32,-16 at (7,5),(-3,4),(10,-2); 13 native runs exit 0 total, plus a no-argument usage probe exit 2 recorded as expected-negative, not a success. (4) Refusals: five unsupported samples (suspend function, Task<Int> return, `.await()` member access, string literal, unknown name) each exit 1 with an `unsupported` diagnostic and no output .ll created (logs/unsupported-summary.log + per-sample compile logs). (5) Toolchain: pinned user-local LLVM 14.0.0 by absolute paths ($HOME/.local/llvm-14/usr/lib/llvm-14/bin/opt|llc|llvm-config|llvm-nm|llvm-objdump) with recorded `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, target x86_64-pc-linux-gnu, gcc 11.4.0 host link only; no install/download/sudo. Context7 (LLVM LangRef/llc) consulted before the emitter; its version caveat recorded, pinned `--version` logs govern. (6) Verify 128/128 PASS (logs/verify-step25.log sha256 08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa); compat + task-start PASS, backward-compatible (cumulative delta confined to .pdca/, 1076 tracked paths, 24 commits since a35bd10c25993937e578e981adc92c2c908fc7a4).
- Counters: Cycle N=25, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step25/). Step 24 closed N=24/r=1/n=1/3 @{HEAD} preserved (accepted diagnostic scope only, #105 whole NOT accepted, KSE0008/KSE0017/binding/suspension unverified, campaign not done); outgoing Step 24 writer ses_d47a6a95fffeQ2LM7S8s5wV62S idle/manual, no live handles. Step 25 opened by fresh sole writer {SES} against the primary-attested boundary pair sha256 8df4119afd8298dcc3569703845ae3ba620e44b6dad189a8bce9f3af04fc2517.
- Defect history: none for Step 25 (no prior CHECK/fix/recurrence in this step). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 25 slice; pins parsed from the pending packet and re-verified at packaging, plus post-packet bookkeeping scripts):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - observation-step25.md — subset boundary, actual .kolt sources, generated IR + controlled-edit diff, native results table, unsupported rejections, pinned toolchain/recipe, limits/non-claims.
  - logs/native-summary.log + logs/run-native-*.log (13 + noargs expected-negative), logs/compile-*.log, logs/opt-verify-*.log, logs/llc-*.log, logs/nm-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per run.
  - logs/unsupported-summary.log + logs/compile-u-*.log — 5 rejections (exit 1, `unsupported` diagnostic, no output artifact).
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes, recorded LD_LIBRARY_PATH, artifact provenance (incl. native executables build/native-v{1,2,3}).
  - logs/verify-step25.log — 128/128 PASS independent recomputation (independent .kolt evaluator, IR/host binding, refusal and compat checks); logs/compat-step25.log and logs/task-start-compat-step25.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step25.log — cp/cmp exits 0, both sha256 b9ab176a…43b7d32e, sizes 976103/976103, HEAD/branch recorded; pair attested above (literal).
  - do-report-step25.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route; no production-route claim is made); i32 wrapping arithmetic with argument sets far from overflow; the C host is generated from the emitted IR signature and performs no computation beyond argument parsing/printing; Task/suspension/await, CLR interop, generics, member access, calls and control flow remain unclaimed preserved requirements of #105; no end-to-end Reader.ReadAsync() native path is asserted by this slice.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text, "check.md incomplete"
    assert plan_text.rstrip() in text, "plan incomplete"
    assert ATTESTATION.rstrip() in text, "attestation missing"
    assert scout104.rstrip() in text, "scout104 incomplete"
    assert scout105.rstrip() in text, "scout105 incomplete"
    for s in coder_secs: assert s.rstrip() in text, s.splitlines()[0]
    assert PAIR_SHA in text and "105-SRC-NATIVE-1" in text and "19" in text and "51" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
