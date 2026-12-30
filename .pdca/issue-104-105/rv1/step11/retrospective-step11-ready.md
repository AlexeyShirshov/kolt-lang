# Retrospective packet (ready) — Step 11, N=11/r=1/n=1/3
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
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 11 only; cycle N=11, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-NATIVE-RUN-1..4 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step11-boundary.md` sha256=2c77f32983c21b9ecc10e90b193a125e4fcb5027e2cf40c0ed154bd8122fbae2 (parent directory rv1/, not step11/; complete verbatim ref in check-receipt-step11-ready.md sha256=11c5454c3be8335801e07e2007f5b8e32aea5924dbb0068524be87aa9f34fef9).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=10→N=11 recorded by outgoing Step 10 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step11.md` sha256=e93210c7b9890c5d37bef08a13b72034b210fb81279f91ba37f1615c3427e405 (candidate: src/host.cpp sha256=fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59 adapter/host over real libuv linked per run with accepted Step 10 object sha256=c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9 into identical 30600-byte executables; observation-step11.md sha256=31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f; runs 001–003 PASS 34/34 each with the sequenced submit→return→callback→single-resume trace; wrong-seed probe 8/8 expected-negative (first 7/8 probe-parser run preserved), ASan probe 5/5, verify 55/55, compat + task-start-compat PASS in the first packet; no fake callback, no CLR/Kolt integration, no failure/cancel deliverables, no edits to accepted object/generator/production/normal-build, no new provisioning).
- CHECK report (as returned, pinned verbatim): `check-report-step11-accepted.md` sha256=2be7d2bf0f31e6d4c478e00a0c87721fa58094b4f96a661a0ba1896c62f06f92 (verdict `accepted` at N=11/r=1/n=1/3 — 104-NATIVE-RUN-1..4 met, isolation/compatibility/Git/checkpoint met; CHECK session ses_d489224bcffecEE1n9y0th2LbN; no confirmed candidate defects, no exceptions required; route CHECK→ACT; autocommit must include adapter source + reproducible recipe/evidence, not status alone). Pending packet `check-packet-step11-pending-attestation.md` sha256=4cd6168a52203f9273708f7083c08a353e2409c090f43e2f7cd783bd72402b6e; ready receipt 11c5454c3be8335801e07e2007f5b8e32aea5924dbb0068524be87aa9f34fef9.
- Independence (separate pinned record): `check-independence-actual-runs-step11.md` sha256=22a6a3010cf447a4ec6f3e2f41fbc403d25e1dd6695ec5453f144a90117cf80b (DO ses_d489742c3ffe3sm0TCGgbPhO8W opencode-go/muse-ember-1.1#max 52 records vs CHECK ses_d489224bcffecEE1n9y0th2LbN openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=11/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 11 defect history: none (no confirmed candidate defects; the run-000 runner log-directory crash and the wrong-seed probe's first 7/8 parser failure were tooling-only failures, both preserved without candidate change); Steps 1-10 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=10 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 11 record, freeze sha256 77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32); logs `logs/run-step11-run-00{1,2,3}.log`, `logs/run-step11-run-000-runner-crash.log`, `logs/probe-wrong-seed.log`, `logs/probe-wrong-seed-first-failed.log`, `logs/probe-asan-step11.log`, `logs/verify-step11.log` sha256=11432e071ffd0e25b94c545a2c187bd3ee9865ebf9cf1b217f120c324d1b21f3, `logs/compat-step11.log`, `logs/task-start-compat-step11.log` sha256=a06ecb093b724286bb19565ad9ac01d4400472902fa50ea94520dc08ea6c471a; checkpoint logs `../logs/external-checkpoint-copy-boundary-step11.log`, `../logs/external-checkpoint-copy-freeze-step11.log`; receipt `check-receipt-step11-ready.md`.
- Acceptance scope/limits: accepted Step 11 covers only the single successful generated-coroutine run path (3 identical executables; submit inside the generated ramp, return to host before callback, exactly one resume of the same frame on the loop-owner thread, in-continuation byte check against the pre-suspend saved local with seed=67 pass / seed=68 expected probe fail, exactly-once cleanup/destroy/close on the success path). It does not establish submit-rejected/async-error/cancel outcomes of the generated coroutine, either controlled handoff ordering or inline outcome-before-yield delivery, cross-thread resume, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the remainder of #104, or any of #105; all remain open.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
