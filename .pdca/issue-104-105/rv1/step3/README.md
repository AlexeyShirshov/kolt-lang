# Step 3 — immediate uv_fs_read submission rejection (#104, 104-HOST-REJECT-1..3)

Successor of the accepted Step 2 standalone host (Step 2 files are untouched).
No LLVM, no C++ coroutines, no Kolt integration, no normal-build changes.

## What it proves (in this isolated scenario only)

One deterministic **immediate submission failure** of `uv_fs_read`, injected
at the submission wrapper, plus the preserved successful path:

- **104-HOST-REJECT-1** — the rejected submission returns `UV_EINVAL`
  immediately and yields exactly one visible error outcome
  (`RESULT=FAIL_SUBMIT_REJECTED`, host exit 1 — recorded by the runner as an
  expected-negative run). The failure is at read *submission*, not file
  open and not a late callback error. Injected status is kept separate from
  any status actually returned by libuv: inject mode never calls libuv
  (`LIBUV_RC=NOT_CALLED`, `FAULT_INJECTION … action=read_submit_rejected_without_libuv_call`),
  while the unflagged mode reports `READ_SUBMIT_SOURCE=LIBUV` with the real
  `LIBUV_RC`. Submission is bound to `op_id=1` in the trace.
- **104-HOST-REJECT-2** — no read callback is delivered for the rejected
  request (`READ_CALLBACK_COUNT=0`, no `read_callback` event) and the host
  does not wait for one: it cleans up, submits close, and `uv_run` drains
  through the close callback alone (no loop stop is used on this path), so
  the clean finish cannot be mistaken for a timeout stop. Event order
  `read_submit_returned → read_cleanup → close_callback → loop close rc=0`
  is preserved in the reject log.
- **104-HOST-REJECT-3** — resources acquired before the rejection are
  released exactly once: open request (in the open callback), read request
  (guarded exactly-once cleanup on the reject path), close request (in the
  close callback); the buffer is not read after cleanup (reject path copies
  no bytes; success path copies before cleanup) and the heap `Op` is freed
  only after loop close. The successful path is unchanged from Step 2 and
  both scenarios run in every invocation.

This is observed behaviour on this one scenario (Linux x86_64, g++ 11.4.0,
libuv 1.43.0), not a static ownership proof. Asynchronous callback failure,
cancellation and races are out of scope and are not credited; the host
callback is not a generated-coroutine resume.

## Ownership and bounds (also generated into each run log)

The heap `Op` owns the three `uv_fs_t` requests, the file handle and the
64-byte read buffer; `Op::buf` is a view into that buffer. Input is bounded:
exactly one nonempty path argument (≤ 4096 chars, opened `O_RDONLY`) plus at
most the exact flag `--inject-read-submit-failure`; one 64-byte buffer at
offset 0; each runner command has a 60 s timeout and a timeout is recorded
as a failed run. The runner captures combined output without a byte cap;
this host emits only fixed-format lines, so captures stay small. Full
line-bound anchors for every ownership/bounds claim are printed as
`SOURCE_OBS …=src/host.cpp:<line>` in each run log, bound to the logged
source sha256.

## Build and run (exact forms used for evidence)

```
python3 .pdca/issue-104-105/rv1/step3/run_host.py --run-id step3-run-001
python3 .pdca/issue-104-105/rv1/step3/collect_compat.py
```

Per scenario the runner rebuilds fresh (`g++ -std=c++20 -O2 -Wall -Wextra
-Werror src/host.cpp -o build/host -luv`), runs `build/host build/input.txt`
(success) and `build/host build/input.txt --inject-read-submit-failure`
(reject), and writes a separate source-bound log per scenario
(`logs/run-<id>-success.log`, `logs/run-<id>-reject.log`) with argv, UTC
windows, exits, versions and full stdout/stderr. The compiled binary is
removed after the runs; the fixture `build/input.txt` is the same known
20-byte content as Step 2.

## Remainder (unchanged, not delivered here)

All LLVM-dependent #104 requirements and all of #105; asynchronous
callback failure, cancellation and race handling of the host. #105 is not
opened before #104 completes.
