# Retrospective packet (ready) — Step 12, N=12/r=1/n=1/3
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

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 12 only; cycle N=12, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-NATIVE-REJECT-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step12-boundary.md` sha256=508cf808765dd60edc9110057d0de3c5c9c544466c2db60acc32518bd8c53a3d (parent directory rv1/, not step12/; complete verbatim ref in check-receipt-step12-ready.md sha256=5b36d16b50e23441dc55eb707cbbdd2f5ec1ee9722cbd540876d44b826ed35db).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=11→N=12 recorded by outgoing Step 11 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step12.md` sha256=09425472176f73bac8e35e1b41b2fc5e69079bdf231a895206bba3ce1271f6f3 (candidate: src/host.cpp sha256=2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c successor of accepted Step 11 host over real libuv, linked per run with accepted Step 10 object sha256=c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9 into identical 34800-byte executables; observation-step12.md sha256=657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7; runs 001–003 in both modes PASS 38/38 each — reject invocation `--inject-read-submit-failure` exit 1 expected-negative with the generated-coroutine reject trace (injected rc=-22, libuv not called, inside-ramp cleanup/publish/store, final-suspend done=1, no read callback, no resume) and same-binary success control exit 0 RESULT=OK; ASan probe both modes 7/7, verify 77/77, compat + task-start-compat PASS in the first packet; first runner executions 37/38 and first verifier run 75/76 were tooling parser/anchor failures preserved separately with the candidate unchanged; no async-error/cancel/handoff deliverables, no CLR/Kolt integration, no edits to accepted Step 11 host/object/generator/production/normal-build, no new provisioning, no LLVM use in this step).
- CHECK report (as returned, pinned verbatim): `check-report-step12-accepted.md` sha256=f6c9f8e8a6c090a9514cf42b61636e076ecedef08c41daa7047db2b249f63137 (verdict `accepted` at N=12/r=1/n=1/3 — 104-NATIVE-REJECT-1..3 met, isolation/compatibility/Git/checkpoint met; CHECK session ses_d488441beffeLIbt4em23LS9AE; no confirmed candidate defects; first 37/38 and 75/76 results confirmed as checker failures, not product failures; route CHECK→ACT; autocommit must include adapter source + reproducible recipe/evidence, not status alone). Pending packet `check-packet-step12-pending-attestation.md` sha256=64faedf0e6b8029679bf188dde8536b03957e4ec92f1cf2e87a3c5fe2708b913; ready receipt 5b36d16b50e23441dc55eb707cbbdd2f5ec1ee9722cbd540876d44b826ed35db.
- Independence (separate pinned record): `check-independence-actual-runs-step12.md` sha256=fcaf55b0612df9c995ff4459448dbe531fc363610053a9f9921bb661b18d49f6 (DO ses_d488a04f1ffezWpcbB9vfUwBCN opencode-go/muse-ember-1.1#max 87 records vs CHECK ses_d488441beffeLIbt4em23LS9AE openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=12/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 12 defect history: none (no confirmed candidate defects; the first formal runner executions 37/38 and the first verifier run 75/76 were runner/verifier tooling failures, both preserved without candidate change); Steps 1-11 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=11 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 12 record, freeze sha256 05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455); logs `logs/run-step12-run-00{1,2,3}.log`, `logs/run-step12-run-00{1,2,3}-first-failed.log`, `logs/probe-asan-step12.log`, `logs/verify-step12.log` sha256=f147a7b921c68e2eb8f2c7e9e74956613dbb9781271ca2f91d13fea75e970c04, `logs/verify-step12-first-failed.log`, `logs/compat-step12.log`, `logs/task-start-compat-step12.log` sha256=afc465f0a3be91566f3371b0f612790ad3a19b7336f18e97cb441925180e774a; checkpoint logs `../logs/external-checkpoint-copy-boundary-step12.log`, `../logs/external-checkpoint-copy-freeze-step12.log`; receipt `check-receipt-step12-ready.md`.
- Acceptance scope/limits: accepted Step 12 covers only the single injected immediate submission-rejection scenario through the generated coroutine (3 identical executables; injected UV_EINVAL at adapter_submit_read WITHOUT calling uv_fs_read — never presented as a libuv-returned error; generated submit.rejected branch inside the ramp performs exactly-once cleanup, publishes the rejection and stores false before ramp return; final_suspend done=true distinguished from pending yield; exactly one terminal failure with no read callback and no resume; exactly-once destroy/close and clean loop close; same-binary success path confirmed). It does not establish a real libuv-returned submission rejection, async-error or cancellation outcomes of the generated coroutine, either controlled handoff ordering or inline outcome-before-yield delivery, cross-thread resume, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the remainder of #104, or any of #105; all remain open. The sanitizer probe does not instrument the accepted object as a whole and gives no static ownership guarantee (CHECK limits, preserved).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
