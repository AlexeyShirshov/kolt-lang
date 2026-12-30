# Retrospective packet (ready) — Step 8, N=8/r=1/n=1/3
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
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 8 only; cycle N=8, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-HOST-LATE-CANCEL-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step8-boundary.md` sha256=54a8eb34beb49d325540d29d1fbb57112ac07206c4c6a185e1121e3215e32bb5 (parent directory rv1/, not step8/; complete verbatim ref in check-receipt-step8-ready.md sha256=62ed766508325f25de0766b3c812e2f978502a9a18128c97c169491b54b58933).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 7→8 boundary; ACT advance N=7→N=8 recorded by outgoing Step 7 writer before opening).
- DO result (pinned): `do-report-step8.md` sha256=b1ab7f1d7a1943e6000093bbcf73cd422e66af5214b3b5e4b5d033ac7f265d53 (candidate: src/host.cpp sha256=1e134196f877d4f2d2d5a35d4920c0e03ce1ddbec38c5bbf014abcc8e74c6b24, successor of accepted Step 5 host preserving success/inject/async/cancel-accepted paths plus the new late-cancel scenario — real accepted uv_fs_read, managed 100 ms delay inside the open callback, real libuv refusal UV_EBUSY=-16 before the callback, single original-read success callback (20 bytes == fixture), buffer reuse only after callback+exactly-once cleanup; runs 001–003 all five scenarios green, ASan/UBSan 40/40, compat + task-start-compat PASS in the first packet; exploratory probes probe-blocking/probe-late-repeat preserved separately; no LLVM/production/normal-build changes, no worker-instant/coroutine/#105 claims).
- CHECK report (as returned, pinned verbatim): `check-report-step8-accepted.md` sha256=5af76abda29074bcfd78622f648479f01173fb862a2099f3d62cdaeb8369c683 (verdict `accepted` at N=8/r=1/n=1/3 — 104-HOST-LATE-CANCEL-1..3 met, isolation/backward-compatible met, Git/checkpoint met; CHECK session ses_d48cc37c6ffeBtQLkf7RaO7wAs; no confirmed candidate defects; one non-blocking accounting observation: campaign header Phase field vs DO-freeze records, to be aligned at this ACT transition; route CHECK→ACT). Pending packet `check-packet-step8-pending-attestation.md` sha256=7a1f8117b5012d896176d6e2faa99e7097af2eee65a4b21a2752fcd6a8bc109c; ready receipt 62ed766508325f25de0766b3c812e2f978502a9a18128c97c169491b54b58933.
- Independence (separate pinned record): `check-independence-actual-runs-step8.md` sha256=7b533c66c27bf27bbcfcad660fe4f7e4f85e32885279cc4e83f6d2d3efc457c2 (DO ses_d48d1eebfffeMMTKOprwFCc9qr opencode-go/muse-ember-1.1#max 95 records vs CHECK ses_d48cc37c6ffeBtQLkf7RaO7wAs openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=8/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 8 defect history: none (no confirmed candidate defects); Steps 1-7 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=7 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 8 record, freeze sha256 701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9); logs `logs/run-run-00{1,2,3}-{success,reject,async,cancel,late}.log`, `logs/probe-asan-step8.log` sha256=02585db6da6b62042e8db5316ee840afbd94cf4901feb06596bb80fad6e1195a, `logs/compat-step8.log`, `logs/task-start-compat-step8.log` sha256=5bd09439b50c34f25e45b49f3876538010a2defea34d2123021529c15d4e82c3; checkpoint logs `../logs/external-checkpoint-copy-boundary-step8.log`, `../logs/external-checkpoint-copy-freeze-step8.log`; receipts `check-receipt-step8-ready.md`.
- Acceptance scope/limits: accepted Step 8 covers only the one observed late-cancellation scenario in the isolated libuv host on Linux x86_64/libuv 1.43.0 (real refusal before callback delivery for the same request, single original-read outcome, retention through callback/cleanup, prior paths intact). The trace does not establish the worker I/O completion instant, static ownership guarantees, generated-coroutine resume/destroy, native handoff in either ordering, CLR/cross-thread races, measurements, the synchronous #62 baseline, the LLVM-dependent remainder of #104, or any of #105; all remain open.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
