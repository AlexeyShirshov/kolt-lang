## Answer

- **Token layout and reuse:** The opaque token is a zeroed 88-byte pool slot. Fields include child/parent pointers and operation state at offsets `+0..+80`; the generation is at `+84`. The bridge maintains 8 pool slots, an 8-entry retired ring, live records, and ownership records. Cycle 1 and cycle 9 have the **same token pointer** (`0x72ff9c352480`) because allocation is round-robin over 8 slots, but different generations (1 and 9). Thus traces distinguish them by the bridge’s generation bookkeeping and cycle context; the opaque pointer value itself does not distinguish them. [bridge.c:52-63, 86-110, 149-202](.pdca/issue-104-105/rv1/step39/bridge/bridge.c); [sequential log:26, 38, 539, 551](.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Retained host identity and probe timing:** The host’s `Entry` retains the GCHandle, actual `Task<int>`, task ID, continuation, and token pointer; the token field is pointer-valued, not a saved pointer-plus-generation identity. In the sequential runner, each completed cycle releases its token before the next begins. During cycle 9, the explicit predecessor probe is for cycle 8’s token/generation (slot 7), not cycle 1’s identity. [Program.cs:230-240](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/host/Program.cs); [sequential log:539-560](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Boundary and recorded observations:** The host binds C ABI callbacks for task read, completion query, result extraction, release, continuation registration, fault/cancel queries and codes; token resume and yield-ack entry points accept an `IntPtr`. The runner records pending task status and token/parent/child identity, ack result/state, resume result/claim/result/done state, completion result, and lifecycle counters. On cycle 9, the saved cycle-8 pointer’s resume/ack return `INT_MIN`, release returns 0, while cycle 9 remains pending with claim/outcome/ack all zero before its own ack. [Program.cs:185-219, 230-240](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/host/Program.cs); [sequential log:551-561, 564-602](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Distinguishing stale cycle-1 identity while cycle 9 is live:** The existing sequential mode does **not** do this. Its cycle-9 stale probe uses cycle 8’s distinct slot, so it establishes rejection of the immediately preceding completed token, not rejection of the saved cycle-1 pointer after that pointer has been reused for cycle 9. No cited mode/entrypoint presents cycle 1’s saved pointer during live cycle 9; the log only shows the same pointer value allocated again at generation 9. [bridge.c:103-110](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/bridge/bridge.c); [sequential log:26, 539-560](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Probe isolation:** Sequential cycles are ordered: cycle cleanup releases frames, token, and handle, and verifies zero live roots/tokens/active ownership before advancing. The predecessor probe occurs during the next operation’s pending phase; the log checks that its state is unchanged before that current operation’s ack and completion. This is isolation by sequencing, not independent cloned processes per probe. [sequential log:80-82, 95-106, 107-112](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

## Pointers

- `bridge.c:149-202` — token struct, generation field, pool and registry declarations.
- `bridge.c:86-110` — documented lifecycle and pointer-only non-live handling.
- `Program.cs:230-240` — host-retained entry fields.
- `run-sequential-200-seed7.log:26, 539-560` — cycle-1/cycle-9 pointer reuse and cycle-9 predecessor probe.
- `verify-step39.log:65-81` — preserved verifier records 200 cycles, 199 predecessor probes, and successful checks.

## Unconfirmed

- I did not inspect a separate authoritative “checkpoint” file or independently verify its supplied SHA-256. The evidence directory listing did not show a checkpoint file; the preserved `seq-summary.log` records source/build artifact hashes, not that checkpoint hash.
- I did not inspect or hash the compiler source or sequential runner source outside the preserved evidence paths. No fresh runs, builds, or tests were performed.
- The preserved cycle-9 probe does not verify behavior for presenting the stale cycle-1 pointer after slot 0 has been reused.

## Contradictions

- None found in the cited evidence.
