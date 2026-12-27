# Step 4 — real async uv_fs_read error via read callback (#104, 104-HOST-ASYNC-1..3)

Successor of the accepted Step 3 standalone host (Step 2 and Step 3 files are
untouched). No LLVM, no C++ coroutines, no Kolt integration, no normal-build
changes.

## What it proves (in this isolated scenario only)

One **real asynchronous read error**: libuv accepts the `uv_fs_read`
submission, returns control to the host, then delivers the error through the
read callback — plus the two preserved Step 3 paths on the same candidate:

- **104-HOST-ASYNC-1** — in the managed error scenario (not cancellation) the
  real submission is accepted: the trace records the same request pointer for
  submission, callback and cleanup (`ASYNC_READ_SUBMIT … real_libuv_call=1`,
  `read_submit_returned rc=0 source=LIBUV op_id=1`, then exactly one
  `read_callback` on the loop-owner thread with `result=-21` = `UV_EISDIR`,
  checked by the runner against `-errno.EISDIR`). The trigger is a runner-created
  **directory** passed as the path argument: `uv_fs_open(O_RDONLY)` succeeds on
  it, and libuv's worker `pread` fails with `EISDIR`, delivered as
  `req->result<0` in the callback. Nothing is injected in this mode
  (`INJECTED_RC=NOT_INJECTED`, no `FAULT_INJECTION` line), so the negative
  result demonstrably originates in libuv/OS, distinguishable from the Step 3
  immediate rejection (`LIBUV_RC=NOT_CALLED`, no callback) and from any
  host-fabricated status.
- **104-HOST-ASYNC-2** — the host emits exactly one terminal error outcome
  (`RESULT=FAIL_ASYNC_READ_ERROR`, host exit 1 — recorded by the runner as an
  expected-negative run). It never reports a successful read: `READ_LEN=-1`,
  `READ_HEX` empty, no `READ_CALLBACK_VALIDATED` line.
- **104-HOST-ASYNC-3** — the request and buffer stay valid until the callback
  has observed the result; cleanup then runs exactly once per request
  (open/read/close counts 1/1/1, a single `read_cleanup` event, no double
  cleanup), the close callback follows cleanup, `uv_run` drains naturally,
  and the loop closes cleanly (`LOOP_CLOSE_RC=0`). The buffer's bytes are
  never consumed on the async path. The preserved success and immediate-reject
  paths run on the same candidate in every invocation.

This is observed behaviour on this one scenario (Linux x86_64, g++ 11.4.0,
libuv 1.43.0; repeated), not a static ownership proof. Cancellation, races,
static ownership guarantees and coroutine execution are out of scope and are
not credited; the host callback is not a generated-coroutine resume.

## Ownership and bounds (also generated into each run log)

The heap `Op` owns the three `uv_fs_t` requests, the file handle and the
64-byte read buffer; `Op::buf` is a view into that buffer. Input is bounded:
exactly one nonempty path argument (≤ 4096 chars, opened `O_RDONLY`) plus at
most one exact mode flag (`--inject-read-submit-failure` xor
`--async-read-error`); one 64-byte buffer at offset 0; each runner command has
a 60 s timeout and a timeout is recorded as a failed run. The runner captures
combined output without a byte cap; this host emits only fixed-format lines,
so captures stay small. Full line-bound anchors for every ownership/bounds
claim are printed as `SOURCE_OBS …=src/host.cpp:<line>` in each run log,
bound to the logged source sha256.

## Build and run (exact forms used for evidence)

```
python3 .pdca/issue-104-105/rv1/step4/run_host.py --run-id step4-run-002
python3 .pdca/issue-104-105/rv1/step4/probe_asan.py
python3 .pdca/issue-104-105/rv1/step4/collect_compat.py
```

Per scenario the runner rebuilds fresh (`g++ -std=c++20 -O2 -Wall -Wextra
-Werror src/host.cpp -o build/host -luv`), runs `build/host build/input.txt`
(success), `build/host build/input.txt --inject-read-submit-failure` (reject)
and `build/host build/inputdir --async-read-error` (async; the runner creates
`build/inputdir` as the trigger directory), and writes a separate source-bound
log per scenario (`logs/run-<id>-success.log`, `logs/run-<id>-reject.log`,
`logs/run-<id>-async.log`) with argv, UTC windows, exits, versions and full
stdout/stderr. The compiled binary is removed after the runs; the fixture
`build/input.txt` is the same known 20-byte content as Steps 2–3.

## Remainder (unchanged, not delivered here)

All LLVM-dependent #104 requirements and all of #105; cancellation and race
handling of the host. #105 is not opened before #104 completes.
