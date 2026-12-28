# Recovery transport — Step 2 numbering/bindings (before first CHECK)

Kind: recovery/transport only. No product edits, no tests/runs, no new attempt, no commit, no publication. CHECK remains on HOLD until fresh primary attestation of the recovery checkpoint pair; no ready receipt is emitted here.

## Inconsistency found (driver scoped read, verified in status)

- Status live fields labelled the opened Step 2 as cycle `N=1` (Campaign `Current step`, §Checkpoint `Current`, Step 2 `Current state`/`PLAN record`), although Step 1 had already closed as `N=1/r=1/n=3/3`.
- Top-level `Baseline record` still said Step 1 “НЕ принят … ожидает … recheck” and pointed at the original pre-correction candidate, contradicting the accepted Step 1 record (§Step 1 ACT record `completed`/`accepted`, verdict `check-report-step1-accepted.md`, commit `f9232616a2cf2a795f57e41c740aa4852e8f171a`).

## Outgoing numbering and the missed boundary event

Established from status + predecessor records (unchanged):

- Step 1 ACT closure row `2026-12-27T09:07:05Z | ACT | r1 | n=3`: Step 1 ACT CLOSED accepted under `N=1/r=1/n=3/3`; autocommit followed (`f9232616a…`).
- Outgoing-writer boundary row `09:11:55Z`: Step 2 authorized by planner boundary PLAN but NOT opened; no explicit cycle-advance event was recorded there.
- Contract basis: `pdca-incremental` §Step and counters — “`Step` is an identity, not `N` … `N` changes only in ACT; a further PLAN opens the next authorized cycle, not the closed one.” Base `pdca` §State machine and counters — “`<N>` — cycle number, distinct from step ID. Advance in ACT only for a further authorized cycle.”; §Workspace — “a further cycle starts `<N>+1`”.
- Therefore the authorized Step 2 base cycle is `N=2`, its plan revision restarts at `r=1`, and its first DO is `n=1/3`. The Step 2 opening (09:14:16Z rows) bound the wrong label `N=1`; those dated rows are historical observations and are NOT rewritten.

## Repair authority (why no blocker return)

The sole writer may repair this before first CHECK: `pdca-executor` is the only status writer; durable counters live in the status file across sessions; recovery reconciles recorded state and resumes without repeating completed work; evidence/transport rebinding on unchanged product inputs consumes no attempt and issues no verdict. No CHECK has run, no attempt was spent on the mislabelled binding, and the product was frozen unchanged — so the correction is an appended, dated recovery event plus prospective reconciliation of live fields, not a retroactive rewrite of Step 1 history or of the accepted candidate. The ACT outcome of Step 1 itself is untouched (`completed`/`accepted`); only the missed boundary advance event is now appended, referencing the already-recorded ACT closure and planner authorization. Invented values are not used: `N=2` follows mechanically from “further cycle starts N+1”.

## Corrections applied (status, live fields only)

- Campaign `Current step`: `Cycle: 2, Plan revision: r1, Attempt: 1/3` with recovery note; `Steps` index for Step 2 bound to `N=2/r=1/n=1/3`.
- `Baseline evidence` + `## Baseline record`: reconciled to ACCEPTED Step 1 (`baseline-b1-b4-corrected-n3.md` sha256 `f1a70236…85b3`, `check-report-step1-accepted.md`, commit `f9232616a…`); the stale n=2-era “not accepted” text survives only in dated Progress-log context.
- `## Checkpoint` (Campaign + section): resume point = frozen Step 2 candidate under `N=2/r=1/n=1/3`, HOLD CHECK, pending fresh attestation of the recovery pair; freeze pair `993ede35…0434` marked superseded/unattested.
- Step 2 record: cycle `N=2`, PLAN-record counter note, DO-result packet pointer, Changed files, Progress-log pointer updated. Step 1 record (lines for its Current state/ACT/Lessons/defects) untouched.

## Run-receipt mapping (original IDs preserved; logs unmodified)

| Original run ID | Observed label | Corrected binding | Exit / key numbers | Log sha256 |
|---|---|---|---|---|
| step2-run-001 | N=1 (opening rows) | N=2/r=1/n=1 | build exit 1 (preserved failure) | ed5c3e9e…f5ea |
| step2-run-002 | N=1 | N=2/r=1/n=1 | build+host exit 0, 18/18 | 83d0398c…0044 |
| step2-run-003 | N=1 | N=2/r=1/n=1 | build+host exit 0, 18/18 | 0fb2cdaf…1298ca |
| compat-step2 | N=1 | N=2/r=1/n=1 | exit 0, PASS | c80a12b9…2a18f |

Product unchanged (verified by hash before/after recovery): `src/host.cpp` sha256 `7dfd5f29e3d05969305494de0452846ad125a93f60e5d5b24ed30203e64785db`; `run_host.py` `efa6c639…`; `README.md` `374fd4de…`.

## Packet disposition

- Preserved, unmodified: `check-packet-step2-pending-attestation.md` sha256 `e705be4feadf5b18b9ee3136b2388ad08ea414e95826d6276cc939d354f71e9a` (its Cycle-brief `N=1` binding is superseded; CHECK reads counters from status in any case).
- Derived: `check-packet-step2-recovery-pending-attestation.md` sha256 `78e4d5841fc7b4c07b6f715561817bc8a613960843b2a4fd94b6c18ef59f4568` (counter binding fixed to `N=2…`, recovery addendum with mapping; still pending attestation, not ready).
- Superseded checkpoint snapshot: freeze pair `993ede35…0434` (copy log `../logs/external-checkpoint-copy-freeze-step2.log` preserved as history).
- Recovery checkpoint: after the final reconciled status write, one refresh of the designated external path only; evidence in `../logs/external-checkpoint-copy-recovery-step2.log` (cp argv/exit, UTC, both hashes, cmp exit, HEAD/branch). Fresh primary attestation required before any reliance or CHECK dispatch.
