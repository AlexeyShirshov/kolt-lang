# Step 5 — real cancellation of an accepted uv_fs_read (#104, 104-HOST-CANCEL-1..3)

Successor of the accepted Step 4 standalone host (Step 2, Step 3 and Step 4
files are untouched). No LLVM, no C++ coroutines, no Kolt integration, no
normal-build changes.

## What it proves (in this isolated scenario only)

One **real cancellation of an already accepted `uv_fs_read`** — plus the three
preserved Step 4 paths on the same candidate:

- **104-HOST-CANCEL-1** — the submission is accepted by real libuv first
  (`read_submit_returned rc=0 source=LIBUV`, `LIBUV_RC=0`, `INJECTED_RC=
  NOT_INJECTED`, `CANCEL_READ_SUBMIT … real_libuv_call=1`). Then the host
  calls `uv_cancel` on that same request on the loop-owner thread and libuv
  accepts the cancellation (`cancel_returned rc=0`, `CANCEL_RC=0`,
  `CANCEL_ACCEPTED=1`). Exactly one read callback for the same request
  pointer follows on the loop-owner thread with `result=-125` =
  `UV_ECANCELED` (checked against `-errno.ECANCELED`), and the host emits
  exactly one terminal cancelled outcome (`RESULT=FAIL_READ_CANCELLED`,
  host exit 1 — recorded as expected-negative). No successful read is ever
  reported (`READ_LEN=-1`, `READ_HEX` empty, no `READ_CALLBACK_VALIDATED`).
  This is behaviourally distinct from the Step 3 immediate rejection (no
  libuv call, no callback), from the Step 4 async error (`UV_EISDIR` via
  callback without any cancel), and from a cancel libuv did not accept.
- **104-HOST-CANCEL-2** — cancellation acceptance is not completion. The
  controlled method: the host forces `UV_THREADPOOL_SIZE=1` (runner env and
  host `setenv` before first pool use), submits a blocking `uv_queue_work`
  blocker and observes it started (`blocker_started_observed`) *before*
  submitting the read, so the accepted read is queued-not-started when
  `uv_cancel` is called. After `cancel_returned` (seq 8) the host does not
  clean up the request, does not touch the buffer and does not submit close;
  it only releases the blocker. The terminal callback (seq 10), the
  exactly-once `uv_fs_req_cleanup` (seq 11) and only then the first buffer
  touch — a `memset` recorded as `buffer_reusable_after_completion`
  (seq 12) — follow. The safe reuse point is therefore demonstrably after
  actual completion + cleanup, never at cancel acceptance (libuv docs:
  cancelled callbacks arrive in the future; freeing the request before the
  callback is unsafe).
- **104-HOST-CANCEL-3** — resources are released exactly once (open/read/
  close cleanup counts 1/1/1, single `read_cleanup` and single
  `read_callback` events, no double cleanup), the blocker after-callback
  runs once with status 0, no late access or second outcome is observed,
  `uv_run` drains naturally and the loop closes cleanly
  (`LOOP_ALIVE_AFTER_RUN=0`, `LOOP_CLOSE_RC=0`). The preserved success,
  immediate-reject and async-error paths run on the same candidate in every
  invocation.

This is observed behaviour on this one scenario (Linux x86_64, g++ 11.4.0,
libuv 1.43.0; repeated), not a static ownership proof and not a
cancel-vs-completion race test. Static ownership guarantees, coroutine
execution, LLVM lowering and the full gate are out of scope and are not
credited; the host callback is not a generated-coroutine resume.

## Ownership and bounds (also generated into each run log)

The heap `Op` owns the three `uv_fs_t` requests, the `blocker_req`
(`uv_work_t`), the file handle and the 64-byte read buffer; `Op::buf` is a
view into that buffer. The blocker work callback runs on the threadpool
thread and touches only mutex-guarded flags (never the loop-owned sequence
counter); its after callback runs on the loop thread. Input is bounded:
exactly one nonempty path argument (≤ 4096 chars, opened `O_RDONLY`) plus
at most one exact mode flag (`--inject-read-submit-failure` xor
`--async-read-error` xor `--cancel-accepted-read`); one 64-byte buffer at
offset 0; cancel mode additionally bounds the pool to one thread
(`UV_THREADPOOL_SIZE=1`); each runner command has a 60 s timeout and a
timeout is recorded as a failed run. The runner captures combined output
without a byte cap; this host emits only fixed-format lines, so captures
stay small. Full line-bound anchors for every ownership/bounds claim are
printed as `SOURCE_OBS …=src/host.cpp:<line>` in each run log, bound to the
logged source sha256.

## Build and run (exact forms used for evidence)

```
python3 .pdca/issue-104-105/rv1/step5/run_host.py --run-id step5-run-002
python3 .pdca/issue-104-105/rv1/step5/probe_asan.py
python3 .pdca/issue-104-105/rv1/step5/collect_compat.py
python3 .pdca/issue-104-105/rv1/step5/collect_task_start_compat.py
```

Per scenario the runner rebuilds fresh (`g++ -std=c++20 -O2 -Wall -Wextra
-Werror src/host.cpp -o build/host -luv`) and runs success (`build/host
build/input.txt`), reject (`… --inject-read-submit-failure`), async
(`build/host build/inputdir --async-read-error`; the runner creates
`build/inputdir` as the trigger directory) and cancel
(`UV_THREADPOOL_SIZE=1 build/host build/input.txt
--cancel-accepted-read`), writing a separate source-bound log per scenario
(`logs/run-<id>-success.log`, `-reject.log`, `-async.log`, `-cancel.log`)
with argv, env, UTC windows, exits, versions and full stdout/stderr. The
compiled binary is removed after the runs; the fixture `build/input.txt` is
the same known 20-byte content as Steps 2–4.

## Remainder (unchanged, not delivered here)

All LLVM-dependent #104 requirements (including a cancel-vs-completion
race scenario, static ownership guarantees, IRBuilder generation/
verification/lowering, generated-coroutine execution and both native
handoff orders, O0/O2 + direct/indirect measurements and the synchronous
#62 baseline without LLVM provisioning) and all of #105. #105 is not
opened before #104 completes.
