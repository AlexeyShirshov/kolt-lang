# Preparation revision r1 — campaign issue-104-105 (pdca / incremental)

Immutable preparation revision published locally before opening the runtime
status and baseline DO in the same writer turn. Reference only; later runtime
status points here and never copies this document.

preparation_state: ready
preparation_ref: preparation_ref@r1 = .pdca/issue-104-105/rv1/preparation-r1.md

## Goal (verifiable predicate)

Two isolated reproducible experiments in sequence: standalone C++20/LLVM/libuv
#104 with measurements, handoff and synchronous native baseline, then #105
from actual Kolt source with asynchronous CLR interop and mixed synchronous
execution. Original user task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2».

## Plan and credit specification

- PLAN source (complete original, preserved verbatim by the executor):
  .pdca/issue-104-105/rv1/plan-r1.md (revision r1, supplied in the DO brief as
  the completed PLAN output of ses_d495c549affeIGzUPdT19y8OjG on
  `Resume PLAN with originals`).
- Credit rule (PLAN): verified initial state and a decision on the next
  achievable step; evidence must carry order, operation identity and results
  during the run; measurements keep conditions and raw observations; no
  arbitrary acceleration threshold. #62 is not needed for form choice; it is
  needed only at the corresponding comparison (#104-N1, #105-S2).
- Step 1 accepted increment: B1–B4 baseline (see plan-r1.md §Приёмка шага 1).
  No coroutine is credited at this step.

## Criteria identity

- Step 1: B1, B2, B3, B4 exactly as in plan-r1.md.
- Campaign: 104-ST1..104-N2 and 105-T..105-S4 exactly as in plan-r1.md,
  indexed against issue snapshots #104/#105.
- Immutable criteria sources named by PLAN: blocks TASK, CAMPAIGN RULES,
  REPORT BACK of the original parent dispatch and the verbatim snapshots of
  #104/#105 nested in ses_d495b6661ffeEL6Y7DwKgMSMLM. Executor limitation,
  recorded honestly: those session literals were not readable in this
  executor session (no session-read host tool is exposed to this role).
  Live issue bodies were instead fetched with `gh issue view 104` and
  `gh issue view 105` during DO and are preserved under
  .pdca/issue-104-105/rv1/logs/ for comparison; section structure matches
  the PLAN indexing (Standalone experiment / Acceptance and evidence /
  LLVM optimization and indirect calls / Native handoff baseline for #105 /
  Synchronous native baseline after #62; Target Kolt source / Prototype
  boundary / Mandatory cross-thread resumption / Acceptance evidence /
  Direct CLR completion and native resume / Mixed synchronous execution
  prototype). The exact TASK / CAMPAIGN RULES / REPORT BACK literals are
  requested from the driver and are NOT reconstructed here.

## Allowed / protected / foreign surface

- Allowed: only worktree /home/alex/sources/kolt-lang-worktrees/issue-104-105
  (confirmed by `git rev-parse --show-toplevel` before any write);
  isolated experimental sources, checks and evidence under experiments/ or
  .pdca/issue-104-105/; requested status .pdca/status/issue-104-105.md.
- Protected: existing test expectations, public behavior, normal build,
  production compiler/backend/stdlib, ownership-semantics boundaries.
  No production scheduler, Task library, partitioner, LLVM backend,
  ownership checker or custom GC integration.
- Compatibility: backward-compatible on clean
  a35bd10c25993937e578e981adc92c2c908fc7a4; test-pass fact not established
  by PLAN and established only by actual Step 1 runs.

## Whole-goal closure

done/STOP only after an independent whole-goal CHECK against every original
mandatory requirement. Local step acceptance is not campaign acceptance and
not remote CI / PR readiness. Push, PR, issue writes and merge are not
authorized at any point in this preparation.

## First step

Step 1 (current-state / baseline step): B1–B4 only; no implementation work;
no overlay (no code component yet). Evidence root
.pdca/issue-104-105/rv1/. Counters at opening: cycle N=1, plan revision r=1,
attempt n=1/3, contract rv1.

## Effort accounting

Autonomous mode: no elapsed-time, token, revision or measurement total is a
cutoff; values are accounting only.

## Commit policy and provenance

Commit policy: auto — explicit user request «автокомит», CAMPAIGN RULES and
runbook local part L41–49 as cited by PLAN. Scope: only the result of an
independently CHECK-accepted step with applicable focused checks, only in
this repository on branch experiment/104-105-native-async. No commit at
preparation/baseline time; never commit an unaccepted candidate. Push
requires separate authorization and explicit approval after showing exact
commits/diff; push/merge to main is unconditionally forbidden.
