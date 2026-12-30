#!/usr/bin/env python3
"""Assemble Step 17 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step17-ready.md")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(text):
    lines=text.splitlines(keepends=True)
    start=next(i for i,l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end=len(lines)
    for j in range(start+1,len(lines)):
        if lines[j].startswith("## "): end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    section=extract(open(ACT_MD,encoding="utf-8").read())
    R=lambda *a: sha(os.path.join(*a))
    refs={
      "plan":R(ROOT,"plan-step17-boundary.md"),
      "do":R(STEP,"do-report-step17.md"),
      "obs":R(STEP,"observation-step17.md"),
      "obs_n1":R(STEP,"observation-step17-n1-superseded.md"),
      "dorep_n1":R(STEP,"do-report-step17-n1-superseded.md"),
      "gen":R(STEP,"src/gen17.cpp"), "host":R(STEP,"src/host.cpp"),
      "pre":R(STEP,"ir/pre-lowering.ll"), "post":R(STEP,"ir/post-lowering.ll"),
      "o0o":R(STEP,"build/run-001/o0.o"), "o2o":R(STEP,"build/run-001/o2.o"),
      "verdict":R(STEP,"check-report-step17-accepted.md"),
      "verdict_r1":R(STEP,"check-report-step17-r1.md"),
      "indep":R(STEP,"check-independence-actual-runs-step17.md"),
      "ready":R(STEP,"check-receipt-step17-recheck-ready.md"),
      "handoff":R(STEP,"check-receipt-step17-recheck-handoff-ready.md"),
      "ready1":R(STEP,"check-receipt-step17-ready.md"),
      "packet":R(STEP,"check-packet-step17-pending-attestation.md"),
      "taskstart":R(STEP,"logs/task-start-compat-step17.log"),
      "verify":R(STEP,"logs/verify-step17.log"),
      "run001":R(STEP,"logs/run-step17-run-001.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 17, N=17/r=1/n=2/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 17 only; cycle N=17, plan revision r=1, CORRECTIVE attempt n=2/3 (first attempt n=1/3 produced the original candidate); overlay pdca-coder; criteria 104-INDIRECT-MATRIX-1..4 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step17-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step17-recheck-ready.md sha256={refs['ready']} and in the source-bound handoff sha256={refs['handoff']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=16→N=17 recorded by outgoing Step 16 writer ses_d484ed11affeCbGBy5MbeHk0pF before opening; historical STOP/campaign retrospective preserved).
- DO result incl. corrective attempt (pinned): `do-report-step17.md` sha256={refs['do']} (generator src/gen17.cpp sha256={refs['gen']}; host src/host.cpp sha256={refs['host']}; pre/post IR sha256={refs['pre']}/{refs['post']}; O0 = opt default<O0> + llc -O0 into build/run-001/o0.o sha256={refs['o0o']}, O2 = opt default<O2> + llc -O2 into o2.o sha256={refs['o2o']}; identical host builds both variants; 8 executions per run direct/indirect x small/large, fixture 20 bytes seed=67 offset 0, warmup 20 + measured 100; runs 001–003 321/321 PASS each; verify 37/37; wrong-seed probe 15/15; compat + task-start-compat PASS; evidence-tooling first failures preserved (gen probes, runner 307/321 x3 — candidate unchanged at runner fix). CORRECTIVE attempt n=2 (first fix for 104-INDIRECT-MATRIX-3/retained-state-attribution): ONLY comparative-report attribution corrected in observation-step17.md sha256={refs['obs']} (source-IR %expected/live.acc vs physical frame fields seed + raw adapter_live_word results vs rematerialization in .resume at O0/O2) and unsupported .cleanup-merge language withdrawn (absence of separate body at O2 confirmed, merger not claimed), + do-report binding; previous n=1 snapshots preserved byte-identical (observation sha256={refs['obs_n1']}, do-report sha256={refs['dorep_n1']}); sources/IR/objects/binaries/fixture/raw logs hash-unchanged; NO new runs; attempt advanced 1/3 → 2/3 at correction start).
- CHECK reports (as returned, pinned verbatim): first `check-report-step17-r1.md` sha256={refs['verdict_r1']} (verdict `not accepted` at n=1/3 — MATRIX-1/2/4 met, MATRIX-3 unmet with confirmed finding 104-INDIRECT-MATRIX-3/retained-state-attribution in the comparative report, plus separate note that absent .cleanup body alone does not prove the claimed merge; route CHECK → corrective DO → new CHECK, no new runs required); accepted recheck `check-report-step17-accepted.md` sha256={refs['verdict']} (verdict `accepted` at n=2/3 — MATRIX-1..4 met; finding confirmed at n=1, fix 1 checked at n=2, recurrence in the report refuted; stale `incl. expected` phrase in the handoff wrapper at line 515 noted as historical packaging error, NOT used as accepted evidence; route CHECK→ACT). Transport history preserved: first ready receipt sha256={refs['ready1']}, pending packet sha256={refs['packet']}; recheck transport was initially blocked by a malformed path missing the '.pdca/issue-104-105' segment (no verdict), resolved by the literal primary access confirmation bound in the source-bound handoff sha256={refs['handoff']} — no permission widening, original recheck packet byte-identical in place.
- Independence (separate pinned record): `check-independence-actual-runs-step17.md` sha256={refs['indep']} (DO ses_d48382fb1ffeEfaJUO1xwf6Hh3 opencode-go/muse-ember-1.1#max 124 records incl. corrective attempt vs CHECK ses_d4832176cffeZZ0enJ2Z58rs0o openai/gpt-6.2-sol#high 24 records incl. initial + recheck rounds and the malformed-path episode; 0 errors, no alternate model/variant or failover; read denial was a transport path error, not an independence defect).
- Counters/defect history: N=17/r=1, attempt n=1/3 → n=2/3 (corrective DO consumed attempt 2; cycle/revision unchanged); defect key 104-INDIRECT-MATRIX-3/retained-state-attribution: observed n=1 (confirmed, first occurrence — grep of status history before correction: 0 occurrences), fixes applied 1 at n=2 (observation/do-report attribution + cleanup language only), recurrence refuted at recheck n=2; evidence-tooling first failures preserved as history, not recurrences; Steps 1–16 closed history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 17 record; corrective freeze sha256 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049, cmp exit 0, 651237/651237 — superseding n=1 freeze 9c6de795... pair, which superseded boundary 2e7e37b4... pair); logs `logs/run-step17-run-00{{1,2,3}}.log` (run-001 sha256={refs['run001']}), `logs/verify-step17.log` sha256={refs['verify']}, `logs/probe-wrongseed-step17.log`, `logs/compat-step17.log`, `logs/task-start-compat-step17.log` sha256={refs['taskstart']}, `logs/gen-run001.log`; checkpoint logs `../logs/external-checkpoint-copy-boundary-step17.log`, `../logs/external-checkpoint-copy-freeze-step17.log`, `../logs/external-checkpoint-copy-corrective-step17.log`.
- Acceptance scope/limits: accepted Step 17 (incl. corrective attempt) covers only the 8-cell matrix O0/O2 x direct/indirect x two ABI-compatible targets on one generated module/workload/seed/toolchain: identical real read with explicit real lowering in both variants; indirect ENTRY call retained in machine code at O0 and O2 (callq *%reg in call_entry_indirect, distinct from coroutine resume dispatch); unknown-target storage obligation bound (callee allocates its own coro.size frame via malloc; caller passes only seed/op/buf); per-cell code over the declared scope O0 943/1699/980/1736 B -> O2 244/562/252/570 B (separate .cleanup body absent at O2, merger NOT claimed); measured in every cell 1 frame allocation and 40 (small) / 72 (large) requested bytes per successful measured read (100/100, zero variance), persistent layout 40/72 B alignment 8 separately; corrected attribution (frame holds seed + eight raw adapter_live_word results for large; derived values computed after resume). It does not establish suspend/resume timing isolated from I/O, native stack, full per-read cost accounting, sync baseline #62, ABI conclusions beyond this storage obligation, the full gate, or any of #105; all remain open. No commit for Step 17 exists yet (autocommit only after this retrospective closes ACT).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->", "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "# CHECK: evidence, criteria and verdict" not in text, "candidate-check contract must not be in retrospective packet"
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
