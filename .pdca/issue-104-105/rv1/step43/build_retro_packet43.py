#!/usr/bin/env python3
"""Assemble Step 43 retrospective-ready packet: complete act.md
§Retrospective verbatim + exact Step 43 scope inputs only.
No check.md/overlay. Holds on candidate pin mismatch."""
import hashlib, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step43"
ACTMD="/home/alex/.agents/skills/pdca/references/act.md"
OUT=STEP+"/retrospective-step43-ready.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(path,heading):
    lines=open(path,encoding="utf-8").read().splitlines()
    lvl=len(heading)-len(heading.lstrip("#")); start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading: start=i; break
    assert start is not None, heading
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#") and len(ln)-len(ln.lstrip("#"))<=lvl: break
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
def S(rel): return sha(STEP+"/"+rel)
def main():
    assert S("observation-step43.md")=="a61a1d3d86cef80872129a53ae377af50d0778369ab23cd5bc1f29efc34e5f6d", S("observation-step43.md")
    assert S("do-report-step43.md")=="1fee19a3639f4031d788b9043c9dc714290a01b1c6f0b02dd9cf831fabca13af", S("do-report-step43.md")
    assert S("compiler/kolt_callback_native.py")=="e8e4bcaea129aa17fa8dc23ebcf9aede840c45ce0b485a70f69f83fc70e6fc20", S("compiler/kolt_callback_native.py")
    assert S("bridge/bridge.c")=="ff26cd143b6647f7f02d6d678d5ec2d3521d654c600c3470de249889529fe526", S("bridge/bridge.c")
    assert S("host/Program.cs")=="679631bb8f7dc8651cae1bf71bcd2de7f70ef38107bcc8b3c82f4317bec46d2c", S("host/Program.cs")
    assert S("build/mixedsync.ll")=="27383161967886ffe4d529793b93514ba58e542013354f7e08170eb41935abba", S("build/mixedsync.ll")
    assert S("build/libcallbacksync.so")=="ee3d4ebcf0180e9f034dec90fd837f506b149779619ae82fac7e51c735d57304", S("build/libcallbacksync.so")
    assert S("build/generated/ManagedCaller.cs")=="41cc99cd264d47812246f7221e748723a05eebadb3601cd8505789257d13c8ca", S("build/generated/ManagedCaller.cs")
    assert S("logs/analysis43.json")=="10ee4682dcbc04cda4dd9c67855ec878eccd686c97283e876c31855d86695407", S("logs/analysis43.json")
    assert S("logs/verify-step43.log")=="9d1555f2937980add173d511375e79a2ee4bc60bb3ee7f2b25dff3226db995c9", S("logs/verify-step43.log")
    assert S("check-packet-step43-pending-attestation.md")=="452855ffa8d31448e600af2470b532b7a28a80f030cb3c55b73fe55ca404bd76", S("check-packet-step43-pending-attestation.md")
    assert S("check-receipt-step43-ready.md")=="3a80b3e77105494a92f195faf7c0e871dfdfb42ee9adea9b0977320e918f52fd", S("check-receipt-step43-ready.md")
    retro=extract(ACTMD,"## Retrospective (mandatory, ACT)")
    gov1=sha(WT+"/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md")
    gov2=sha(WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md")
    gov3=sha(WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md")
    acc=S("check-report-step43-accepted.md"); ind=S("check-independence-actual-runs-step43.md")
    scope=f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 {gov1}), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 {gov2}), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 {gov3}).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 43 only (one paired 105-S2 callback-entry-delay series slice of #105, opened by separate PLAN decision after accepted Step 42 forced-GC/native-progress series); cycle N=43, plan revision r=1, attempt n=1/3 (accepted on first CHECK, no corrective attempts); overlay pdca-dotnet inheriting pdca-coder; criteria 105-CALLBACK-TIME-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step43-boundary.md` sha256=aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7 (complete verbatim in check-receipt/check-packet files of this step).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=42→N=43 recorded by outgoing Step 42 writer before opening; Step 42 closed N=42/r=1/n=2/3 accepted only the paired forced-GC/native-progress series — 51206 strictly-internal marks in 425/444 windows, median strict lower bound 27392 iterations/pause, managed control 0/449, comparable control intervals; exact iteration counts and pause-edge work not established; callback entry delay not measured: Step 40 chain confirmed functionally only and Step 41 +5.943 ns/call is not a reverse P/Invoke measurement; #105 whole NOT accepted, campaign NOT done; historical STOP/campaign retrospective preserved).
- DO result (pinned): `observation-step43.md` sha256={S("observation-step43.md")}, `do-report-step43.md` sha256={S("do-report-step43.md")}. Candidate at acceptance: same Kolt-generated chain in both series (sample `samples/mixedsync.kolt` sha256={S("samples/mixedsync.kolt")} byte-identical to accepted Step 40; successor compiler `compiler/kolt_callback_native.py` sha256={S("compiler/kolt_callback_native.py")} generates managed caller + native kernel + transition stub stamping CLOCK_MONOTONIC attempt immediately before the reverse call into a per-thread TLS slot, generated caller quiet; bridge `bridge/bridge.c` sha256={S("bridge/bridge.c")}; fixture quiet SyncProbe copy bound by descriptor blob 00010808; host `host/Program.cs` sha256={S("host/Program.cs")}); IR `build/mixedsync.ll` sha256={S("build/mixedsync.ll")} -> `build/libcallbacksync.so` sha256={S("build/libcallbacksync.so")}; generated caller `build/generated/ManagedCaller.cs` sha256={S("build/generated/ManagedCaller.cs")}; ordinary P/Invoke Cdecl without SuppressGCTransition per executed metadata; measured callback a real reverse P/Invoke with Stopwatch.GetTimestamp() as first callback action; identical seed=7 workload/result 49 in both modes (verify seed7/seed1000 + stage order 1,10,11,2,3 PASS). Measurement construction history (preserved, non-candidate failures): v1 single-thread count=2000 phase too short (~2 forced collects/run, 0 confirmed); v2 single-thread count=100000 — blocked attempts stamp 5-12us BEFORE SuspendEEStop (diag43.py), a single caller thread cannot stamp strictly inside a pause because it blocks inside its in-flight call; v3 16 workers + mutex slot resolver inside the stub serialized/polluted the interval (baseline p50 325ns, 1 confirmed of 1135 pairs); v4 current 32 workers + lock-free TLS slot resolved before the stamp. Final series: 5 reps x {{control,forced}}, 1000ms phases, warmup 256/worker, pair storage rule worker-local delay>2000ns or systematic 1-in-997 with totalCalls denominator asserted via fixtureDelta; forced blocking confirmed by 881 SuspendEEStop->RestartEEStart pairs and gen deltas == forcedCalls per run ([172,183,183,176,167]); guaranteed inner windows [begin+ehi, restart+elo] via 32 anchors (event width <=1577ns), clock calibration width <=40ns; 229 attempts with whole attempt interval strictly inside inner windows across 153 pauses, 16 edge-uncertain counted separately never as overlap; confirmed-in-pause entry delay p50 16847124 ns (min 198164, p99 185009571, max 250105515, n=229) with entry-after-inner-end p50 16214317 ns reported honestly (post-restart entry under 32-thread load dominates; not equated to remaining pause, no causal GC-effect estimate for an arbitrary call); control 0 suspend pairs, gen deltas observed [0,0,0]x5 (spans only, not no-GC claim), baseline sample p50 128 ns (n=58735 of 58648617); instrumentation stamp() p50 23.646815 ns/op, Stopwatch p50 23.160129 ns/op by stampcost; verifier 54/54 PASS exit 0 (`logs/verify-step43.log` sha256={S("logs/verify-step43.log")}), compat per-step + cumulative vs a35bd10c PASS confined to .pdca/. Steps 26-42 artifacts and #104/#105 originals hash-checked unchanged; production untouched.
- CHECK report (as returned, pinned verbatim): accepted `check-report-step43-accepted.md` sha256={acc} (ses_d4626c70bffearEgvi1qs7e2Tp; verdict `accepted` at N=43/r=1/n=1/3 on attested freeze pair 2e05842b…41cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52: CALLBACK-TIME-1 met (executed assembly: generated ordinary Cdecl entry without SuppressGCTransition, real reverse-P/Invoke registration, timestamp first in callback; host-verify stages/results; one build/workload/warmup both series; #62 differences in observation §2), CALLBACK-TIME-2 met (881 suspend pairs, per-run gen deltas == forced collections; recomputation confirms 229 attempts in 153 windows with whole uncertainty interval strictly inside, 16 edge excluded; GC.Collect call boundaries never used as pause boundaries), CALLBACK-TIME-3 met (analysis summary: confirmed p50 16847124 ns n=229, control baseline sample p50 128 ns n=58735 of 58648617, clock width <=40ns, event <=1577ns, stamp controls ~23-24ns/op, verify43 54/54 exit 0, all 10 traced runs exit 0); non-blocking remarks (run.log headers say workers=16 while process reports and IL confirm 32 workers; IL shows array allocation when storing a pair AFTER the measured interval, results do not prove zero allocations across all plumbing); confidence high for observed overlap/delays of stored pairs on this host only; NO causal GC-effect estimate for an arbitrary call (forced subset selected by pause overlap; much delay after RestartEEStart; 120 vs 128 ns baseline difference not established as an effect); control not declared GC-free; route CHECK→ACT, local autocommit per PLAN, no remote actions).
- Independence (separate pinned record): `check-independence-actual-runs-step43.md` sha256={ind} (literal primary attestation over live host DB read-only: Executor ses_d462f9d77ffeoZ7pZMCW7OhLrW pdca-executor opencode-go/muse-ember-1.1#max 116 records 0 errors; CHECK ses_d4626c70bffearEgvi1qs7e2Tp pdca-check openai/gpt-6.2-sol#high 12 records 0 errors; no alternate model/variant or failover — independence satisfied on actuals).
- Counters/defect history: N=43/r=1/n=1/3 (opened n=1 by fresh sole writer ses_d462f9d77ffeoZ7pZMCW7OhLrW against attested boundary pair ac952d08…; freeze pair 2e05842b… attested by primary, cmp exit 0, 2065284/2065284). No CHECK defect keys (accepted at n=1, no corrective attempts). Pre-freeze DO dev failures recorded with logs preserved (first-failed-v1/v2/v3 measurement constructions, verify firstpass); they are not candidate defects. Campaign defect history preserved in status; Steps 1-42 closed history preserved.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 43 record; current attested pair sha256 2e05842bd081bf341cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52, cmp exit 0, 2065284/2065284); packets/receipts `check-packet-step43-pending-attestation.md` sha256={S("check-packet-step43-pending-attestation.md")}, `check-receipt-step43-ready.md` sha256={S("check-receipt-step43-ready.md")}; logs `analysis43.json` sha256={S("logs/analysis43.json")}, `analysis43-summary.log`, `verify-step43.log`, `compat-step43.log`, `task-start-compat-step43.log`, `host-verify.log`, `stampcost-1..3.log`, inspector/metadata/IL logs, `unsupported-summary.log`, `external-checkpoint-copy-freeze-step43.log` sha256={S("logs/external-checkpoint-copy-freeze-step43.log")}; preserved failures `logs/first-failed-v1|v2|v3/`, `logs/first-failed/verify43-firstpass.log`, `diag43.py`.
- Acceptance scope/limits: accepted Step 43 covers ONLY the paired callback-entry-delay series on this host (32-worker 1000ms phases, disclosed pair-storage sampling, this runtime): 229 attempts strictly inside guaranteed forced-GC pauses with attempt→entry delays, control baseline sample, clock/stampcost limits stated. It establishes NO causal GC-effect estimate for an arbitrary call, no isolated transition-overhead price, no batch crossover, no lend/lend mutable, no eligibility, no failure-path exception containment, no concurrent cleanup safety under GC, no ABA; entry-after-restart dominates the confirmed delays and the 120-vs-128 ns baseline difference is not established as an effect; 105-S2 as a whole and #105 whole remain open. It does NOT mark the campaign done (whole-goal CHECK remains) and does not by itself select/open Step 44 (planner boundary decision after ACT closure). No step-43 commit exists yet (local autocommit only after this retrospective closes ACT, on experiment/104-105-native-async; push/PR require fresh user show+approve). No external checkpoint refresh in the ACT-opening dispatch.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
"""
    text="# Retrospective packet (ready) — Step 43, N=43/r=1/n=1/3\n"+retro.rstrip()+"\n"+scope+"\n<!-- end CHECK handoff -->\n"
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert retro.rstrip() in text
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert "## Contract: pdca/references/check.md" not in disk
    assert "Overlay contract" not in disk
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True retro_section_chars={len(retro)}")
    return 0
if __name__=="__main__": sys.exit(main())
