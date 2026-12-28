#!/usr/bin/env python3
"""Assemble Step 48 retrospective-ready packet: complete act.md
§Retrospective verbatim + exact Step 48 scope inputs only.
No check contract/overlay texts. Holds on candidate pin mismatch."""
import hashlib, re, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step48"
ACTMD = "/home/alex/.agents/skills/pdca/references/act.md"
OUT = STEP + "/retrospective-step48-ready.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def extract(path, heading):
    lines = open(path, encoding="utf-8").read().splitlines()
    lvl = len(heading) - len(heading.lstrip("#")); start = None
    for i, ln in enumerate(lines):
        if ln.rstrip() == heading:
            start = i; break
    assert start is not None, heading
    out = [lines[start]]
    for ln in lines[start + 1:]:
        if ln.startswith("#") and len(ln) - len(ln.lstrip("#")) <= lvl:
            break
        out.append(ln)
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"
def S(rel):
    return sha(STEP + "/" + rel)
def main():
    assert S("observation-step48.md") == "993d80d4c3937b7b280854fd0431f40abde162c215552756404d070f0b7b0108", S("observation-step48.md")
    assert S("do-report-step48.md") == "5fee837df06f19be4722e3e7ee45bd856b5bda3178bba39980ef9a56c5be65b4", S("do-report-step48.md")
    assert S("check-packet-step48-pending-attestation.md") == "4b36f565955a5a9b7d6ed24d30aefdb82d0bff820ecb029dfa1b5cae2c8081fd", S("check-packet-step48-pending-attestation.md")
    assert S("check-receipt-step48-ready.md") == "785f943b649d8628c47a3579d5caff1ad7254ca67c0b687e34874a9a82db23b0", S("check-receipt-step48-ready.md")
    assert S("freeze_status48.py") == "aff92fba64f32d55c04116c16d72f1c0cdc2f29a86b0669c450d3b8157dd8ea9", S("freeze_status48.py")
    packet = open(STEP + "/check-packet-step48-pending-attestation.md", encoding="utf-8").read()
    assert packet.count("- freeze_status48.py MISSING") == 1
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    assert len(pins) >= 12, len(pins)
    for rel, expected in pins:
        assert S(rel) == expected, (rel, S(rel), expected)
    retro = extract(ACTMD, "## Retrospective (mandatory, ACT)")
    gov1 = sha(WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md")
    gov2 = sha(WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md")
    gov3 = sha(WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md")
    acc = S("check-report-step48-accepted.md"); ind = S("check-independence-actual-runs-step48.md")
    scope = f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 {gov1}), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 {gov2}), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 {gov3}).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 48 only (one minimal documented compiler-applied eligibility rule 105-S4 for the isolated synchronous Kolt prototype, applied to factual inputs including a semantic variant), cycle N=48, plan revision r=1, attempt n=1/3 (accepted on first CHECK at n=1, no corrective rounds); overlay pdca-dotnet inheriting pdca-coder; criteria 105-ELIGIBILITY-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step48-boundary.md` sha256=1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e (complete verbatim in ready/packet files of this step).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=47→48 recorded by outgoing Step 47 writer ses_d45ee0a58ffeRttJZlVzrjVa5U before opening; boundary pair attested sha256 6c65852c…; Step 47 closed N=47/r=1/n=1/3 accepted only one reproducible failure scenario — controlled callback exception caught on the managed side, native received explicit ABI sentinel -2147483647 with no success branch and no unwinding through the C ABI for this call, exactly one caller failure after native return, rooted handle freed exactly once; containment NOT generalized to other exceptions, missing-callback/acquire-denied paths, whole-Int sentinel collision-freedom or forced-GC cleanup; Step 40 showed one sample boundary with explicit adapter but did not establish eligibility-rule application to other inputs; #105 whole NOT accepted, campaign NOT done; historical STOP/campaign retrospective preserved; Steps 1-47 history/counters preserved).
- DO result (pinned, frozen candidate): `observation-step48.md` sha256={S("observation-step48.md")}, `do-report-step48.md` sha256={S("do-report-step48.md")}, rule doc `eligibility-rule-105-S4.md` sha256={S("eligibility-rule-105-S4.md")}. Rule 105-S4 (R1 only Int types native-eligible; R2 native Int arithmetic/val/return/same-program @native calls; R3 managed calls only as labelled ADAPTER_ROUTE to the exact verified InteropProbe.SyncProbe.Adjust(int):int via generated @kolt_mixed_adjust_transition stub + generated CallbackAdapter, the operation itself never presented as native-eligible; R4 region call boundaries) is applied by successor compiler `compiler/kolt_eligibility_native.py` sha256={S("compiler/kolt_eligibility_native.py")} (parser accepts qualified calls/type names as syntax; check_eligibility runs before metadata binding/emission; nothing written on rejection) to: original `samples/mixedsync.kolt` sha256={S("samples/mixedsync.kolt")} (byte-identical to accepted Step 40 sample; seeds 7->49, 0->7, traceCalls=5, RESULT=OK) and semantic variant `samples/variant.kolt` sha256={S("samples/variant.kolt")} (variantKernel/scaleHelper, Adjust(seed + 2), helper(mid) - 7; seeds 5->82, 10->142, traceCalls=7), with identical bound-adapter decisions (capability JSONs + IR comments; variant IR add2->transition->scaleHelper->sub7) distinguishing the rule from one-file/template recognition. Generated stubs are used in execution: LINK1->stage1->transition stage10->adapter ENTER arg->fixture Adjust RETURN mid->adapter RETURN->stage11->kernel continuation stage2 consuming mid->stage3/LINK5 result in all 4 runs (exit 0, stderr empty); rooted handle acquired before call, cleared and freed exactly once before exit. Metadata descriptor `build/metadata-descriptor.json` sha256={S("build/metadata-descriptor.json")} binds Adjust blob 00010808 from the actual fixture dll; fixture `fixture/SyncProbe.cs` sha256={S("fixture/SyncProbe.cs")} also declares the real but unbound Triple(int)=value*10+9 (never executed, invocations=0). Rejected variant `samples/rejected-triple.kolt` sha256={S("samples/rejected-triple.kolt")} (@native kernel calling SyncProbe.Triple whole-val) exits 1 with ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter boundDeclaration=InteropProbe.SyncProbe.Adjust(int):int, no `unsupported syntax` (eligibility reached), and zero outputs (no IR/capability/generated managed source, hence no bypassing native path); @native marking alone does not authorize it. Probes 9/9 exit 1 no outputs (String type, unannotated, managed-region Adjust, nested Adjust as ELIGIBILITY_REJECT; unknown-call/await unsupported; tampered/no descriptor refused); usage exit 2 x4. verify48 182/182 PASS exit 0 (logs/verify-step48.log sha256={S("logs/verify-step48.log")}); compat per-step + cumulative vs a35bd10c PASS confined to .pdca/. Pre-freeze DO failures preserved: runner1 variant traceCalls/helper-stage expectations RESULT=FAIL (logs/first-failed/runner1/, candidate unchanged in substance), verify1 markdown-substring accounting 181/182 (logs/first-failed/verify1.log). Context7 (/dotnet/runtime GetFunctionPointerForDelegate, GCHandle; no new APIs beyond Steps 40/47) consulted before code; codegraph semantic C# search consulted (new isolated code not in index; semantics by compiler+inspector+IL+execution); pinned LLVM14 absolute paths + LD_LIBRARY_PATH caveat, dotnet SDK 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu. Steps 26-47 artifacts and #104/#105 originals hash-checked unchanged; production untouched.
- CHECK (as returned, pinned verbatim): accepted `check-report-step48-accepted.md` sha256={acc} (ses_d45d8bf22ffeu77ucwdjaGbCav; verdict `accepted` at N=48/r=1/n=1/3 on freeze pair 13baead6…2808017f1: 105-ELIGIBILITY-1 met (rule defines permitted types/operations/call boundaries; original and semantic variant compile exit 0; ADAPTER_ROUTE separated from native code in decisions; variant IR reflects seed+2 argument, scaleHelper call and different arithmetic — application of the rule, not an unchanged template; observation §§0–3, compile logs, verify lines 43–89), 105-ELIGIBILITY-2 met (fixture metadata distinguishes exact Adjust declaration from same-shaped Triple; IL confirms generated ordinary Cdecl P/Invoke; four EligibilityHost runs exit 0 through generated stub+adapter with the returned Adjust value entering the native continuation — 7->49, 0->7, 5->82, 10->142; tampered/missing descriptors refused before generation), 105-ELIGIBILITY-3 met (rejected-triple compile exit 1 ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter — eligibility-boundary refusal, not parser error and not runtime missing-callback; no IR/capability/managed outputs; all 9 expected-negative probes exit 1 without outputs), backward-compatible met (HEAD/task-start comparisons exit 0 confined to .pdca/, no production/build/existing-test changes; verify48 182/182; starting 32 passed is not a new run or full gate); no blocking candidate defects confirmed (first failed variant run preserved: result 82 was correct, the counter check missed the two scaleHelper events, final traces check both separately); high confidence for the checked synchronous inputs on the frozen x86-64/LLVM14/.NET 10.0.401 environment; route CHECK->ACT).
- Independence (separate pinned record): `check-independence-actual-runs-step48.md` sha256={ind} (literal primary attestation over live host DB read-only: Executor ses_d45df03d5ffeIlidkuTcKNWwIc pdca-executor opencode-go/muse-ember-1.1#max 86 records 0 errors; CHECK ses_d45d8bf22ffeu77ucwdjaGbCav pdca-check openai/gpt-6.2-sol#high 16 records 0 errors; no alternate model/variant or failover — DO/CHECK independence satisfied on actuals).
- Counters/defect history: N=48/r=1/n=1/3 (opened n=1 by fresh sole writer ses_d45df03d5ffeIlidkuTcKNWwIc against attested boundary pair 6c65852c…; freeze pair 13baead6… attested; ready receipt sha256={S("check-receipt-step48-ready.md")}). No CHECK defect keys (accepted on first CHECK at n=1, no corrective rounds, no candidate defects confirmed); no evidence rounds. Pre-freeze DO dev failures recorded (runner1 variant trace expectations, verify1 verifier accounting) with logs preserved; not candidate defects. Campaign defect history preserved in status; Steps 1-47 closed history preserved.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 48 record; current attested freeze pair sha256 13baead64713e863b153376d5728a7e453add8be521edc655fb346c2808017f1, cmp exit 0, 2290824/2290824); packets/receipts `check-packet-step48-pending-attestation.md` sha256={S("check-packet-step48-pending-attestation.md")}, `check-receipt-step48-ready.md` sha256={S("check-receipt-step48-ready.md")}; logs `verify-step48.log` sha256={S("logs/verify-step48.log")}, `compat-step48.log`, `task-start-compat-step48.log`, metadata/inspector/IL logs per mode, generated-managed-source logs, nm logs, compile-probe logs, unsupported-summary.log, `external-checkpoint-copy-freeze-step48.log` sha256={S("logs/external-checkpoint-copy-freeze-step48.log")}; run logs `runs/run-original-seed7.log`, `runs/run-original-seed0.log`, `runs/run-variant-seed5.log`, `runs/run-variant-seed10.log`, usage logs; preserved failures `logs/first-failed/`. Pin disclosure: the frozen packet's pin for `freeze_status48.py` reads MISSING (script written after the packet builder ran); the actual final freeze script hash is bound in the ready receipt LIMITS (sha256={S("freeze_status48.py")}, verified live at ready packaging and here), the packet itself unchanged.
- Acceptance scope/limits: accepted Step 48 covers ONLY rule 105-S4 as applied to the exercised inputs/subset (original sample + semantic variant; one bound adapter Adjust in whole-val shape; synchronous single process/thread on the frozen build): permitted operations/types/call boundaries are documented and compiler-applied; the permitted managed call passes only through the explicit adapter to the exact CLR declaration with generated stubs executed and the native continuation receiving the expected result; the unsupported Triple operation is rejected at the eligibility boundary (reached, not parser/missing-callback) with no native outputs. It establishes NO general automatic partitioner, NO other adapters, NO Step 47 containment generalization to other exceptions, NO whole-Int sentinel non-collision, NO missing-callback/acquire-denied execution, NO static ownership, NO concurrent ABA, NO cleanup under forced GC. It does NOT mark the campaign done (whole-goal CHECK and remaining #105 requirements remain) and does not by itself select/open Step 49 (planner boundary decision after ACT closure). No step-48 commit exists yet (local autocommit only after this retrospective closes ACT, on experiment/104-105-native-async; push/PR require fresh user show+approve). No external checkpoint refresh in the ACT-opening dispatch.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
"""
    text = "# Retrospective packet (ready) — Step 48, N=48/r=1/n=1/3\n" + retro.rstrip() + "\n" + scope + "\n<!-- end CHECK handoff -->\n"
    assert text.splitlines()[-1] == "<!-- end CHECK handoff -->"
    assert retro.rstrip() in text
    assert "## Contract: pdca/references/check.md" not in text
    assert "pdca-coder SKILL.md" not in text and "pdca-dotnet SKILL.md" not in text
    assert "check.md" not in retro
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True retro_section_chars={len(retro)} pins_verified={len(pins)} acc={acc} ind={ind}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
