# Retrospective packet (ready) — Step 3, N=3/r=1/n=1/3
## Retrospective (mandatory, ACT)

Except for the scope withdrawal in §Closing order, every closure runs a short evidence-grounded retrospective through `pdca-check` in `retrospective`
mode — successful `CHECK → ACT`, terminal `CHECK → ACT` (`STOP`), `PLAN → ACT` and `DO → ACT`.
Intermediate `CHECK → DO` and `CHECK → PLAN` do not trigger it. The retrospective is analysis, not
a new CHECK: it returns no verdict, no criteria matrix and no transition authority, and it never
overrides the originating outcome, acceptance, security, the no-4th rule or approvals.

**Inputs.** The original task and cycle scope; the phase reports that actually ran — PLAN return(s),
DO result, CHECK report where CHECK ran, and any terminal/STOP payload — each as returned or by exact
reference to a complete persisted artefact, with absent evidence marked absent; counters and defect
history; status and evidence pointers. No CHECK is required for `PLAN → ACT` or `DO → ACT`; a missing
CHECK stays `CHECK: not run`, never reconstructed. Preserve raw reports; mark absent evidence.

**Contents.** What worked, what did not, what to do differently next time; 0–3 useful lessons is a
reasonable editorial default; transferable actionable conclusions; categories; evidence pointers;
limits and uncertainty. Distinguish observed fact from uncertain inference. `No new lessons` is valid
after actual analysis. Partial evidence and limits are transparent, especially for `STOP`. No new
verification, proving or research: use existing reports and evidence. Do not reopen accepted work,
add DO work, auto-edit AGENTS/skills/config, create an audit gate or alter the frozen result.

**Parent-only scope.** On a completed campaign or collection invocation, assess its own
orchestration and instructions once, using the parent's status and observed interactions.
Instead of the cycle analysis, report only evidenced process defects with impact, proposed
change, uncertainty and 0–3 lessons. Do not aggregate child lessons or judge task results.
`No skill-level defects found` requires actual analysis. A pause or child closure alone
does not trigger this report. On authorized re-entry append the new report to the same
section with its closure reference; keep prior entries.

**Dispatch.** For `mode: retrospective`, include only this complete section inline plus the
applicable scope and inputs. `pdca-check` (medium, read-only) uses the supplied `.pdca/**`
handoff and accessible evidence, returns the report and completion signal, and issues no verdict.

**Single-writer completion.** The driver routes the raw retrospective report to `pdca-executor`
as source input. The executor persists it verbatim or by exact reference in `## Lessons learned`
and only then marks ACT completed. Missing dispatch, report or permitted destination leaves
the slot pending with an explicit closure blocker, preserves the originating accepted/STOP
outcome and permits no fallback analysis by the driver or executor.
## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md` (see receipt).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 3 only; cycle N=3, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-HOST-REJECT-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step3-boundary.md` (complete verbatim ref in check-receipt-step3-ready.md).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 2→3 boundary).
- DO result (pinned): `do-report-step3.md` sha256=0cc2b0c5ad197b00a54a49b593f7d297b855bf665d7f539dbfb3028eba701c94 (candidate: src/host.cpp sha256=dbb8b3d97c3f0a32d3e8ac0413585440005e9e81fdfe842b59b3f4819e73baac; runs 001 success PASS + reject runner-FAIL preserved, 002/003 success 22/22 + reject 23/23 host exit 1 expected-negative, ASan probe 19/19, compat PASS).
- CHECK report (as returned, pinned verbatim): accepted CHECK `check-report-step3-accepted.md` sha256=34076502f236739ad9ff688d2181d4596392f3b57be4c4e76cc49d71bc7567dd (verdict accepted, 104-HOST-REJECT-1..3 + PLAN constraints + §Security boundaries met; CHECK session ses_d4922fe1bffefodDyWp7gx3LSO; non-blocking finding: early runner failure run-001-reject confirmed, no candidate defects).
- Independence (separate pinned record): `check-independence-actual-runs-step3.md` sha256=9578d7031941e5677595b5f22f81b66f70e81d7f638b2f63480c9acd10b3f4ed (DO ses_d492759e1ffeSeVm8iRgxTrSDr muse-ember-1.1#max 67 records vs CHECK ses_d4922fe1bffefodDyWp7gx3LSO gpt-6.2-sol#high 6 records; 0 errors, no failover).
- Counters/defect history: N=3/r=1/n=1/3 active; Step 3 defect history: none (no confirmed product defects; runner parser failure in run-001 was a DO runner bug fixed before freeze, preserved as run-001-reject, not a candidate defect); Step 1 closed N=1/r=1/n=3/3 and Step 2 closed N=2/r=1/n=1/3 history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 3 record); run logs `logs/run-step3-run-001-*.log` … `logs/run-step3-run-003-*.log`, `logs/probe-asan-step3.log`, `logs/compat-step3.log`; checkpoint logs `../logs/external-checkpoint-copy-boundary-step3.log`, `../logs/external-checkpoint-copy-freeze-step3.log`; ready receipt `check-receipt-step3-ready.md`.
- Acceptance scope/limits: accepted Step 3 covers only the deterministic immediate uv_fs_read submission rejection via fault injection in the isolated successor host (injected status distinguished from real libuv return), no callback/wait with clean loop close, exactly-once cleanup on the tested path, success path preserved. Real libuv error return, async callback failure, cancellation, races, static ownership guarantees, LLVM lowering, full gate, full #104 and all #105 were NOT checked and remain remainder. No CHECK beyond the accepted one listed ran; no other phase report exists.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
