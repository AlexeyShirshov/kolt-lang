#!/usr/bin/env python3
"""Assemble Step 45 retrospective-ready packet: complete act.md
§Retrospective verbatim + exact Step 45 scope inputs only.
No check.md contract/overlay. Holds on candidate pin mismatch."""
import hashlib, re, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step45"
ACTMD = "/home/alex/.agents/skills/pdca/references/act.md"
OUT = STEP + "/retrospective-step45-ready.md"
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
    assert S("observation-step45.md") == "6edeaffaf622c5c4247ed57b654665df7252539e9d341aa9b90f0ff3ac995302", S("observation-step45.md")
    assert S("do-report-step45.md") == "12a8b848f7712fc7ac9d0a43123ca28dbd92a9b236f5e3cbe3717a27eb53dd2d", S("do-report-step45.md")
    assert S("check-packet-step45-pending-attestation.md") == "48dd9e716f9cc0b5fb83d7f4ca68a356214276f6f787ec6331dd19f316a244f4", S("check-packet-step45-pending-attestation.md")
    assert S("check-receipt-step45-ready.md") == "c7aa24fb52af8fb7dd87ce0fa114fadae6d992bcfcf45cc4833d6df71de2084a", S("check-receipt-step45-ready.md")
    packet = open(STEP + "/check-packet-step45-pending-attestation.md", encoding="utf-8").read()
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    assert len(pins) >= 12, len(pins)
    for rel, expected in pins:
        assert S(rel) == expected, (rel, S(rel), expected)
    retro = extract(ACTMD, "## Retrospective (mandatory, ACT)")
    gov1 = sha(WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md")
    gov2 = sha(WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md")
    gov3 = sha(WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md")
    acc = S("check-report-step45-accepted.md"); ind = S("check-independence-actual-runs-step45.md")
    scope = f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 {gov1}), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 {gov2}), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 {gov3}).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 45 only (batch-crossover slice of 105-S2, opened by separate PLAN decision after accepted Step 44 transition-overhead estimate); cycle N=45, plan revision r=1, attempt n=1/3 (accepted on first CHECK at n=1, no corrective rounds); overlay pdca-dotnet inheriting pdca-coder; criteria 105-CROSSOVER-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step45-boundary.md` sha256=236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2 (complete verbatim in check-receipt/check-packet files of this step).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=44→45 recorded by outgoing Step 44 writer ses_d461e7536ffeOKdhfr61lILsX2 before opening; Step 44 closed N=44/r=1/n=1/3 accepted only the separate ordinary round-trip transition-overhead estimate without forced GC (batch0 +8.181 ns/call [+6.250,+10.938] resolved, batch16 +0.733, batch256 inconclusive bounds; caller-loop comparability from frozen IL/objdump with residual bounded, stub/pinning/call-site inside the estimate); batch crossover, forced-GC conditions and full 105-S2 not established by Step 44; #105 whole NOT accepted, campaign NOT done; historical STOP/campaign retrospective preserved; Steps 1-44 history/counters preserved).
- DO result (pinned, frozen candidate): `observation-step45.md` sha256={S("observation-step45.md")}, `do-report-step45.md` sha256={S("do-report-step45.md")}. Two subseries over preallocated storage with the accepted-step recurrence. Series A headline (unstamped): IL kernel `timing/Program.cs` sha256={S("timing/Program.cs")} (IlKernel NoInlining, implflags 0x8) vs ordinary P/Invoke (no SuppressGCTransition anywhere, suppress-typeref-count=0 by executed metadata in both hosts; one call per loop per path in IL dump) to LLVM `src/kernel.ll` sha256={S("src/kernel.ll")} (non-comment body byte-identical to accepted Step 41) built to `build/kernel.o` sha256={S("build/kernel.o")} -> `build/libsyncbase45.so` sha256={S("build/libsyncbase45.so")}; same GC-thread plumbing in both modes (forced adds only GC.Collect(2, Forced, blocking, compacting)); sizes 0/16/256/4096/16384/65536, calls/rep 1000000/250000/40000/2000/500/125, 61 reps x 2 runs (122 reps/path/size/mode; completed batches/path 122000000/30500000/4880000/244000/61000/15250); identical rep boundaries start-to-return, warmup/setup/verify-mode outside intervals; glue pair median 21 ns (n=200000, <=0.168 ns/batch). Primary conservative quartile-difference Delta (native via P/Invoke minus managed/IL, ns/completed verified batch): control b0 +6.197 [+6.053,+6.300] resolved+, b16 +0.163 [-0.268,+0.615], b256 +1.168 [-6.605,+9.740], b4096 +6.962 [-218.425,+207.932] (per-run sign flip), b16384 +29.451 [-375.072,+385.787], b65536 +128.544 [-1245.898,+1281.760] (per-run flip) — all non-zero inconclusive; forced b0 +8.010 [+7.698,+8.339] resolved+, b16 -0.343 [-2.756,+1.569], b256 +0.757 [-24.986,+18.286], b4096 -132.707 [-443.737,+217.514], b16384 -513.258 [-1923.622,+688.572], b65536 -4680.120 [-10809.590,+455.412] — all non-zero inconclusive under the primary bound. Secondary sensitivity reported not claimed: paired intervals resolve + b0 both modes, + control b16/b256, - forced b65536 only; seeded bootstrap resolves + control b0/b16, - forced >=4096. Verify IL==PInvoke==Python model (x=1939088510 fnv=17200345779834422467), checkpoint mismatches 0; series A forced traces 3298/3306 suspend pairs == forcedCalls, reps overlapping inner windows 723/727 of 732, control pairs 0; alloc/gen observed deltas inside intervals only (control zero over 1464 rows, not a no-GC claim). Series B classification (stamped): `classify/Program.cs` sha256={S("classify/Program.cs")}, `src/kernel-stamped.ll` sha256={S("src/kernel-stamped.ll")} (body == accepted Step 42) -> `build/kernel_classify.o` sha256={S("build/kernel_classify.o")} + stamp.c -> `build/libgcprog45.so` sha256={S("build/libgcprog45.so")}; 60 traced runs (forced 3 reps, control 2 reps, per size/impl), per-batch start/end + progress stamps; verify managed==native==unstamped==Python model all sizes, determinism same (x,buffer) per size; forced confirmed windows per cell 124..520, native stamps strictly inside windows 0/0/2/708/11346/60783 by size (managed 0), uncertain=0 in all 60 runs at event widths <=1752 ns / clock widths <=41 ns (direct scan logs/diag-classify45.log), GC outside a batch never counted for it, control confirmed windows inside measured spans 0 (2 pairs outside spans on small sizes); overlap durations p50 0.52-0.60 ms pause-remainder dominated, descriptive class Deltas inconclusive; stampcost stamped slower x1.85 (batch16) to x1.05 (>=4096) both paths. verify45 35/35 PASS exit 0 (logs/verify-step45.log sha256={S("logs/verify-step45.log")}); compat per-step + cumulative vs a35bd10c PASS confined to .pdca/. First failures preserved (timing build v1 Clock base, timing.dll naming v2, classify analyzer footer assert) with no measurement data touched. Context7 (/dotnet/runtime GC.Collect/CollectionCount/Stopwatch) + codegraph C# search consulted before code; pinned LLVM14 absolute paths + LD_LIBRARY_PATH caveat, dotnet SDK 10.0.401/runtime 10.0.12, gcc 11.4.0, target x86_64-pc-linux-gnu, WSL2 Ryzen 7 5800HS nproc=8. Steps 26-44 artifacts and #104/#105 originals hash-checked unchanged; production untouched.
- CHECK (as returned, pinned verbatim): accepted `check-report-step45-accepted.md` sha256={acc} (ses_d46034f82ffe83QMOURp78lfFm; verdict `accepted` at N=45/r=1/n=1/3 on freeze pair adfa6574…cfe6d027d12: CROSSOVER-1 met (verify runs exit0 IL/native==model, no checkpoint mismatches, ordinary P/Invoke without suppression in both assemblies' metadata, 2928 series-A intervals allocation delta zero on measured managed thread, no calls in native kernel body, #62 differences documented), CROSSOVER-2 met (series A forced traces 3298/3306 pairs == forced calls; series B 60 traces classified per batch interval vs inner/outer windows, no uncertain overlaps at event width <=1752ns/clock <=41ns, control no confirmed windows inside measured intervals — explicitly not a no-ordinary-GC claim), CROSSOVER-3 met (verify45 exit0 35/35 recomputing all 12 size/mode cells at 122 reps/path; batch0 +6.197 [6.053,6.300] without forced and +8.010 [7.698,8.339] ns/batch with forced; all ten non-zero primary intervals include zero; batch0 is a call control, no interpolation), backward-compatible met (HEAD/task-start diffs exit0 confined to .pdca/, baseline 32 passed not full gate); one non-blocking confirmed remark on 105-CROSSOVER-3: the wording "paired/bootstrap" merges different results (forced paired quartile resolves only 65536, bootstrap from 4096) — method sensitivity, not a basis to claim crossover, primary conclusion stands; route CHECK->ACT).
- Independence (separate pinned record): `check-independence-actual-runs-step45.md` sha256={ind} (literal primary attestation over live host DB read-only: Executor ses_d460e5d8cffelGdlR1wV4Tp6fq pdca-executor opencode-go/muse-ember-1.1#max 83 records 0 errors; CHECK ses_d46034f82ffe83QMOURp78lfFm pdca-check openai/gpt-6.2-sol#high 14 records 0 errors; no alternate model/variant or failover — DO/CHECK independence satisfied on actuals).
- Counters/defect history: N=45/r=1/n=1/3 (opened n=1 by fresh sole writer ses_d460e5d8cffelGdlR1wV4Tp6fq against attested boundary pair e4acb13e…68558bd2; freeze pair adfa6574… attested). No CHECK defect keys (one non-blocking confirmed wording remark on paired/bootstrap sensitivity, no corrective attempt, candidate/counters unchanged); no evidence rounds. Pre-freeze DO dev failures recorded (timing build v1, dll naming v2, analyzer footer assert) with logs preserved; not candidate defects. Campaign defect history preserved in status; Steps 1-44 closed history preserved.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 45 record; current attested freeze pair sha256 adfa6574f6ac2be747c9cd5d99c75ec0a4cee6c10dd22f688bff5cfe6d027d12, cmp exit 0, 2159554/2159554); packets/receipts `check-packet-step45-pending-attestation.md` sha256={S("check-packet-step45-pending-attestation.md")}, `check-receipt-step45-ready.md` sha256={S("check-receipt-step45-ready.md")}; logs `analysis45-timing.json` sha256={S("logs/analysis45-timing.json")}, `analysis45-timing-summary.log`, `analysis45-classify.json` sha256={S("logs/analysis45-classify.json")}, `analysis45-classify-summary.log`, `bootstrap45.json`/`bootstrap45.log`, `verify-step45.log`, `compat-step45.log`, `task-start-compat-step45.log`, inspector-timing-host.log, inspector-classify-host.log, il-inspect-timing.log, il-inspect-classify.log, timing-verify logs, classify-verify logs, stampcost logs, `diag-classify45.log`, `external-checkpoint-copy-freeze-step45.log` sha256={S("logs/external-checkpoint-copy-freeze-step45.log")}; preserved failures `logs/first-failed/`.
- Acceptance scope/limits: accepted Step 45 covers ONLY the paired batch-crossover measurement with its negative result preserved (distinguishable positive Delta only at control batch0 in both modes — +6.197 ns/batch without forced GC, +8.010 with forced GC; all non-zero batch sizes inconclusive under the primary bound; crossover NOT established in either mode, NOT interpolated, no monotonicity claimed). It establishes NO exact crossover point or winning threshold, NO redefinition of transition overhead/native progress/callback delay, NO general causal GC effect, NO full 105-S2 acceptance, NO lend/lend mutable, NO eligibility, NO failure-path exception containment, NO concurrent ABA, NO cleanup under forced GC. It does NOT mark the campaign done (whole-goal CHECK and full 105-S2/#105 remain) and does not by itself select/open Step 46 (planner boundary decision after ACT closure). No step-45 commit exists yet (local autocommit only after this retrospective closes ACT, on experiment/104-105-native-async; push/PR require fresh user show+approve). No external checkpoint refresh in the ACT-opening dispatch.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
"""
    text = "# Retrospective packet (ready) — Step 45, N=45/r=1/n=1/3\n" + retro.rstrip() + "\n" + scope + "\n<!-- end CHECK handoff -->\n"
    assert text.splitlines()[-1] == "<!-- end CHECK handoff -->"
    assert retro.rstrip() in text
    assert "## Contract: pdca/references/check.md" not in text
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True retro_section_chars={len(retro)} pins_verified={len(pins)} acc={acc} ind={ind}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
