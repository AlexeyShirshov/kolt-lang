#!/usr/bin/env python3
"""Assemble Step 21 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step21"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step21-ready.md")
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
      "plan":R(ROOT,"plan-step21-boundary.md"),
      "do":R(STEP,"do-report-step21.md"),
      "obs":R(STEP,"observation-step21.md"),
      "gen":R(ROOT,"step17","src","gen17.cpp"),
      "host":R(ROOT,"step17","src","host.cpp"),
      "post":R(ROOT,"step17","ir","post-lowering.ll"),
      "pre":R(ROOT,"step17","ir","pre-lowering.ll"),
      "verdict":R(STEP,"check-report-step21-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step21.md"),
      "ready":R(STEP,"check-receipt-step21-ready.md"),
      "packet":R(STEP,"check-packet-step21-pending-attestation.md"),
      "taskstart":R(STEP,"logs/task-start-compat-step21.log"),
      "compat":R(STEP,"logs/compat-step21.log"),
      "verify":R(STEP,"logs/verify-step21.log"),
      "count":R(STEP,"logs/count-loc21.log"),
      "manifest":R(STEP,"loc-manifest21.json"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 21, N=21/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 21 only; cycle N=21, plan revision r=1, attempt n=1/3 (single attempt, accepted at first CHECK); overlay none; criteria 104-LOC-1, 104-WORKER-1 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step21-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step21-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=20→N=21 recorded by outgoing Step 20 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step21.md` sha256={refs['do']}; observation `observation-step21.md` sha256={refs['obs']}; documentary report for the single accepted O0/direct/small configuration (seed=67 warmup=20 measured=100 real uv_fs_read; same byte-identical O0 ll/o in Steps 17+20 runs 001-003). Counted sources (whole accepted Step 17 files, once each): generator `step17/src/gen17.cpp` sha256={refs['gen']} (15387 B; pre/post IR sha256 {refs['pre']} / {refs['post']}) and runtime glue `step17/src/host.cpp` sha256={refs['host']} (39840 B; adapter_submit_read real uv_fs_read). DO-observed: handwritten LOC generator 267 (346 physical, 32 blank, 47 comment-only), glue 858 (943/48/37), unit physical non-empty non-comment-only line; two-method agreement on pinned pair; anchor partitions sum to headlines; measurement inside glue shown separately (--wrap range 50 code lines; tracing ev(op) 32 / printf 81 union 113, not subtracted); exclusions shown once (step20 host20 388/alloctrace 308/worker_probe 32, step18 hook host 386, step19 hook host 471, step15 host 1319, step9 gen 211, step11 host 531; step17 python helpers scale-only); emitted IR/machine excluded for scale (pre 295 physical, post 939, o0.ll 932, o0.o 7200 B); dedup size+sha scan one copy each; count 28/28 PASS; verify 45/45 PASS (Step 17 journal cell parse, Step 20 analysis.json x3, Step 18 TIMING x3 runs all HOOK, Step 15 hooks x3, host18 code contains no uv_fs_read call); compat + task-start-compat PASS; no new product build/test, no #62 lookup, no #105, no provisioning; Context7 (/libuv/libuv) consulted before libuv wording, technical-documentation skill applied.
- CHECK report (as returned, pinned verbatim): `check-report-step21-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=21/r=1/n=1/3, ses_d47d5b735ffeKwOpyc3Na61l5m — 104-LOC-1 met, 104-WORKER-1 met; no blocking defects; route CHECK→ACT; accepted scope = Step 21 LOC split + worker-pool boundary account only, not all of #104). Non-blocking caveat recorded as ACT metadata only (candidate unchanged): the phrase «неизмерены и не равны нулю» (observation lines 249–258) is stronger than the evidence — a nonzero value is not established; the report table/conclusion correctly leave queue/worker/file quantities unmeasured and do not attribute them to LLVM. "Not measured" therefore means neither zero nor proven nonzero.
- Independence (separate pinned record): `check-independence-actual-runs-step21.md` sha256={refs['indep']} (DO ses_d47dac4a5ffehHM0Rg3BpDJpVd opencode-go/muse-ember-1.1#max 59 records vs CHECK ses_d47d5b735ffeKwOpyc3Na61l5m openai/gpt-6.2-sol#high 6 records; 0 errors, no alternate model/variant or failover in either session).
- Counters/defect history: N=21/r=1/n=1/3 unchanged (accepted at first CHECK; no corrective attempt, no recurrence, no escalation for this step); Steps 1–20 closed history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 21 record; freeze sha256 e2734527f8df2c39799e22105925d61e62a751ba3febd7a89145a1f1487f8dfe, cmp exit 0, 818902/818902 — superseding boundary pair 902370f6…); packets/receipts `check-packet-step21-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step21-ready.md` sha256={refs['ready']}; manifest `loc-manifest21.json` sha256={refs['manifest']}; logs `logs/count-loc21.log` sha256={refs['count']}`, `logs/verify-step21.log` sha256={refs['verify']}`, `logs/compat-step21.log` sha256={refs['compat']}`, `logs/task-start-compat-step21.log` sha256={refs['taskstart']}`; checkpoint logs `../logs/external-checkpoint-copy-boundary-step21.log`, `../logs/external-checkpoint-copy-freeze-step21.log`.
- Acceptance scope/limits: accepted Step 21 covers only (a) separated handwritten LOC for the pinned Step 17 file versions under the stated rule (267 generator + 858 glue; whole files, not a per-cell minimal slice; measurement/tracing inside glue included and shown separately, no alternative total claimed; generated IR/machine/third-party excluded; no double counting) and (b) the worker-pool boundary account (real-read traces prove pending return + loop-thread delivery; hook timing measures entry/resume without I/O and does not measure queue wait, worker file-call duration/latency, file latency, or full read time — these remain unmeasured, neither zero nor proven nonzero per the recorded non-blocking caveat, and are not attributed to LLVM; documented libuv default 4 is a library fact, not a stand measurement; io_uring >=1.45 not claimed for installed 1.43.0). It does not establish ABI conclusions, GO/NO-GO or integration estimate, sync baseline #62, full gate, or any of #105; #104 remains open. No commit for Step 21 exists yet (autocommit only after this retrospective closes ACT).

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
