#!/usr/bin/env python3
"""Assemble Step 24 READY CHECK receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim +
PLAN-selected overlay sections verbatim + boundary PLAN verbatim +
unchanged complete #104/#105 scout originals verbatim + cycle brief.
Packaging only: verifies pair hashes/sizes/cmp, plan hash, frozen candidate
pins, original hashes and pending-packet end marker BEFORE writing; holds on
mismatch. Runs no product build/test and no reruns. Does not modify
status/counters/candidate/product. GitHub statuses inside the attestation
are provenance only, not a new grant."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step24"
OUT=STEP+"/check-receipt-step24-ready.md"
HEAD="65a4c180e8251d6e7321ae925b1e27329a9c28de"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step24-boundary.md"
PLAN_SHA="d2c0bf2f7daee840bf91f91dc8b5502236a0e617d5e289e7167a34868e99d0b0"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="d46f49cca366a6eb2b5f226e737fdd293544ce56289ffc76fce1098471a1fd2e"
PAIR_SIZE=938140
FREEZELOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step24.log"
FREEZELOG_SHA="3b667f3016a2344d6400a1a7319023d631d575e4af058724ba9dd0b65cf4973c"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47a6a95fffeQ2LM7S8s5wV62S")
ATTESTATION="""PRIMARY ATTESTATION — step-24 freeze checkpoint pair (N=24/r=1/n=1/3, first #105 step), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: d46f49cca366a6eb2b5f226e737fdd293544ce56289ffc76fce1098471a1fd2e (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step24.log`)
- cmp exit 0; sizes 938140/938140; mtimes 2026-12-27 21:38:26 +0500 / 21:38:29 +0500.
- Git: ahead 1 (step-23/#104-final local commit 65a4c180e, not pushed); only status file modified-uncommitted; no step-24 commit yet; no PR. Accepted #104 artifacts unchanged.
- GitHub statuses (user-approved this session, read-back verified by primary): #104 OPEN "In review" (IS_kgAI, category started) — handed over after full acceptance; #105 OPEN "In progress" (IS_kgAE, category started) — work started. No other online changes.

Attested: same current record accessible externally, byte-identical. Binds to d46f49cc…8471a1fd2e, superseding 9708bf5e… pair.

Proceed with independent CHECK of the frozen step-24 candidate (diagnostics on real Kolt samples with CLR Task<int>: 21 frontend runs performed; signature InteropProbe.Reader.ReadAsync(): Task<int> confirmed by metadata of the compiled fixture; confirmed frontend results separated from binding predictions; semantic-core DLL absent and `java -version` exit 127 recorded — JDK blocker stands; native execution NOT claimed — as reported). No commit before acceptance; no push/PR without fresh approval."""
PINS={
 "observation-step24.md":"e5aea46c671fb2995b6b1f978474d2aa90313f682ca5cde6b551c8ca466d7b9e",
 "do-report-step24.md":"6f1d41d6928ff90ee60f3bf562b80262be6a25d09d3d44400a1a129355c5ffc4",
 "check-packet-step24-pending-attestation.md":"7fe4a9a84730771472c8c853983dea9989e2a39547d9c378a4c6890b8a85fcb6",
 "samples/a-obtain-task.kolt":"70a5a511b1178975f0f9579696df1f03567d2ddf796ed33e13b8b301236ce290",
 "samples/b-await-seed.kolt":"722d633ea20cd3a63ee1b3191748f38606a8fdf94d897fa9228f1c71bca5d83c",
 "samples/b2-await-member.kolt":"5c9e66a55304acfca8ebb39f9a54d51967dbd4ed7bb67f9123dd029e10b26053",
 "samples/c-direct-caller.kolt":"e6b68741f3a40d14d67660d6e979bce2c80e384b795a004fca5889bd8081a3d4",
 "samples/d-generic-task-type.kolt":"841772d529ec781c2cfff6ea0a5a4c3945bb9002f3af12b7f7a61c2bd4a0c6f0",
 "samples/e-suspend-modifier.kolt":"b09c0b1f361c631076f82d0fd44fd88fbd03f12919f7184aa871aebbda10e979",
 "samples/p-proposed-syntax.kolt":"543f77c007b83d5b3acb8326bdf7a80f0a9682785165dd78c7a54348074479f9",
 "fixture/Reader.cs":"13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
 "fixture/InteropProbe.csproj":"652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1",
 "fixture/out/InteropProbe.dll":"6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
 "inspector/Program.cs":"a4ab7a8f73cfc06eb43b1d4a1d4b032f34e4415c29e17094cff9216a84ff46d9",
 "run_step24.py":"588bbe3a09a597dcac03e6f6a805ac804f64cfac917c4d8dcb5d581f69f7e299",
 "run_inspector2.py":"b365971c402c1e68a1e7828ceec7c0f9ea21e383ba6722c8d9cd39f9641d17d1",
 "verify_step24.py":"f63f65013ab50a6a11158738aa198cfe91056052fdcbf8902f19783bbd50dc7f",
 "collect_compat24.py":"431a079420da8d53fb18252efb780c53a40d75736eba8ed6db685d96e364640b",
 "open_status24.py":"265e5af38e0c12aa12f1d1576dadf59c9de9e6e42f2b0224eec127642868a078",
 "build_packet24.py":"8faa2bfe95339b91110b5c59b7452de06627a70da8640080ed5d8d940459a9db",
 "freeze_status24.py":"d56247044c4efac57ab979854d3ed4bcc83dc054d8f4756fd4557e1f3cba14c3",
 "copy_checkpoint_freeze24.py":"7cca384c5ec53e004793d1b8a1206f4fddbde2cd277ab0373af289528632af2c",
 "logs/verify-step24.log":"96cab8e0f6e1e29e0de948468ac5c0cbab6c727d3adcdd6d70e85ee9c6a339ad",
 "logs/verify-step24-first-failed.log":"5039ad0034945d21a779248a2460d4a4eace8a94bb322095389530a249ee0ad9",
 "logs/compat-step24.log":"59c714c13de89b9ac90816c0c1a77183e36d5527275cf6c22e438550dfd62ecf",
 "logs/task-start-compat-step24.log":"a6fc7841641285a0dc2d71dc9d53a2819c74672fc42a58006b3e0eee6a29cd2d",
 "logs/frontend-summary.log":"dbdbf309e25d081ef756224da68e803e6b060e964e3054c14fc6be754267dc53",
 "logs/metadata-inspector2.log":"60c3525e5ad5009b6f1f5bcccdafe6f9c9be20cdb5a16c7f9d21bda5ce7c3288",
 "logs/build-fixture.log":"a651e204bf5e346bfdb47c125a2d6bdf60d6e1de5ded667bc75ac297e3922b4e",
 "logs/env-compiler-identity.log":"e277e773624053c4b8cfa02b3a073e2fa3bb291bc6f5a8d138e71a9bd256d983",
}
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
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    for rel,h in REFS.items():
        p=os.path.join(WT,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"ref {rel}")
    pkt_lines=open(os.path.join(STEP,"check-packet-step24-pending-attestation.md"),encoding="utf-8").read().splitlines()
    if not pkt_lines or pkt_lines[-1]!="<!-- end CHECK handoff -->": errs.append("pending packet end marker")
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
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 24 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=24/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns. GitHub issue statuses named inside the attestation are provenance only and grant nothing (no commit/push/PR/publication authority derived from them).\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 24 boundary (complete, verbatim)\n\n")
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

- Receipt kind: Step 24 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step24-pending-attestation.md` sha256 7fe4a9a84730771472c8c853983dea9989e2a39547d9c378a4c6890b8a85fcb6 preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`).
- Criteria sources: boundary PLAN inline above (105-BASE-1..3 for this step, from 105-T/105-P1/105-D4). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (real Kolt-to-native, direct CLR completion, forced cross-thread resume 7+35=42, fast path, races, mixed sync prototype) — this diagnostic receipt neither narrows nor credits them, and is NOT a whole-goal CHECK.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/provisioning/remote/publication. Issue statuses in the attestation are read-back provenance only.
- Evidence root (Step 24): .pdca/issue-104-105/rv1/step24/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 24 only; overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible diagnostic report on the current compiler boundary for actual isolated Kolt samples against actual CLR declaration InteropProbe.Reader.ReadAsync(): Task<int>: obtain-alone / await-with-seed / direct-caller; last confirmed stage + first observable boundary per input; managed dll2klib GetAwaiter + bir2cir CLR state machines as managed support only; first gap + unknowns. NO native execution claim, NO CLR-only/C++ substitute, accepted #104 artifacts unchanged, no production/normal-build/existing-test changes, no provisioning.
- DO claims to judge — OBSERVED (from run logs, source-bound): (1) Fixture declaration by metadata: InteropProbe 1.0.0.0; Reader public static sealed; ReadAsync public static non-generic, 0 params; sig blob 00001512390108 = GENERICINST CLASS TypeRef-row14 Task`1 x I4 (logs/metadata-inspector2.log, logs/build-fixture.log). (2) Frontend CLI actually run, 21 runs (logs/frontend-summary.log + per-run logs): a-obtain-task exit0 accepted (simple-name CallExpr, inferred local, AST logged); b-await-seed exit1 KFE0002(5,27) call-on-non-name; b2-await-member exit0 accepted syntactically (MemberAccessExpr AST); c-direct-caller exit1 same single KFE0002(5,27) inside callee (direct call itself syntactically ordinary); d-generic exit1 KFE0002(3,20) generic type arguments; e-suspend exit1 KFE0002(3,1) function-modifier + (5,27); p-proposed exit1 KFE0002(4,32)+(5,27). frontend DLL sha256 906965ce6df28d8bf16a2b326b3a8066fee91180a4eeb5a5e1963f5c2fa022f2; frontend sources unchanged since task-start; `check` = parse+ownership only (KoltFrontend.cs CheckExecutable), no binding. (3) Environment for binder stage only: Kolt.Semantic.dll absent (exist False, test-s exit1, logs/env-compiler-identity.log); build.sh stage-0 needs Java (need_kotc); `java -version` argv recorded exit127 FileNotFoundError in this dispatch (logs/env-java-version.log) — scoped evidence about that stage, no provisioning performed.
- DO claims to judge — PREDICTED (labelled, source-bound, NOT run; must not be treated as observed): semantic binder would resolve the InteropProbe.Reader.ReadAsync import to a candidate with supported=false (ClrMetadata decode accepts only Int32/Boolean/Void returns) and refuse the call KSE0008 (AstBinder candidate.supported gate); b2 member access beyond IntArray.size would be KSE0017; suspension inference for function/direct caller absent in the slice (no suspend admitted, coroutines out-of-scope frontend-foundation:62, types Int/Boolean/Unit :33, CLR primitive signatures :36); target lowering not reached. Managed dll2klib GetAwaiter synthesis (Program.cs AddAwaitBridge) + bir2cir AwaitPlan/cold-core CLR state machines exist as managed support — not native support, not absence of managed await. First-gap order stated in observation §6 (observable binder → Task<T> signature/type → member-call forms → suspend semantics → native lowering) with unknowns.
- Counters: Cycle N=24, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step24/). Step 23 closed N=23/r=1/n=2/3 @{HEAD} preserved (accepted, separate full #104 gate accepted, campaign not done); outgoing Step 23 writer ses_d47be6d36ffepTo1w0gEMG56tR idle/manual, no live handles.
- Defect history: none for Step 24 (no prior CHECK/fix/recurrence in this step). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/GitHub-status/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 24 diagnostic):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - observation-step24.md — diagnostic report (fixture metadata decode, per-form observed stages/boundaries, syntax-vs-binding-vs-inference-vs-environment classification, managed-vs-native, first-gap order, unknowns, repro).
  - logs/frontend-summary.log + logs/run-frontend-{parse,ast,check}-*.log — 21 runs argv/exit/diagnostics/AST; samples/*.kolt pinned above.
  - logs/metadata-inspector2.log — TypeDef/MethodDef/TypeRef evidence; logs/build-fixture.log — fixture build exit0; logs/env-compiler-identity.log — frontend DLL identity + semantic DLL absence; logs/env-java-version.log — exit127 record.
  - logs/verify-step24.log — 80/80 PASS recomputation (hashes, blob decode, exits/diagnostics, AST shapes, source anchors, cumulative confinement); logs/verify-step24-first-failed.log — preserved 72/80 first pass (verifier/report wording only, candidate unchanged).
  - logs/compat-step24.log — backward-compatible vs HEAD PASS; logs/task-start-compat-step24.log — cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 PASS (1002 tracked paths, all .pdca/).
  - ../logs/external-checkpoint-copy-freeze-step24.log — cp/cmp exits 0, both sha256 d46f49cc…8471a1fd2e, sizes 938140/938140, HEAD/branch recorded; pair attested above (literal).
  - do-report-step24.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): binder KSE0008/KSE0017 and suspension-absence are source-predicted, not run-observed (executable unavailable without stage-0 JVM build, out of scope here; no provisioning); frontend check proves parse+ownership admission only, not binding; fixture returns already-completed Task.FromResult(35) and its body was never invoked by compiler runs (metadata-only inspection); controllable completion, pending/failure/cancellation, cross-thread resume, races, allocations and all executed #105 behaviour remain unclaimed and preserved for later steps; no end-to-end Kolt-to-native path is asserted.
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
    assert PAIR_SHA in text and "105-BASE-1" in text and "PREDICTED" in text and "NOT claimed" in text or "not claimed" in text.lower()
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True check_sections={len(coder_secs)+len(dotnet_secs)}")
    return 0
if __name__=="__main__": sys.exit(main())
