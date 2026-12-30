# Step 2 — isolated libuv host (#104, 104-HOST-1..3)

Standalone C++20 host using the libuv C API. No LLVM, no C++ coroutines
(`co_await`), no hand-written state machine, no Kolt compiler integration,
no normal-build changes, no production compiler/backend/stdlib changes.

## What it proves (success path only)

One real asynchronous `uv_fs_read` of a known fixture file
(`libuv-host-step2-ok\n`, 20 bytes), driven entirely by `uv_run`:

- **104-HOST-1** — the read bytes equal the known expected bytes.
- **104-HOST-2** — `uv_fs_read` submission returns to the host before the
  read callback is delivered (`read_submit_returned` seq < `read_callback`
  seq); the single callback runs on the loop-owner thread
  (`THREAD_MATCH=1`, OS tids recorded). No claim is made about whether the
  libuv worker already finished physical I/O at submit-return time.
- **104-HOST-3** — request and buffer stay valid until the read callback
  has validated the bytes; `uv_fs_req_cleanup` runs exactly once per
  request (open/read/close counts are all 1) and `uv_loop_close` returns 0
  with no live loop handles. Observed behaviour on the success path only —
  not a static lifetime guarantee, and error/cancellation/race paths are
  out of scope for this step.

## Ownership (success path)

The heap `Op` owns the three `uv_fs_t` requests, the file handle and the
read buffer until after `uv_run` drains. Open callback cleans the open
request once and submits the read; read callback validates the bytes,
cleans the read request once and submits close; close callback cleans the
close request once. Loop closes after all three cleanups. See the header
comment in `src/host.cpp`.

## Build and run (exact forms used for evidence)

```
python3 .pdca/issue-104-105/rv1/step2/run_host.py --run-id step2-run-001
```

The runner performs, with each argv/exit recorded in `logs/run-<id>.log`:

```
g++ -std=c++20 -O2 -Wall -Wextra -Werror <step2>/src/host.cpp -o <step2>/build/host -luv
<step2>/build/host <step2>/build/input.txt
```

Versions/target are read at run time by the runner (`g++ --version`,
`/usr/include/uv/version.h` macros, `platform`) and recorded in the log.
Known environment at authoring: GCC/G++ 11.4.0, libuv 1.43.0, linux-x64.

## Input/path boundary

The only input is a local file path passed as `argv[1]` by the local
operator (empty or >4096 chars rejected; opened `O_RDONLY`). No network,
no credentials, no external untrusted input in the deployment sense of
this isolated experiment; the runner constructs all paths internally and
never interpolates shell input.

## Remainder (unchanged, not delivered here)

All LLVM-dependent #104 requirements (IRBuilder generator, verification,
lowering, generated-coroutine execution, native handoff, O0/O2 and
direct/indirect comparisons, measurements, synchronous baseline #62 sans
LLVM provisioning) and all of #105 remain the remainder. #105 is not
opened before #104 completes.
