# Evidence round 1 binding — Step 6 (executor bookkeeping, candidate unchanged)

Action: `step6-ownership-model-semantic-observation`, round 1 (evidence-only; no document change, no counter/history change, no tests rerun).

## Independent bindings by the executor (not claimed for the scout)

- Frozen model bound independently by the executor: `ownership-model-104.md` sha256 computed in this dispatch = `404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499`, identical to the frozen candidate hash in `check-receipt-step6-ready.md` and required by CHECK r1. The scout explicitly did **not** compute/verify this hash (preserved verbatim in the pinned observation, §Unconfirmed).
- Exact frozen PLAN confirmed by the executor for the judge: `.pdca/issue-104-105/rv1/plan-step6-boundary.md` (parent directory `rv1/`, **not** `step6/`), sha256 computed in this dispatch = `389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a`, criteria `104-OWN-1..3` at lines 11–17. The scout explicitly did **not** confirm the PLAN boundary/criteria (it looked under `step6/`; preserved verbatim in the pinned observation, §Unconfirmed) — no such claim is made for the scout here.
- Worktree/HEAD re-verified before pinning: root `/home/alex/sources/kolt-lang-worktrees/issue-104-105`, HEAD `b856e31105eb7d0534d9c5784fbd6e87968d1a75`, branch `experiment/104-105-native-async`; tracked modification = status file only.

## Pinned originals (verbatim)

- CHECK r1 (`not accepted`, ses_d48f42921ffeATbPGJcNr3xB59): `check-report-step6-r1.md` in this directory.
- Scout observation round 1 (ses_d48f31fdcffeUrGTKJxKjKgh3v): `step6-ownership-model-semantic-observation.md` in this directory, including its preserved limits (no hash computation, no direct Steps 3–5 host source/trace reading, no PLAN confirmation).

## Unchanged candidate identity

Model, PLAN, ready receipt and prior logs retain their freeze hashes (`ownership-model-104.md` 404a55ca…a2499; `do-report-step6.md` 29bf555a…f550; `check-packet-step6-pending-attestation.md` 1c48da24…7742; `check-receipt-step6-ready.md` 0b8e1a2a…ad413; verify/compat logs b313676e…a0f9 / 3968957b…caacd / 8f1296f9…68214). Counters remain N=6/r=1/n=1/3; defect history unchanged; no commit before acceptance.

Frozen for recheck pending fresh primary attestation of the new checkpoint pair; no ready recheck receipt before attestation.
