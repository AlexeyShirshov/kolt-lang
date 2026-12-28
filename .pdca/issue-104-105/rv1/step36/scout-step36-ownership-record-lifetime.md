## Answer

- **Bridge ownership record:** `struct KoltOwnershipRecord` contains only `void *token` and `int state` (`bridge/bridge.c:170–176`). Records occupy the fixed, static `g_ownership[KOLT_TOKEN_REGISTRY_MAX]` array (`bridge/bridge.c:146, 174`); registration writes the token value and `OPEN` state into that array (`bridge/bridge.c:233–242`). It is scalar bookkeeping, not a heap-allocated ownership object.
- **What it retains:** the record retains the token **pointer value** and the protocol state (`OPEN`, `RESUME_HELD`, `TEARDOWN_CLOSED`, or `RESUME_DONE`). It has no fields for a `GCHandle`, `Task`, continuation, coroutine frame, or token-owned heap object. The gate uses registry lookups on the pointer value; source comments state these decisions do not dereference the token (`bridge/bridge.c:475–478`). The static record survives token deallocation/process lifetime, so its continued existence alone does not establish that an operation resource leaked.
- **Separate operation resource and callback-wins trace:** the host allocates a `GCHandle` rooting the `Task<int>` and inserts it in `Table` at `host/Program.cs:336–342`. In `own-resume`, the continuation acquires ownership and uses the frame; after result extraction, the generated release path releases the handle before ownership release and before teardown’s wait returns (`observation-step36.md:124–143`; `logs/run-own-resume-seed7.log:74–80`, with the event sequence summarized at `observation-step36.md:159–167`). The preserved summary records `handleRelease=1/0`, `liveRoots=0`, and `releaseCount=1` (`logs/own-summary.log:4–5`).
- **Teardown-wins trace:** the same Task root is present before the attempts (`logs/run-own-teardown-seed7.log:27,63`). After teardown wins `OPEN→TEARDOWN_CLOSED`, the loop-owner destroys the child and parent, releases the token, then releases the handle; only afterward is the callback attempt released to enter the trampoline and refused (`observation-step36.md:196–214`; `logs/run-own-teardown-seed7.log:76–80`, with the remainder summarized at `observation-step36.md:225–238`). Summary evidence records `handleRelease=1/0`, `liveRoots=0`, and `releaseCount=1` (`logs/own-summary.log:6–7`).
- **Timing distinction:** the trace reports release of the separately acquired host `GCHandle` before process exit in both modes. It distinguishes that operation resource’s release from the static ownership record’s process-lifetime retention. The ownership record’s retained pointer value is not itself evidence of a retained `GCHandle`, Task, frame, or token allocation.

## Pointers

- Candidate/freeze identity stated in the preserved packet: `.pdca/issue-104-105/rv1/step36/check-packet-step36-pending-attestation.md:507–510` — HEAD `1bfac8f95ab788ebdbb5db333193346bb4626e38`, `N=36/r=1/n=1/3`.
- Bridge storage/layout and capacity: `.pdca/issue-104-105/rv1/step36/bridge/bridge.c:146–176`.
- Bridge registration and pointer-value lookup: `bridge/bridge.c:178–186, 233–243`; gate’s pointer-only description at `bridge/bridge.c:475–478`.
- Host handle allocation/storage: `.pdca/issue-104-105/rv1/step36/host/Program.cs:209–219, 336–342`; release removes the table entry and frees the root at `host/Program.cs:742–751`.
- Paired mode sequences and interpretation: `.pdca/issue-104-105/rv1/step36/observation-step36.md:124–143, 196–214`; summarized outcome counts at `logs/own-summary.log:4–7`.

## Unconfirmed

- The observation document records source SHA-256 values: bridge `b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490`, host `1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7`, compiler `7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d` (`observation-step36.md:48–56`). I did not independently recompute these hashes.
- The requested evidence establishes host `GCHandle` release counts/timing and static record layout; it does not provide a heap census or general proof that no other runtime resource remains retained. The preserved scope explicitly excludes ABA/token-address reuse and general registry guarantees (`observation-step36.md:371–381`).

## Contradictions

- Не обнаружены.
