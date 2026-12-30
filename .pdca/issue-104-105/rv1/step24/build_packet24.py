#!/usr/bin/env python3
"""Assemble Step 24 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected overlay sections verbatim
(pdca-coder listed sections; pdca-dotnet listed sections) + boundary PLAN
verbatim + cycle brief. NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step24"
OUT=STEP+"/check-packet-step24-pending-attestation.md"
HEAD="65a4c180e8251d6e7321ae925b1e27329a9c28de"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step24-boundary.md"
PLAN_SHA="d2c0bf2f7daee840bf91f91dc8b5502236a0e617d5e289e7167a34868e99d0b0"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47a6a95fffeQ2LM7S8s5wV62S")
PINS={
 "observation-step24.md":"e5aea46c671fb2995b6b1f978474d2aa90313f682ca5cde6b551c8ca466d7b9e",
 "do-report-step24.md":"6f1d41d6928ff90ee60f3bf562b80262be6a25d09d3d44400a1a129355c5ffc4",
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
 "logs/verify-step24.log":"96cab8e0f6e1e29e0de948468ac5c0cbab6c727d3adcdd6d70e85ee9c6a339ad",
 "logs/verify-step24-first-failed.log":"5039ad0034945d21a779248a2460d4a4eace8a94bb322095389530a249ee0ad9",
 "logs/compat-step24.log":"59c714c13de89b9ac90816c0c1a77183e36d5527275cf6c22e438550dfd62ecf",
 "logs/task-start-compat-step24.log":"a6fc7841641285a0dc2d71dc9d53a2819c74672fc42a58006b3e0eee6a29cd2d",
 "logs/frontend-summary.log":"dbdbf309e25d081ef756224da68e803e6b060e964e3054c14fc6be754267dc53",
 "logs/metadata-inspector2.log":"60c3525e5ad5009b6f1f5bcccdafe6f9c9be20cdb5a16c7f9d21bda5ce7c3288",
 "logs/env-compiler-identity.log":"e277e773624053c4b8cfa02b3a073e2fa3bb291bc6f5a8d138e71a9bd256d983",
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
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!=PLAN_SHA: errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK packet — Step 24 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 24 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 24 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 24): .pdca/issue-104-105/rv1/step24/.
- Counters (from status): N=24, r=1, n=1/3; contract rv1. Step 23 closed N=23/r=1/n=2/3 @{HEAD} preserved (accepted, separate full #104 gate accepted, campaign not done); outgoing Step 23 writer ses_d47be6d36ffepTo1w0gEMG56tR idle/manual no live handles. Defect history for Step 24: none (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 24 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible diagnostic report on the current compiler boundary for actual isolated Kolt samples against actual CLR declaration InteropProbe.Reader.ReadAsync(): Task<int> (105-BASE-1..3): obtain Task alone, await with local seed, direct caller of awaiting function; last confirmed stage + first observable boundary per input distinguishing syntax/exact binding/suspension inference/target lowering/environment; managed dll2klib GetAwaiter + bir2cir CLR state machines as managed support only; first gap to close + unknowns. NO native execution claim, NO CLR-only/C++ substitute, accepted #104 artifacts unchanged, no production/normal-build/existing-test changes, no provisioning.
- Criteria sources: boundary PLAN inline above (105-BASE-1..3, from 105-T/105-P1/105-D4). Full original #105 text preserved (all 105-T/P/M/E/D/S, incl. real Kolt-to-native, direct CLR completion, forced cross-thread resume 7+35=42, fast path, races, mixed sync prototype) — this diagnostic step does not narrow or credit them.
- DO claims to judge: (1) Fixture declaration observed exactly by metadata (InteropProbe 1.0.0.0; Reader public static sealed; ReadAsync public static, 0 generic params; sig blob 00001512390108 = GENERICINST CLASS TypeRef-row14 Task`1 x I4). (2) Frontend CLI actually run (21 runs, per-run logs): a-obtain exit0 accepted; b-await exit1 KFE0002(5,27) call-on-non-name; b2-member exit0 accepted syntactically; c-direct exit1 same callee KFE0002; d-generic exit1 KFE0002(3,20); e-suspend exit1 KFE0002(3,1)+(5,27); p-proposed exit1 KFE0002(4,32)+(5,27). frontend check = parse+ownership only (no binding). (3) Semantic binder NOT run: Kolt.Semantic.dll absent (test-s exit1), stage-0 needs Java (build.sh need_kotc), java -version observed exit127/FileNotFound in this dispatch only as relevant environment evidence; no provisioning. Binder KSE0008 (unsupported Task<int> return decode; only Int32/Boolean/Void) and KSE0017 (member access beyond IntArray.size) are PREDICTED from exact sources and labelled as such, never as observed. (4) Suspension inference absent in slice (no suspend syntax admitted; coroutines out-of-scope frontend-foundation:62; types Int/Boolean/Unit :33; CLR primitive signatures :36) — direct caller gets no suspension. (5) Managed GetAwaiter (dll2klib AddAwaitBridge) + bir2cir AwaitPlan cold-core = managed CLR support, not native, not absence of managed await. (6) Verify 80/80 PASS after preserved first-failed 72/80 (wording); compat + task-start PASS (backward-compatible, delta confined to .pdca/).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step24.md — diagnostic report (fixture metadata decode, per-form stages/boundaries, predicted-vs-observed separation, managed-vs-native, first-gap order, unknowns, repro).
  - logs/run-frontend-*.log (21) + logs/frontend-summary.log — argv/exit/diagnostics/AST per sample.
  - logs/metadata-inspector2.log, logs/build-fixture.log, logs/env-compiler-identity.log, logs/env-java-version.log — declaration identity, compiler/environment identities.
  - logs/verify-step24.log — 80/80 PASS; logs/verify-step24-first-failed.log — preserved 72/80 first pass (wording mismatches in verifier/report, samples unchanged).
  - logs/compat-step24.log, logs/task-start-compat-step24.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - do-report-step24.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO. Binder conclusions labelled PREDICTED must be judged as unverified-by-run unless CHECK obtains binder evidence through its route.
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
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True check_sections={len(coder_secs)+len(dotnet_secs)}")
    return 0
if __name__=="__main__": sys.exit(main())
