# DO report — Step 2 (candidate freeze, pending attestation)

Executor: pdca-executor (fresh sole writer), provider opencode-go, model muse-ember-1.1 (self-report).
Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105 (confirmed via `git rev-parse --show-toplevel` before any write).
HEAD at opening: f9232616a2cf2a795f57e41c740aa4852e8f171a (accepted Step 1, ACT closed). Branch: experiment/104-105-native-async.
Status: .pdca/status/issue-104-105.md. Evidence root: .pdca/issue-104-105/rv1/step2/.
Counters opened: N=1 / r=1 / n=1/3. Form: pdca-incremental. Overlay: pdca-coder (Step 2).
Boundary plan: .pdca/issue-104-105/rv1/plan-step2-boundary.md sha256 3087f845f5f05cb178b69ad0397809b4aa3ca44207b987ca66c95c10844f41a1.
Boundary checkpoint attested by primary: both copies sha256 8638d30c90027482fa511ad07de3f302ca28da7a86687072220b57480642170b (log: ../logs/external-checkpoint-copy-boundary-step2.log).

## Delivered candidate (isolated; no LLVM, no coroutine)

- `src/host.cpp` — C++20 standalone libuv host. Async `uv_fs_open` → async `uv_fs_read` (one successful read) → async `uv_fs_close`, all driven by `uv_run` on the main (loop-owner) thread. Emits sequenced EVENT lines (OS tids via gettid), per-request `req_ptr` identities, read hex, exactly-once cleanup counts and loop-close status. Ownership documented in the file header and README.
- `run_host.py` — source-bound runner: writes the known 20-byte fixture, deletes any stale binary, builds with the recorded argv (`g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp -o build/host -luv`), runs the binary, verifies HOST-1..3 checks, writes the full run record log (argv, UTC window, exits, versions g++/libuv/target, counts) and exits nonzero on any failure.
- `collect_compat.py` + `logs/compat-step2.log` — backward-compatible comparison vs the Step 1 accepted tree.
- `README.md` — exact build/run forms, ownership model, input/path boundary, remainder.
- `build/input.txt` — generated known fixture (20 bytes, sha256 97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01). The compiled binary is reproducible output of the runner and was removed after the runs; the runner rebuilds it fresh every run.

Context7 before libuv code: `resolve-library-id` returned `/libuv/libuv` (and `/websites/libuv_en`); `query-docs` (`uv_fs_read async callback uv_fs_open uv_fs_close uv_buf_init uv_run ownership request buffer cleanup`, language C) returned the `uv_fs_read`/`uv_fs_open`/`uv_fs_close`/`uv_fs_req_cleanup` signatures used. API fact learned from the local header/compile: `uv_fs_t` carries the outcome in `result` (negative on error), not a `status` member — see failed run-001 below.

## Runs (each recorded separately; full logs under logs/)

| Run ID | Command (argv in log) | Exit | Key numbers | Log |
|---|---|---|---|---|
| step2-run-001-build + (no host run) | g++ … src/host.cpp -o build/host -luv | 1 | checks 1/17 passed; compile error: `uv_fs_t` has no member `status` (3 sites) | logs/run-step2-run-001.log |
| step2-run-002-build | g++ … (same argv) | 0 | warnings 0 (-Werror) | logs/run-step2-run-002.log |
| step2-run-002 | build/host build/input.txt | 0 | checks 18/18 passed, 0 failed; READ_LEN=20; bytes == fixture (sha256 97f0dbc8…); events 1..7 with read_submit_returned(4) < read_callback(5) < read_cleanup(6) < close_callback(7); THREAD_MATCH=1; cleanup counts open/read/close = 1/1/1; LOOP_ALIVE_AFTER_RUN=0; LOOP_CLOSE_RC=0; selected=1 binary run | logs/run-step2-run-002.log |
| step2-run-003 build+host | same argv, fresh build | 0 / 0 | checks 18/18 passed, 0 failed (independent repetition) | logs/run-step2-run-003.log |
| compat-step2 | python3 collect_compat.py | 0 | COMPAT_RESULT=PASS; HEAD f9232616a…; tracked touches only .pdca/status/issue-104-105.md; no test/src/production touches | logs/compat-step2.log |

Versions/target (from run logs, read at run time): g++ (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0; libuv 1.43.0 (`/usr/include/uv/version.h`); Linux x86_64 (WSL2, glibc 2.35).

Criteria mapping (DO evidence only; verdict belongs to CHECK):
- 104-HOST-1: build exit 0 and read bytes equal the known fixture in runs 002/003.
- 104-HOST-2: sequenced events prove submit-return before callback delivery and callback on the loop-owner tid; no worker-progress claim made.
- 104-HOST-3: cleanup counts exactly 1 per request, ordered after validated callback use, loop alive=0 after run and loop_close rc=0 (success path only).

Compatibility (pdca-coder §Existing-test compatibility): mode `backward-compatible`. Baseline = tree at accepted Step 1 (HEAD f9232616a…). No existing test, production compiler/backend/stdlib, normal-build file or public contract was changed; no existing test was edited, deleted, skipped or weakened. Existing tests were not run because none changed (recorded in the compat log; JDK/full gate not claimed and not blocking this isolated host per the boundary PLAN). No unauthorized public-contract change is involved (new isolated files under the evidence root only).

Not delivered / remainder (preserved, not claimed): all LLVM-dependent #104 requirements (IRBuilder generator incl. IR snapshots, verify, lowering, generated-coroutine execution and continuation, native handoff orderings, O0/O2 and direct/indirect comparisons, measurements, synchronous baseline #62 without LLVM provisioning), error/cancellation/race paths of the host, and all of #105. #105 remains unopened until #104 completes. Unblocking need for the LLVM remainder stays: a usable versioned LLVM C++ dev kit path or explicit permission for a concrete local provisioning route (no sudo assumed).

Git: no commit created (commit only after independent CHECK acceptance); no push/PR/publication. Status freeze + external checkpoint refresh follow this report; status is not modified after the freeze copy pending fresh primary attestation. The CHECK packet (`check-packet-step2-pending-attestation.md`) is pending attestation and is not a ready receipt.
