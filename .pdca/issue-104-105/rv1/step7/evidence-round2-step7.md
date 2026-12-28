# Evidence round 2 — Step 7 (evidence-only; only 104-IR-TEXT-2; candidate unchanged)

Action: `step7-ir-sketch-semantic-observation`, round 2 (same action ID as round 1; round allowance is per proving action already consumed by round 1 for TEXT-1/TEXT-3 — this round gathers only the newly named missing observation for `104-IR-TEXT-2`). Route source: recheck pinned verbatim at `step7/check-report-step7-r2.md` (sha256 af6d2604d9f4ceaa49b2f75f5536cdc30fec32c2c6c47965e961692311ad8761; session ses_d48e2b761ffeuL4fh9sww5Fi03 as supplied by the driver): verdict `not accepted` at N=7/r=1/n=1/3 — `104-IR-TEXT-1` met and `104-IR-TEXT-3` met on the round-1 semantic observation (reused unchanged, not rerun), `104-IR-TEXT-2` unverified on one mandatory point only (who provides coroutine-frame memory and how the sketch shows it); isolation/compatibility met (compat logs reused, inputs unchanged), Git/checkpoint met; no sketch defect established; route CHECK → DO evidence-only round 2 for that point only.

## Independent executor binding (this dispatch)

Executor independently computed, in this dispatch:

- Frozen sketch `.pdca/issue-104-105/rv1/step7/ir-text-sketch-104.md` sha256 `62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3` — unchanged candidate (identical to the round-1 binding).
- Exact frozen PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` sha256 `aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352` (parent rv1/; binding reused from round 1, unchanged file).
- Accepted Step 6 model `.pdca/issue-104-105/rv1/step6/ownership-model-104.md` sha256 `404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499`.

The scout did NOT verify the SHA prefix in this round-2 check either (its closing line states this; preserved verbatim in the pinned observation). No hash claim is made for the scout; identity binding above is the executor's only.

## Round-2 scout observation (pinned verbatim)

`step7/step7-ir-sketch-semantic-observation-round2.md` (sha256 1bf214d0f933d9a0ea8e097ecdba098fc3f7d229e00b5f546b9dfbe9c875ca94; session ses_d48e162e5ffeX1K2zkvuxOWC7g as supplied by the driver), bound above to the unchanged sketch by the executor, on the single missing TEXT-2 point:

- Frame storage provider: the generator explicitly allocates in the sketch — `@malloc(i32 %size)` creates `%mem`, passed as the second argument to `@llvm.coro.begin(token %id, ptr %mem)` (sketch :108–110); assumption A2 names this a demonstration allocation scheme (:66–67).
- Linked release: cleanup calls `coro.free(token %id, ptr %hdl)` and frees the returned pointer via `@free` only when non-null (:173–180); the duty table assigns this to frame memory separately from request and operation record (:199–200, 278–279).
- Consistency boundary stated by the scout: consistency is shown at sketch level (`%mem` into `coro.begin`; cleanup obtains the block via `coro.free`); the sketch itself does not confirm that lowering returns exactly the original block or that allocation elision is absent — it admits `null` and leaves actual allocation/lowering open (:269, 310, 324).

## Reused proof (no reruns in this round)

- `104-IR-TEXT-1` met and `104-IR-TEXT-3` met per recheck r2 on the round-1 observation (`step7-ir-sketch-semantic-observation.md`, sha256 8b9114f4…892fe) bound in `evidence-round1-step7.md` (sha256 9d1b1010…03ec) — reused unchanged; no new observation for those criteria was gathered or needed.
- Isolation/compatibility met per reused `collect_compat.py` exit-0 logs (`logs/compat-step7.log`, `logs/task-start-compat-step7.log`); evidence inputs unchanged since freeze, so no rerun could change them.
- No tests, verifier, lowering or native run was performed in this round, per the CHECK route ("Другие проверки не повторять; LLVM запускать не нужно").

## Invariants of this round

Candidate sketch, counters N=7/r=1/n=1 and defect history are unchanged; no new attempt was spent (evidence gathering on unchanged inputs); no commit or publication. Previous evidence (freeze packet, ready/recheck receipts, round-1 reports and binding, verify/compat logs, freeze and round-1 checkpoint logs) is preserved unchanged. Frozen for recheck pending fresh primary attestation of the new checkpoint pair; no final CHECK receipt is issued before that attestation.
