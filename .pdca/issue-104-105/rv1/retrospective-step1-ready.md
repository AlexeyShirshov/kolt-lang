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


## Cycle brief

mode: retrospective

- Scope: pdca-incremental campaign issue-104-105, Step 1 (preparation /
  baseline B1–B4) ACT closure after accepted CHECK. This retrospective
  covers Step 1 only; it is analysis, not a verdict, and it must not
  override the accepted outcome.
- Original task (verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Counters (from status): Cycle N=1, Plan revision r=1, Attempt n=3/3,
  contract rv1. Phase reached: CHECK → ACT (accepted).
- Phase reports that actually ran (exact refs, all present; none absent):
  - PLAN r1: .pdca/issue-104-105/rv1/plan-r1.md (verbatim original;
    preparation revision r1: preparation-r1.md).
  - DO results: baseline-b1-b4.md (n=1 frozen),
    baseline-b1-b4-corrected.md (n=2),
    baseline-b1-b4-corrected-n3.md (n=3, ACCEPTED snapshot,
    sha256 f1a702364a8327fc9516c4a189b4b4e2234b7bec52ca7d5bcb75d1656e1f85b3);
    evidence logs under logs/ (b1-git, b2-inventory, b1-verify-frontend
    exit 0 Passed 32/32, scout-compare, issue-body-compare,
    external-checkpoint-copy*.log).
  - CHECK reports (all ses_d494d072fffenxBSS4sZ6MAzNd):
    check-report-step1-r1.md (not accepted; B3/B4 unverified),
    check-report-step1-recheck-r1.md (not accepted; B3 unmet, keys
    B3-managed-await-boundary + B3-native-gap-evidence),
    check-report-step1-recheck-n2.md (not accepted; B3 unmet
    B3-llvm-free-scope, B4 unmet B4-checkpoint-current-attempt; prior
    fixes confirmed, no recurrence),
    check-report-step1-accepted.md (accepted; B1–B4 met).
  - Independence (actual-run attestation):
    check-independence-actual-runs.md (DO opencode-go/muse-ember-1.1#max
    vs CHECK openai/gpt-6.2-sol#high, no failover).
  - Observation: b3-current-paths-observation.md (scout, verbatim).
- Defect history (from status): B3-managed-await-boundary (n=1 obs.,
  fix confirmed n=2, no recurrence); B3-native-gap-evidence (same);
  B3-llvm-free-scope (n=2 obs., fix confirmed at acceptance);
  B4-checkpoint-current-attempt (n=2 obs., fix confirmed at acceptance).
- Status/evidence pointers: .pdca/status/issue-104-105.md (ACT open;
  external checkpoint copy attested for the frozen candidate pair —
  checkpoint reconciliation at the next boundary is separate and not
  part of this retrospective's evidence to re-judge).
- Accepted snapshot identity: HEAD a35bd10c25993937e578e981adc92c2c908fc7a4
  on experiment/104-105-native-async; accepted candidate file above;
  status SHA at acceptance f28b0761e21ab31bb46fb6eacddcc082f997e6f3a8d50b1ad9533e888b60beb9
  (ACT bookkeeping edits after acceptance do not change the candidate).
- Limits to respect: full gate, LLVM lowering and #104/#105 execution
  were never verified; they are not Step 1 results. No new verification,
  proving or research; use the reports/evidence above only.

<!-- end CHECK handoff -->
