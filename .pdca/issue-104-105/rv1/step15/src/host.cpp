// Step 15 (#104) -- successor of the accepted Step 14 adapter/host:
// standalone adapter/host that executes the GENERATED coroutine from the
// accepted Step 10 object, now delivering BOTH native-handoff orderings
// through a native test hook (publish_hook_outcome), with the accepted
// real success (Step 11), injected immediate-rejection (Step 12), real
// async-error (Step 13) and real queued-cancellation (Step 14) paths
// preserved unchanged in the same binary as controls. In the hook modes
// uv_fs_read is NEVER called (SUBMIT_SOURCE=HOOK, LIBUV_RC=NOT_CALLED,
// READ_CALLBACK_COUNT=0): adapter_submit_read returns the hook
// acceptance value 0 to the generated ramp, the ramp suspends pending
// (done=false), and the hook outcome (tag=1, hook payload in the
// operation record -- NOT bytes read from the file) is published either
//   before yield: after the generated ramp has actually RETURNED to the
//     host (the real yield-acknowledgement point: adapter_coro_done==
//     false can now be observed) but BEFORE the host records
//     yield_confirmed=true. No resume is attempted at publication
//     (resume_count stays 0 in the publish event); the host then records
//     yieldConfirmed and, in that same serialization point, RECHECKS the
//     already-published outcome (hook_yield_recheck) before claiming
//     the single resume -- so a wakeup published in this window is not
//     lost and the still-active/unconfirmed frame is never re-entered.
//   after yield (--hook-outcome-after-yield): the host records
//     yield_confirmed first (frame held suspended in the operation
//     record), starts a 0ms one-shot uv_timer, and returns into uv_run;
//     the timer callback on the loop-owner thread publishes the hook
//     outcome and claims the single resume of the SAME frame.
// In each hook run the GENERATED continuation consumes the published
// outcome after exactly one resume (validate.success: tag/count/first
// getters, first byte compared against trunc(seed+41) recomputed from
// the seed spilled in the generated frame), the frame is destroyed
// exactly once, and the loop closes cleanly. Hook events are labelled
// source=HOOK everywhere; the hook payload ("hook-step15-ok\n", first
// byte 'h') deliberately differs from the fixture's first byte ('l'),
// so a stored result_valid=true in hook mode cannot be a file read.
// (The uv_fs_open/uv_fs_close around the hook runs are real libuv
// operations on the known fixture; they are not a read completion and
// no read callback exists to confuse them with.)
//
// Step 14 behaviour preserved below: ONE REAL cancellation of an
// already ACCEPTED, not-yet-started uv_fs_read (accepted by libuv,
// then cancelled while queued behind a blocker occupying the sole
// threadpool thread), handled by the GENERATED continuation after
// exactly one resume of the same frame. The cancel trigger reuses the trigger
// of the accepted standalone Step 5 host (blocker + single-thread pool +
// uv_cancel on the queued read) at the adapter_submit_read boundary;
// per the libuv contract (Context7 /libuv/libuv, uv_cancel): cancelling
// a pending uv_fs_t request succeeds only while it has not started,
// the callback is invoked some time in the future with
// req->result=UV_ECANCELED, and it is not safe to free the request (or
// reuse the buffer) until that callback.
//
// The generated module (accepted Step 9 post-lowering IR, emitted as the
// accepted Step 10 object) defines suspend_read(seed, op, buf) -> handle
// plus the caller-side helpers adapter_coro_done / adapter_resume_or_destroy,
// and leaves seven adapter_* operations external. This file provides those
// operations for real (no fake callback, no hand-written coroutine):
//
//   adapter_submit_read(op, buf)      -> success mode: real uv_fs_read
//                                        submitted from inside the generated
//                                        ramp, before the ramp returns to the
//                                        host. Reject mode (flag
//                                        --inject-read-submit-failure):
//                                        returns UV_EINVAL (-22)
//                                        deterministically WITHOUT calling
//                                        uv_fs_read; libuv is never invoked
//                                        on this path, so the status is
//                                        INJECTED and is never presented as
//                                        an error actually returned by libuv
//                                        (SUBMIT_SOURCE=INJECTED,
//                                        LIBUV_RC=NOT_CALLED in the summary).
//   adapter_cleanup_request_once(op)  -> guarded exactly-once cleanup of the
//                                        read request; called by the
//                                        GENERATED submit.rejected branch
//                                        (never on the success path)
//   adapter_publish_submit_rejected   -> records a submit rejection; called
//                                        by the GENERATED submit.rejected
//                                        branch (never on the success path)
//   adapter_outcome_tag/count/first   -> terminal outcome published by the
//                                        host callback into the op record
//   adapter_store_result_valid(op, v) -> bool stored by the GENERATED
//                                        continuation after it recomputes
//                                        trunc(seed + 41) from the seed it
//                                        spilled in its frame before suspend
//                                        and compares it with the first byte
//   adapter_outcome_tag(op) on the async-error and cancel paths returns
//                                        2 (the adapter's non-success
//                                        publication for a libuv callback
//                                        error/cancellation; the
//                                        generated code is unchanged and
//                                        tests only tag==1, everything else
//                                        takes its validate.failure branch).
//                                        No new ABI error format is used:
//                                        the existing i32 tag/count/first
//                                        getters are the publication
//                                        surface, and the actual libuv
//                                        error code is additionally kept
//                                        in the adapter record
//                                        (outcome_error_rc, printed in the
//                                        outcome_published event/summary).
//
// Reject sequence (this step's new path; all on the loop-owner thread):
//   uv_fs_open (async) -> open callback cleans open_req once -> host calls
//   suspend_read -> generated ramp spills seed/op/buf, calls
//   adapter_submit_read which returns the INJECTED UV_EINVAL without
//   calling uv_fs_read -> the generated ramp's rc<0 test takes its
//   submit.rejected branch BEFORE any pending suspend: generated code
//   calls adapter_cleanup_request_once (read request cleaned exactly
//   once), adapter_publish_submit_rejected(rc) and
//   adapter_store_result_valid(false), then reaches its final suspend
//   (ResumeFn=null) and returns the handle to the host with done=true.
//   The host distinguishes this terminal final_suspend from a pending
//   yield (done=false): it records terminal_submit_rejected_detected,
//   destroys the frame exactly once, records the buffer reuse point after
//   cleanup+publish+destroy, and submits uv_fs_close. No read request was
//   ever accepted by libuv, so per the libuv contract no read callback
//   can arrive and none is awaited (uv_run drains via the close callback
//   alone; the loop is never stopped to fake absence). No resume is
//   performed and the outcome getters are never called on this path.
//   Host records exactly one terminal failure outcome
//   (RESULT=FAIL_SUBMIT_REJECTED_FROM_GENERATED, exit 1 expected-negative).
//
// Async-error sequence (this step's new path; flag
// --async-read-error, runner passes a DIRECTORY path):
//   uv_fs_open(O_RDONLY) on a directory succeeds on Linux -> open
//   callback cleans open_req once -> host calls suspend_read ->
//   generated ramp spills seed/op/buf, calls adapter_submit_read which
//   makes the REAL uv_fs_read call (rc=0, source=LIBUV: the request is
//   ACCEPTED by libuv) -> ramp suspends (pending yield, done=false) and
//   returns the frame handle to the host BEFORE any callback ->
//   host returns into uv_run -> the terminal read callback of the SAME
//   request on the loop-owner thread receives req->result<0 from libuv
//   itself (the worker pread on the directory descriptor fails with
//   EISDIR; UV_EISDIR, not cancellation and not injected) -> host
//   copies NO bytes, cleans the read request exactly once, publishes
//   the non-success outcome (tag=2, error_rc=req->result), and claims
//   the single transition: adapter_resume_or_destroy(handle, false) ->
//   exactly one resume of the same frame. Inside that resume the
//   GENERATED continuation reads adapter_outcome_tag (value=2),
//   takes its validate.failure branch (post IR), does NOT call the
//   count/first getters, and stores result_valid=false -- an observed
//   generated non-success action after resume, seq-bound to the
//   callback error, distinct from the initial frame value, from the
//   submit.rejected branch (no resume, no tag call) and from a
//   validate.success seed-mismatch (tag=1, all getters called) ->
//   resume returns done=true -> buffer reuse point recorded (memset
//   after callback + cleanup + resume), frame destroyed exactly once,
//   uv_fs_close completes cleanly. Host records exactly one terminal
//   failure outcome (RESULT=FAIL_ASYNC_READ_ERROR_FROM_GENERATED,
//   exit 1 expected-negative); no successful result is reported. The
//   host fabricates nothing in this mode: the negative result
//   originates in libuv/OS (same trigger as accepted standalone
//   Step 4); only its publication to the resumed continuation is
//   adapter work.
//
// Cancel sequence (this step's new path; flag --cancel-accepted-read,
// runner passes a regular file and UV_THREADPOOL_SIZE=1):
//   main sets UV_THREADPOOL_SIZE=1 (setenv, before any threadpool
//   submission; the runner passes the same env) -> uv_fs_open (async) ->
//   open callback cleans open_req once -> host calls suspend_read ->
//   generated ramp spills seed/op/buf, calls adapter_submit_read which,
//   in cancel mode, FIRST queues a blocking uv_queue_work "blocker" and
//   waits (on the loop thread, via mutex/cv) until the blocker is
//   observed running on the sole pool thread, ONLY THEN makes the REAL
//   uv_fs_read call (rc=0, source=LIBUV: ACCEPTED and queued behind the
//   blocker, i.e. not started) -> ramp suspends (pending yield,
//   done=false) and returns the frame handle to the host BEFORE any
//   callback -> still inside the open callback on the loop thread, the
//   host NOW calls uv_cancel on that SAME read request
//   (cancel_requested/cancel_returned events AFTER yield_confirmed;
//   rc=0 means the cancellation was ACCEPTED by libuv, not that the
//   read completed: no cleanup, no buffer touch, no close is done at
//   this point) -> host releases the blocker and returns into uv_run ->
//   the terminal read callback of the SAME request on the loop-owner
//   thread receives req->result=UV_ECANCELED from libuv itself (not
//   cancellation refused late, not injected, not synthetic) -> host
//   copies NO bytes, cleans the read request exactly once, publishes
//   the non-success outcome (tag=2, error_rc=UV_ECANCELED) and claims
//   the single transition: adapter_resume_or_destroy(handle, false) ->
//   exactly one resume of the same frame. Inside that resume the
//   GENERATED continuation reads adapter_outcome_tag (value=2), takes
//   its validate.failure branch (post IR), does NOT call the count/
//   first getters, and stores result_valid=false -- an observed
//   generated non-success action after resume, seq-bound to the
//   ECANCELED callback, distinct from the initial frame value, from
//   the submit.rejected branch (no resume, no tag call) -> resume
//   returns done=true -> buffer reuse point recorded (memset after
//   callback + cleanup + publish + resume; the first buffer touch
//   after cancel acceptance), frame destroyed exactly once,
//   uv_fs_close completes cleanly. Host records exactly one terminal
//   failure outcome (RESULT=FAIL_READ_CANCELLED_FROM_GENERATED, exit 1
//   expected-negative); no successful result is reported. The host
//   fabricates nothing in this mode: submit rc, uv_cancel rc and the
//   callback result are the real libuv values, recorded separately;
//   only the publication to the resumed continuation and the cancel
//   call itself are adapter work. The blocker work callback runs on
//   the pool thread and touches only mutex-guarded flags (no seq, no
//   printf: the loop thread owns sequencing); its after callback runs
//   on the loop thread and is recorded (blocker_after, status 0).
//
// Sequence on the successful path (unchanged from Step 11; all on the
// loop-owner thread except libuv's internal worker, which never touches
// Op or the frame):
//   uv_fs_open (async) -> open callback cleans open_req once -> host calls
//   suspend_read -> generated ramp spills seed/op/buf, calls
//   adapter_submit_read (real uv_fs_read, rc recorded) -> ramp returns the
//   frame handle to the host (yield): host records done=false via the
//   generated adapter_coro_done and yield_confirmed -> host returns into
//   uv_run -> terminal read callback of the SAME request on the loop thread
//   copies the bytes out of the buffer, cleans the read request exactly
//   once, publishes the outcome (tag=1, count, first byte of the copy), and
//   claims the single transition: adapter_resume_or_destroy(handle, false)
//   (generated helper -> frame resume slot). Inside that one resume the
//   generated code reads the outcome through the getters above, recomputes
//   the expected byte from the saved seed, and stores result_valid.
//   After the resume returns (done=true), the buffer's safe reuse point is
//   recorded (memset after callback + cleanup + resume), the frame is
//   destroyed exactly once via adapter_resume_or_destroy(handle, true)
//   (generated destroy slot frees the frame), and uv_fs_close completes
//   the single operation. Request/buffer stay valid from accepted submit
//   until the terminal callback and its exactly-once cleanup; the copied
//   bytes (not the live buffer) are what the resumed continuation reads.
//
// Ownership: Op (heap, this host) owns open/read/close uv_fs_t storage, the
// file handle, the 64-byte buffer and the outcome copy. The coroutine frame
// is malloc'd by the generated ramp and freed by the generated destroy
// body. libuv borrows read_req + buffer between submit acceptance and the
// terminal callback. On the reject path the buffer bytes are never
// handed to libuv and never read; the reuse point is recorded only after
// the generated cleanup, rejection publication and frame destroy. On
// the async-error path the buffer stays valid from accepted submit
// until the terminal callback (libuv borrowed it; no bytes are copied
// out on error), and the reuse point is recorded only after callback +
// exactly-once cleanup + outcome publication + the single generated
// resume. On the cancel path the buffer and request likewise stay
// valid from accepted submit until the terminal ECANCELED callback --
// in particular through the uv_cancel acceptance point, which is NOT
// completion -- and the reuse point is recorded only after callback +
// exactly-once cleanup + outcome publication + the single generated
// resume. Op additionally owns blocker_req (uv_work_t storage) in
// cancel mode. No CLR/Kolt integration and no late-refusal/race/
// handoff scenario is delivered by this step.
//
// Usage: host <known-input-path> <seed-decimal>
//        [--inject-read-submit-failure | --async-read-error |
//         --cancel-accepted-read | --hook-outcome-before-yield |
//         --hook-outcome-after-yield]
// The caller chooses seed so that trunc(seed+41) equals the fixture's first
// byte for the successful run; the validation itself happens in generated
// code, not here. Host exit 0 iff the generated continuation stored
// result_valid=true and every exactly-once/order condition held (success
// mode). In reject mode the expected host exit is 1
// (RESULT=FAIL_SUBMIT_REJECTED_FROM_GENERATED) exactly when every
// terminal-rejection condition held. In async-error mode the expected
// host exit is 1 (RESULT=FAIL_ASYNC_READ_ERROR_FROM_GENERATED) exactly
// when the accepted-submit / return-before-callback / real callback
// error / single generated resume + validate.failure conditions held.
// In cancel mode the expected host exit is 1
// (RESULT=FAIL_READ_CANCELLED_FROM_GENERATED) exactly when the
// accepted-submit / return-before-callback / uv_cancel-accepted-after-
// yield / UV_ECANCELED callback / single generated resume +
// validate.failure conditions held.

#include <uv.h>

#include <climits>
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <string>
#include <sys/syscall.h>
#include <unistd.h>
#include <fcntl.h>

namespace {

long os_tid() { return static_cast<long>(::syscall(SYS_gettid)); }

// Defined in the accepted Step 10 object (generated code).
extern "C" void *suspend_read(int32_t seed, void *op, void *buf);
extern "C" bool adapter_coro_done(void *handle);
extern "C" void adapter_resume_or_destroy(void *handle, bool destroy);

struct Op {
  uv_loop_t *loop = nullptr;
  long loop_owner_tid = 0;
  long seq = 0;
  int32_t seed = 0;

  uv_fs_t open_req{};
  uv_fs_t read_req{};
  uv_fs_t close_req{};
  uv_work_t blocker_req{};  // cancel mode only (Step 5 trigger)
  uv_timer_t hook_timer{};  // hook-after mode only (0ms one-shot)

  // Step 15 native-test-hook state. submit_source 3 == HOOK (no libuv
  // read was submitted in hook modes). The hook payload lives only in
  // this operation record (copied_bytes/outcome_*), never in buffer as
  // a purported file read; READ_HEX stays empty in hook modes.
  bool hook_before_yield = false;
  bool hook_after_yield = false;
  bool hook_outcome_published_flag = false;
  std::string hook_phase;
  std::string hook_payload_hex;
  int hook_publish_resume_count = -1;
  int hook_publish_yield_confirmed = -1;
  int hook_recheck_found = 0;
  int hook_timer_start_rc = INT_MAX;
  int hook_timer_callback_count = 0;
  int hook_timer_close_count = 0;
  bool hook_timer_close_requested = false;

  uv_file file = -1;
  bool file_open = false;

  static constexpr std::size_t kBufSize = 64;
  char buffer[kBufSize]{};
  uv_buf_t buf{};

  void *handle = nullptr;        // frame pointer while alive (host copy)
  void *handle_value = nullptr;  // same value kept only for the summary
  bool yield_confirmed = false;
  bool done_before_resume = false;
  bool done_after_resume = false;

  // Outcome slot published by the read callback after exactly-once cleanup.
  int32_t outcome_tag = 0;  // 0 empty, 1 success, 2 libuv callback error
  int32_t outcome_count = 0;
  int32_t outcome_error_rc = 0;  // actual req->result (<0) on async error/cancel; 0 otherwise
  bool async_error_detected = false;
  bool cancel_detected = false;  // terminal callback delivered UV_ECANCELED in cancel mode
  uint8_t copied_first_byte = 0;
  char copied_bytes[kBufSize]{};
  int32_t copied_count = 0;
  std::string read_hex;

  bool have_result_valid = false;
  bool result_valid = false;

  // Step 12 reject injection state. submit_source: 0 none, 1 LIBUV,
  // 2 INJECTED. injected_rc is meaningful only in reject mode; libuv_rc
  // stays INT_MAX (printed LIBUV_RC=NOT_CALLED) when libuv was not called.
  bool inject_submit_failure = false;
  bool async_read_error = false;
  bool cancel_accepted_read = false;
  int cancel_rc = INT_MAX;  // INT_MAX prints as NOT_ATTEMPTED when uv_cancel was never called
  int blocker_submit_rc = INT_MAX;
  int blocker_after_count = 0;
  int blocker_after_status = 0;
  std::mutex blocker_mutex;
  std::condition_variable blocker_cv;
  bool blocker_release = false;
  bool blocker_started = false;
  int submit_source = 0;
  int injected_rc = 0;
  bool terminal_reject_detected = false;

  int libuv_rc = INT_MAX;
  ssize_t read_n = -1;
  long long read_callback_result = 0;

  int open_cleanup_count = 0;
  bool open_req_cleaned = false;
  int read_cleanup_count = 0;
  bool read_req_cleaned = false;
  int close_cleanup_count = 0;
  bool close_req_cleaned = false;
  int read_callback_count = 0;
  int close_callback_count = 0;
  int resume_count = 0;
  bool resume_claimed = false;
  int destroy_count = 0;
  bool destroy_claimed = false;
  int generated_cleanup_calls = 0;
  int publish_rejected_calls = 0;
  int publish_rejected_rc = 0;
  int store_valid_count = 0;
  int tag_getter_calls = 0;
  int count_getter_calls = 0;
  int first_getter_calls = 0;

  long open_submit_seq = -1;
  long open_callback_seq = -1;
  long open_cleanup_seq = -1;
  long suspend_call_seq = -1;
  long submit_begin_seq = -1;
  long submit_returned_seq = -1;
  long suspend_returned_seq = -1;
  long yield_confirmed_seq = -1;
  long read_callback_seq = -1;
  long bytes_copied_seq = -1;
  long read_cleanup_seq = -1;
  long outcome_published_seq = -1;
  long resume_begin_seq = -1;
  long tag_call_seq = -1;
  long count_call_seq = -1;
  long first_call_seq = -1;
  long store_valid_seq = -1;
  long resume_end_seq = -1;
  long buffer_reusable_seq = -1;
  long destroy_begin_seq = -1;
  long destroy_end_seq = -1;
  long close_submit_seq = -1;
  long close_callback_seq = -1;
  long close_cleanup_seq = -1;
  long generated_cleanup_seq = -1;
  long publish_rejected_seq = -1;
  long terminal_reject_seq = -1;
  long blocker_submit_seq = -1;
  long blocker_started_seq = -1;
  long cancel_requested_seq = -1;
  long cancel_returned_seq = -1;
  long blocker_released_seq = -1;
  long blocker_after_seq = -1;
  long hook_outcome_published_seq = -1;
  long hook_recheck_seq = -1;
  long hook_timer_started_seq = -1;
  long hook_timer_callback_seq = -1;
  long hook_timer_close_requested_seq = -1;
  long hook_timer_closed_seq = -1;

  bool failed = false;
  std::string failure;
  bool done = false;
};

long ev(Op *op) { return ++op->seq; }

// Cancel mode only (accepted Step 5 trigger): occupies the sole
// threadpool thread (pool size forced to 1 in main before any
// submission) until the loop thread releases it after uv_cancel is
// accepted, so the subsequently submitted uv_fs_read is still queued
// (not started) at cancel time. Runs on a threadpool thread: touches
// only the mutex-guarded flags -- never op->seq, never printf (the loop
// thread owns sequencing).
void blocker_work(uv_work_t *req) {
  Op *op = static_cast<Op *>(req->data);
  std::unique_lock<std::mutex> lock(op->blocker_mutex);
  op->blocker_started = true;
  op->blocker_cv.notify_all();
  op->blocker_cv.wait(lock, [&op] { return op->blocker_release; });
}

// Runs on the loop thread after the blocker work finishes.
void blocker_after(uv_work_t *req, int status) {
  Op *op = static_cast<Op *>(req->data);
  const long s = ev(op);
  op->blocker_after_seq = s;
  ++op->blocker_after_count;
  op->blocker_after_status = status;
  std::printf("EVENT seq=%ld name=blocker_after tid=%ld status=%d req_ptr=%p op_ptr=%p\n",
              s, os_tid(), status, static_cast<void *>(req),
              static_cast<void *>(op));
}

// ---- Step 15 native test hook (publish_hook_outcome) ----
// Publishes ONE hook outcome into the operation record. This is test
// equipment, not a libuv completion: no uv_fs_read was submitted in
// hook modes, no read callback exists, and the payload is the literal
// hook string below (copied into the operation record), never bytes
// from op->buffer or from the file. Publication is exactly-once and is
// recorded with the resume_count / yield_confirmed snapshots taken at
// publication, so the two orderings are distinguishable in the trace:
// before-yield publication carries yield_confirmed=0/resume_count=0;
// after-yield carries yield_confirmed=1/resume_count=0.
void publish_hook_outcome(Op *op, const char *phase) {
  static constexpr char kHookPayload[] = "hook-step15-ok\n";
  static constexpr std::size_t kHookPayloadLen = sizeof(kHookPayload) - 1;
  if (op->hook_outcome_published_flag) {
    op->failed = true;
    op->failure = "hook outcome published twice";
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=hook_outcome_double_publish tid=%ld phase=%s op_ptr=%p\n",
                s, os_tid(), phase, static_cast<void *>(op));
    return;
  }
  op->hook_outcome_published_flag = true;
  op->hook_phase = phase;
  op->hook_publish_resume_count = op->resume_count;
  op->hook_publish_yield_confirmed = op->yield_confirmed ? 1 : 0;
  op->outcome_tag = 1;
  op->outcome_count = static_cast<int32_t>(kHookPayloadLen);
  op->copied_count = static_cast<int32_t>(kHookPayloadLen);
  std::memcpy(op->copied_bytes, kHookPayload, kHookPayloadLen);
  op->copied_first_byte = static_cast<uint8_t>(kHookPayload[0]);
  op->outcome_error_rc = 0;
  static const char *kHex = "0123456789abcdef";
  op->hook_payload_hex.clear();
  for (std::size_t i = 0; i < kHookPayloadLen; ++i) {
    const unsigned char c = static_cast<unsigned char>(kHookPayload[i]);
    op->hook_payload_hex += kHex[(c >> 4) & 0xF];
    op->hook_payload_hex += kHex[c & 0xF];
  }
  const long s = ev(op);
  op->hook_outcome_published_seq = s;
  op->outcome_published_seq = s;
  std::printf("EVENT seq=%ld name=hook_outcome_published tid=%ld phase=%s source=HOOK libuv_called=0 read_req_submitted=0 tag=%d count=%d first_byte=%d error_rc=0 resume_count_at_publish=%d yield_confirmed_at_publish=%d handle_ptr=%p op_ptr=%p hook_payload_hex=%s\n",
              s, os_tid(), phase, static_cast<int>(op->outcome_tag),
              static_cast<int>(op->outcome_count),
              static_cast<int>(op->copied_first_byte),
              op->hook_publish_resume_count,
              op->hook_publish_yield_confirmed, op->handle_value,
              static_cast<void *>(op), op->hook_payload_hex.c_str());
}

// Claims the single transition and resumes the SAME generated frame
// exactly once. Refused (recorded, never entered) unless the frame was
// actually yielded AND yield is confirmed AND the hook outcome is
// already published -- in particular a before-yield publication can
// never cause a resume into the still-unconfirmed frame here.
bool resume_hook_frame_once(Op *op) {
  if (op->handle == nullptr || op->resume_claimed || !op->yield_confirmed ||
      !op->hook_outcome_published_flag) {
    op->failed = true;
    op->failure = "hook resume claim refused (no confirmed yielded frame with published outcome)";
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=hook_resume_refused tid=%ld handle_ptr=%p yield_confirmed=%d hook_published=%d resume_claimed=%d op_ptr=%p\n",
                s, os_tid(), op->handle, op->yield_confirmed ? 1 : 0,
                op->hook_outcome_published_flag ? 1 : 0,
                op->resume_claimed ? 1 : 0, static_cast<void *>(op));
    return false;
  }
  op->resume_claimed = true;
  ++op->resume_count;
  const long rs = ev(op);
  op->resume_begin_seq = rs;
  std::printf("EVENT seq=%ld name=resume_begin tid=%ld handle_ptr=%p op_ptr=%p source=HOOK\n",
              rs, os_tid(), op->handle, static_cast<void *>(op));
  adapter_resume_or_destroy(op->handle, false);
  op->done_after_resume = adapter_coro_done(op->handle);
  const long re = ev(op);
  op->resume_end_seq = re;
  std::printf("EVENT seq=%ld name=resume_end tid=%ld handle_ptr=%p done=%d op_ptr=%p\n",
              re, os_tid(), op->handle, op->done_after_resume ? 1 : 0,
              static_cast<void *>(op));
  return true;
}

void submit_close(Op *op);
void on_hook_timer_close(uv_handle_t *handle);
void on_hook_timer(uv_timer_t *timer);

// After the single hook resume: buffer reuse point, exactly-once
// destroy, (after-mode) timer close request, then real uv_fs_close.
// In hook modes there is no submitted read request, so there is no
// read-request cleanup to perform (READ_CLEANUP_COUNT stays 0).
void finish_hook_frame_after_resume(Op *op) {
  std::memset(op->buffer, 0, sizeof(op->buffer));
  const long bs = ev(op);
  op->buffer_reusable_seq = bs;
  std::printf("EVENT seq=%ld name=buffer_reusable_after_completion tid=%ld buffer_ptr=%p source=HOOK\n",
              bs, os_tid(), static_cast<void *>(op->buffer));
  if (op->handle != nullptr && !op->destroy_claimed) {
    op->destroy_claimed = true;
    ++op->destroy_count;
    const long ds = ev(op);
    op->destroy_begin_seq = ds;
    std::printf("EVENT seq=%ld name=destroy_begin tid=%ld handle_ptr=%p done=%d\n",
                ds, os_tid(), op->handle, adapter_coro_done(op->handle) ? 1 : 0);
    adapter_resume_or_destroy(op->handle, true);
    const long de = ev(op);
    op->destroy_end_seq = de;
    std::printf("EVENT seq=%ld name=destroy_end tid=%ld handle_ptr=%p\n",
                de, os_tid(), op->handle);
    op->handle = nullptr;  // frame freed; handle_value kept for the summary
  }
  if (op->hook_after_yield && !op->hook_timer_close_requested) {
    op->hook_timer_close_requested = true;
    const long cs = ev(op);
    op->hook_timer_close_requested_seq = cs;
    std::printf("EVENT seq=%ld name=hook_timer_close_requested tid=%ld timer_ptr=%p op_ptr=%p\n",
                cs, os_tid(), static_cast<void *>(&op->hook_timer),
                static_cast<void *>(op));
    uv_close(reinterpret_cast<uv_handle_t *>(&op->hook_timer),
             on_hook_timer_close);
  }
  submit_close(op);
}

void on_hook_timer_close(uv_handle_t *handle) {
  Op *op = static_cast<Op *>(handle->data);
  const long s = ev(op);
  op->hook_timer_closed_seq = s;
  ++op->hook_timer_close_count;
  std::printf("EVENT seq=%ld name=hook_timer_closed tid=%ld count=%d timer_ptr=%p op_ptr=%p\n",
              s, os_tid(), op->hook_timer_close_count,
              static_cast<void *>(handle), static_cast<void *>(op));
}

// Runs on the loop-owner thread on the next loop iteration after the
// 0ms timer was started from the open callback: the frame has been
// held suspended (yield_confirmed=1, no resume yet) while uv_run
// iterated. Publish here, then claim the single resume.
void on_hook_timer(uv_timer_t *timer) {
  Op *op = static_cast<Op *>(timer->data);
  const long s = ev(op);
  op->hook_timer_callback_seq = s;
  ++op->hook_timer_callback_count;
  std::printf("EVENT seq=%ld name=hook_timer_callback tid=%ld count=%d timer_ptr=%p op_ptr=%p handle_ptr=%p yield_confirmed=%d resume_count=%d\n",
              s, os_tid(), op->hook_timer_callback_count,
              static_cast<void *>(timer), static_cast<void *>(op),
              op->handle, op->yield_confirmed ? 1 : 0, op->resume_count);
  publish_hook_outcome(op, "after_yield");
  if (resume_hook_frame_once(op)) {
    finish_hook_frame_after_resume(op);
  }
}

void cleanup_read_req_once(Op *op) {
  const long s = ev(op);
  op->read_cleanup_seq = s;
  if (op->read_req_cleaned) {
    op->failed = true;
    op->failure = "read request cleanup attempted twice";
    std::printf("EVENT seq=%ld name=read_cleanup_double tid=%ld count=%d req_ptr=%p\n",
                s, os_tid(), op->read_cleanup_count,
                static_cast<void *>(&op->read_req));
    return;
  }
  op->read_req_cleaned = true;
  ++op->read_cleanup_count;
  std::printf("EVENT seq=%ld name=read_cleanup tid=%ld count=%d req_ptr=%p\n",
              s, os_tid(), op->read_cleanup_count,
              static_cast<void *>(&op->read_req));
  uv_fs_req_cleanup(&op->read_req);
}

void cleanup_close_req_once(Op *op) {
  const long s = ev(op);
  op->close_cleanup_seq = s;
  if (op->close_req_cleaned) {
    op->failed = true;
    op->failure = "close request cleanup attempted twice";
    std::printf("EVENT seq=%ld name=close_cleanup_double tid=%ld count=%d req_ptr=%p\n",
                s, os_tid(), op->close_cleanup_count,
                static_cast<void *>(&op->close_req));
    return;
  }
  op->close_req_cleaned = true;
  ++op->close_cleanup_count;
  std::printf("EVENT seq=%ld name=close_cleanup tid=%ld count=%d req_ptr=%p\n",
              s, os_tid(), op->close_cleanup_count,
              static_cast<void *>(&op->close_req));
  uv_fs_req_cleanup(&op->close_req);
}

void on_close(uv_fs_t *req);
void on_read(uv_fs_t *req);

void submit_close(Op *op) {
  const int rc = uv_fs_close(op->loop, &op->close_req, op->file, on_close);
  const long s = ev(op);
  op->close_submit_seq = s;
  std::printf("EVENT seq=%ld name=close_submit_returned tid=%ld rc=%d file=%d req_ptr=%p\n",
              s, os_tid(), rc, op->file, static_cast<void *>(&op->close_req));
  if (rc < 0) {
    op->failed = true;
    op->failure = "uv_fs_close submit failed";
    cleanup_close_req_once(op);
    op->file_open = false;
    op->file = -1;
    op->done = true;
  }
}

void on_close(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  const long s = ev(op);
  op->close_callback_seq = s;
  ++op->close_callback_count;
  std::printf("EVENT seq=%ld name=close_callback tid=%ld result=%lld req_ptr=%p\n",
              s, os_tid(), static_cast<long long>(req->result),
              static_cast<void *>(req));
  cleanup_close_req_once(op);
  if (req->result < 0) {
    op->failed = true;
    op->failure = "uv_fs_close failed";
  }
  op->file_open = false;
  op->file = -1;
  op->done = true;
}

void on_read(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  const long s = ev(op);
  op->read_callback_seq = s;
  ++op->read_callback_count;
  op->read_callback_result = static_cast<long long>(req->result);
  std::printf("EVENT seq=%ld name=read_callback tid=%ld result=%lld req_ptr=%p op_ptr=%p\n",
              s, os_tid(), static_cast<long long>(req->result),
              static_cast<void *>(req), static_cast<void *>(op));

  if (req->result < 0) {
    // Genuine libuv-delivered asynchronous outcome:
    //  - async-error mode: req->result is the actual libuv error (e.g.
    //    UV_EISDIR for a directory descriptor);
    //  - cancel mode: req->result is UV_ECANCELED, delivered by libuv
    //    in this terminal callback after the accepted uv_cancel.
    // No bytes are copied or reported either way. The outcome is
    // published below (after exactly-once cleanup) as the non-success
    // outcome and the SAME frame is resumed exactly once, so the
    // GENERATED continuation handles it. This callback -- not the
    // earlier uv_cancel acceptance -- is the actual completion point:
    // only now may the request be cleaned up and (after publication and
    // the single resume) the buffer be reused.
    op->failed = true;
    op->read_n = -1;
    op->outcome_error_rc = static_cast<int32_t>(req->result);
    if (op->cancel_accepted_read && req->result == UV_ECANCELED) {
      op->cancel_detected = true;
      op->failure = "real libuv cancellation of accepted read; terminal UV_ECANCELED callback; generated continuation handles it after the single resume";
    } else {
      op->async_error_detected = true;
      op->failure = "real libuv async read error in callback; generated continuation handles it after the single resume";
    }
  } else {
    op->read_n = req->result;
    if (req->result > 0) {
      if (static_cast<std::size_t>(req->result) > Op::kBufSize) {
        op->failed = true;
        op->failure = "read result exceeds buffer";
      } else {
        // Copy successful bytes out of the buffer BEFORE cleanup; this is
        // the last buffer access on the success path.
        std::memcpy(op->copied_bytes, op->buffer,
                    static_cast<std::size_t>(req->result));
        op->copied_count = static_cast<int32_t>(req->result);
        static const char *kHex = "0123456789abcdef";
        op->read_hex.clear();
        for (ssize_t i = 0; i < req->result; ++i) {
          const unsigned char c = static_cast<unsigned char>(op->copied_bytes[i]);
          op->read_hex += kHex[(c >> 4) & 0xF];
          op->read_hex += kHex[c & 0xF];
        }
        const long cs = ev(op);
        op->bytes_copied_seq = cs;
        std::printf("EVENT seq=%ld name=read_bytes_copied tid=%ld count=%lld first_byte=%d buffer_ptr=%p req_ptr=%p\n",
                    cs, os_tid(), static_cast<long long>(req->result),
                    op->copied_count > 0
                        ? static_cast<int>(static_cast<unsigned char>(op->copied_bytes[0]))
                        : -1,
                    static_cast<void *>(op->buffer), static_cast<void *>(req));
      }
    }
  }

  // Request and buffer were valid up to the callback; cleanup exactly once.
  cleanup_read_req_once(op);

  if ((req->result >= 0 && op->copied_count > 0) || req->result < 0) {
    // Publish the terminal outcome into the op record AFTER cleanup, then
    // claim the single transition and resume the same frame exactly once.
    // Success: tag=1 with the copied bytes the generated continuation
    // validates. Async error / cancellation: tag=2 (non-success) with
    // outcome_error_rc carrying the actual libuv req->result (a real
    // error code, or UV_ECANCELED after an accepted uv_cancel); the
    // generated continuation reads tag!=1 inside its resume and takes
    // validate.failure. All outcomes go through the SAME single resume
    // transition below. No new ABI error format is introduced.
    if (req->result >= 0) {
      op->outcome_tag = 1;
      op->outcome_count = op->copied_count;
      op->copied_first_byte = static_cast<uint8_t>(op->copied_bytes[0]);
      op->outcome_error_rc = 0;
    } else {
      op->outcome_tag = 2;
      op->outcome_count = 0;
      op->copied_first_byte = 0;
      // outcome_error_rc already holds req->result (set above).
    }
    const long ps = ev(op);
    op->outcome_published_seq = ps;
    std::printf("EVENT seq=%ld name=outcome_published tid=%ld tag=%d count=%d first_byte=%d error_rc=%d op_ptr=%p\n",
                ps, os_tid(), op->outcome_tag, op->outcome_count,
                static_cast<int>(op->copied_first_byte),
                static_cast<int>(op->outcome_error_rc),
                static_cast<void *>(op));

    if (op->handle == nullptr || op->resume_claimed || !op->yield_confirmed) {
      op->failed = true;
      op->failure = "resume claim refused (no yielded frame)";
    } else {
      op->resume_claimed = true;
      ++op->resume_count;
      const long rs = ev(op);
      op->resume_begin_seq = rs;
      std::printf("EVENT seq=%ld name=resume_begin tid=%ld handle_ptr=%p op_ptr=%p\n",
                  rs, os_tid(), op->handle, static_cast<void *>(op));
      adapter_resume_or_destroy(op->handle, false);
      op->done_after_resume = adapter_coro_done(op->handle);
      const long re = ev(op);
      op->resume_end_seq = re;
      std::printf("EVENT seq=%ld name=resume_end tid=%ld handle_ptr=%p done=%d op_ptr=%p\n",
                  re, os_tid(), op->handle, op->done_after_resume ? 1 : 0,
                  static_cast<void *>(op));
    }
  }

  // Safe buffer reuse point: after the terminal callback, the exactly-once
  // cleanup, outcome publication, and the single generated resume (which
  // consumed only the copied bytes on success, or only the published
  // non-success tag on async error). libuv no longer references the buffer.
  std::memset(op->buffer, 0, sizeof(op->buffer));
  const long bs = ev(op);
  op->buffer_reusable_seq = bs;
  std::printf("EVENT seq=%ld name=buffer_reusable_after_completion tid=%ld buffer_ptr=%p req_ptr=%p\n",
              bs, os_tid(), static_cast<void *>(op->buffer),
              static_cast<void *>(req));

  // Destroy the completed frame exactly once through the generated helper;
  // its destroy slot frees the frame malloc'd by the generated ramp.
  if (op->handle != nullptr && !op->destroy_claimed) {
    op->destroy_claimed = true;
    ++op->destroy_count;
    const long ds = ev(op);
    op->destroy_begin_seq = ds;
    std::printf("EVENT seq=%ld name=destroy_begin tid=%ld handle_ptr=%p done=%d\n",
                ds, os_tid(), op->handle, adapter_coro_done(op->handle) ? 1 : 0);
    adapter_resume_or_destroy(op->handle, true);
    const long de = ev(op);
    op->destroy_end_seq = de;
    std::printf("EVENT seq=%ld name=destroy_end tid=%ld handle_ptr=%p\n",
                de, os_tid(), op->handle);
    op->handle = nullptr;  // frame freed; handle_value kept for the summary
  }

  submit_close(op);
}

void on_open(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  const long s = ev(op);
  op->open_callback_seq = s;
  std::printf("EVENT seq=%ld name=open_callback tid=%ld result=%lld req_ptr=%p\n",
              s, os_tid(), static_cast<long long>(req->result),
              static_cast<void *>(req));
  ++op->open_cleanup_count;
  op->open_req_cleaned = true;
  {
    const long cs = ev(op);
    op->open_cleanup_seq = cs;
    std::printf("EVENT seq=%ld name=open_cleanup tid=%ld count=%d req_ptr=%p\n",
                cs, os_tid(), op->open_cleanup_count,
                static_cast<void *>(&op->open_req));
  }
  uv_fs_req_cleanup(&op->open_req);

  if (req->result < 0) {
    op->failed = true;
    op->failure = "uv_fs_open failed";
    op->done = true;
    return;
  }
  op->file = static_cast<uv_file>(req->result);
  op->file_open = true;

  {
    const long cs = ev(op);
    op->suspend_call_seq = cs;
    std::printf("EVENT seq=%ld name=suspend_read_call_begin tid=%ld seed=%d op_ptr=%p buf_ptr=%p file=%d\n",
                cs, os_tid(), static_cast<int>(op->seed),
                static_cast<void *>(op), static_cast<void *>(op->buffer),
                op->file);
  }
  // First (and only) entry into the generated coroutine. Its ramp calls
  // adapter_submit_read below; on the success path it then suspends
  // (pending yield, done=false) and returns the frame handle here --
  // before any callback can be delivered (this callback is still
  // executing on the loop thread inside uv_run). On the reject path the
  // ramp instead takes its submit.rejected branch and its final suspend
  // INSIDE this same call, returning with done=true.
  void *h = suspend_read(op->seed, static_cast<void *>(op),
                         static_cast<void *>(op->buffer));
  op->handle = h;
  op->handle_value = h;
  const long rs = ev(op);
  op->suspend_returned_seq = rs;
  op->done_before_resume = (h != nullptr) && adapter_coro_done(h);
  std::printf("EVENT seq=%ld name=suspend_read_returned tid=%ld handle_ptr=%p done=%d op_ptr=%p\n",
              rs, os_tid(), h, op->done_before_resume ? 1 : 0,
              static_cast<void *>(op));
  if (h != nullptr && !op->done_before_resume) {
    // Pending yield: the generated ramp suspended awaiting the accepted
    // read (success-mode shape) or the hook acceptance (hook modes).
    // NOTE the two distinct points: the ramp has ACTUALLY returned
    // above (suspend_read_returned, done=false via the generated
    // adapter_coro_done -- this is where the caller first knows the
    // coroutine yielded), while yield_confirmed below is the host's
    // recorded acknowledgement of that return. The before-yield hook
    // publishes in exactly this gap.
    if (op->hook_before_yield) {
      publish_hook_outcome(op, "before_yield");
    }
    op->yield_confirmed = true;
    const long ys = ev(op);
    op->yield_confirmed_seq = ys;
    std::printf("EVENT seq=%ld name=yield_confirmed tid=%ld handle_ptr=%p op_ptr=%p read_req_ptr=%p\n",
                ys, os_tid(), h, static_cast<void *>(op),
                static_cast<void *>(&op->read_req));
    if (op->hook_before_yield) {
      // Same serialization point as the yield acknowledgement: recheck
      // the outcome slot BEFORE claiming any transition. The outcome
      // was published above (after the actual ramp return, before this
      // acknowledgement) and no resume was attempted in between, so
      // finding it here is what prevents a lost wakeup; finding nothing
      // would mean waiting for a callback that hook mode never sends.
      op->hook_recheck_found =
          (op->hook_outcome_published_flag && op->outcome_tag == 1) ? 1 : 0;
      const long rcs = ev(op);
      op->hook_recheck_seq = rcs;
      std::printf("EVENT seq=%ld name=hook_yield_recheck tid=%ld found=%d tag=%d hook_published=%d yield_confirmed=1 resume_count=%d handle_ptr=%p op_ptr=%p\n",
                  rcs, os_tid(), op->hook_recheck_found,
                  static_cast<int>(op->outcome_tag),
                  op->hook_outcome_published_flag ? 1 : 0, op->resume_count,
                  h, static_cast<void *>(op));
      if (op->hook_recheck_found == 1) {
        if (resume_hook_frame_once(op)) {
          finish_hook_frame_after_resume(op);
        }
      } else {
        op->failed = true;
        op->failure = "hook outcome published before yield was lost at yield recheck";
      }
    } else if (op->hook_after_yield) {
      // Frame is now confirmed suspended. Arm the 0ms one-shot hook
      // timer and return into uv_run; its callback on the next loop
      // iteration publishes the outcome and resumes the same frame.
      op->hook_timer.data = op;
      int trc = uv_timer_init(op->loop, &op->hook_timer);
      if (trc == 0) {
        trc = uv_timer_start(&op->hook_timer, on_hook_timer, 0, 0);
      }
      op->hook_timer_start_rc = trc;
      const long ts = ev(op);
      op->hook_timer_started_seq = ts;
      std::printf("EVENT seq=%ld name=hook_timer_started tid=%ld rc=%d timeout_ms=0 repeat_ms=0 timer_ptr=%p op_ptr=%p handle_ptr=%p yield_confirmed=1 resume_count=%d\n",
                  ts, os_tid(), trc, static_cast<void *>(&op->hook_timer),
                  static_cast<void *>(op), h, op->resume_count);
      if (trc < 0) {
        op->failed = true;
        op->failure = "hook timer could not be started";
      }
    } else if (op->cancel_accepted_read) {
      // The generated coroutine has RETURNED control to the host with
      // the read ACCEPTED by libuv and queued-not-started behind the
      // running blocker. Cancel that SAME request now, still on the
      // loop-owner thread inside this open callback. uv_cancel rc=0
      // means the cancellation was ACCEPTED by libuv, NOT that the read
      // completed: per the libuv contract the callback arrives in the
      // future with req->result=UV_ECANCELED, and until then the
      // request and the buffer must stay valid and untouched. So here
      // we neither clean up the read request, nor reuse the buffer,
      // nor submit close, nor resume the frame: we only record the
      // acceptance and release the blocker so uv_run can drain the
      // terminal ECANCELED callback (and the blocker after-callback).
      {
        const long cs = ev(op);
        op->cancel_requested_seq = cs;
        std::printf("EVENT seq=%ld name=cancel_requested tid=%ld op_ptr=%p req_ptr=%p handle_ptr=%p\n",
                    cs, os_tid(), static_cast<void *>(op),
                    static_cast<void *>(&op->read_req), h);
      }
      const int crc = uv_cancel(reinterpret_cast<uv_req_t *>(&op->read_req));
      op->cancel_rc = crc;
      {
        const long cs = ev(op);
        op->cancel_returned_seq = cs;
        std::printf("EVENT seq=%ld name=cancel_returned tid=%ld rc=%d op_ptr=%p req_ptr=%p\n",
                    cs, os_tid(), crc, static_cast<void *>(op),
                    static_cast<void *>(&op->read_req));
      }
      {
        std::lock_guard<std::mutex> lock(op->blocker_mutex);
        op->blocker_release = true;
      }
      op->blocker_cv.notify_all();
      {
        const long cs = ev(op);
        op->blocker_released_seq = cs;
        std::printf("EVENT seq=%ld name=blocker_released tid=%ld req_ptr=%p op_ptr=%p\n",
                    cs, os_tid(), static_cast<void *>(&op->blocker_req),
                    static_cast<void *>(op));
      }
      if (crc < 0) {
        // Cancellation was NOT accepted (e.g. already executing): this
        // is not the controlled queued-not-started scenario. The
        // blocker is released above so the loop can still drain, and
        // the runner distinguishes this by CANCEL_RC!=0 / no ECANCELED.
        op->failed = true;
        op->failure = "uv_cancel was not accepted for the queued read request";
      }
    }
  } else if (h != nullptr && op->done_before_resume && op->inject_submit_failure &&
             op->publish_rejected_calls == 1 &&
             op->publish_rejected_rc == UV_EINVAL &&
             op->generated_cleanup_calls == 1 && op->read_cleanup_count == 1 &&
             op->store_valid_count == 1 && op->have_result_valid &&
             !op->result_valid && op->tag_getter_calls == 0 &&
             op->count_getter_calls == 0 && op->first_getter_calls == 0 &&
             op->resume_count == 0 && op->read_callback_count == 0) {
    // Terminal final_suspend, distinguished from pending: the generated
    // submit.rejected branch already ran INSIDE the ramp call above
    // (cleanup/publish/store events sit between submit_returned and
    // suspend_returned), stored result_valid=false, and reached its
    // final suspend (ResumeFn=null -> done=true). The host records
    // exactly one terminal failure outcome here: no resume is claimed,
    // no read callback exists to await (libuv was never called), and the
    // coroutine is not left waiting for a read.
    op->terminal_reject_detected = true;
    op->failed = true;
    op->failure = "generated coroutine handled injected submit rejection; no read callback/resume expected";
    {
      const long ts = ev(op);
      op->terminal_reject_seq = ts;
      std::printf("EVENT seq=%ld name=terminal_submit_rejected_detected tid=%ld handle_ptr=%p done=1 yield_confirmed=0 resume_count=0 read_callback_count=0 submit_source=INJECTED injected_rc=%d op_ptr=%p\n",
                  ts, os_tid(), h, static_cast<int>(op->injected_rc),
                  static_cast<void *>(op));
    }
    // Destroy the completed (final-suspended) frame exactly once through
    // the generated helper; its destroy slot frees the frame malloc'd by
    // the generated ramp. No late frame access follows.
    if (!op->destroy_claimed) {
      op->destroy_claimed = true;
      ++op->destroy_count;
      const long ds = ev(op);
      op->destroy_begin_seq = ds;
      std::printf("EVENT seq=%ld name=destroy_begin tid=%ld handle_ptr=%p done=%d\n",
                  ds, os_tid(), op->handle, adapter_coro_done(op->handle) ? 1 : 0);
      adapter_resume_or_destroy(op->handle, true);
      const long de = ev(op);
      op->destroy_end_seq = de;
      std::printf("EVENT seq=%ld name=destroy_end tid=%ld handle_ptr=%p\n",
                  de, os_tid(), op->handle);
      op->handle = nullptr;  // frame freed; handle_value kept for the summary
    }
    // Buffer reuse point on this path: after the generated exactly-once
    // cleanup, rejection publication, terminal detection and destroy.
    // The buffer bytes were never handed to libuv and never read here.
    std::memset(op->buffer, 0, sizeof(op->buffer));
    {
      const long bs = ev(op);
      op->buffer_reusable_seq = bs;
      std::printf("EVENT seq=%ld name=buffer_reusable_after_completion tid=%ld buffer_ptr=%p req_ptr=%p\n",
                  bs, os_tid(), static_cast<void *>(op->buffer),
                  static_cast<void *>(&op->read_req));
    }
    submit_close(op);
  } else {
    op->failed = true;
    op->failure = "generated coroutine did not yield a suspended frame (or terminal-done without the expected generated reject branch)";
    if (h != nullptr && !op->destroy_claimed) {
      op->destroy_claimed = true;
      ++op->destroy_count;
      adapter_resume_or_destroy(op->handle, true);
      op->handle = nullptr;
    }
    if (op->file_open) submit_close(op);
  }
}

}  // namespace

// ---- adapter_* operations referenced by the accepted Step 10 object ----

extern "C" int32_t adapter_submit_read(void *opv, void *bufv) {
  Op *op = static_cast<Op *>(opv);
  {
    const long s = ev(op);
    op->submit_begin_seq = s;
    std::printf("EVENT seq=%ld name=adapter_submit_read_begin tid=%ld buf_ptr=%p buffer_ptr=%p buf_is_buffer=%d op_ptr=%p file=%d\n",
                s, os_tid(), bufv, static_cast<void *>(op->buffer),
                bufv == static_cast<void *>(op->buffer) ? 1 : 0,
                static_cast<void *>(op), op->file);
  }
  op->buf = uv_buf_init(op->buffer, static_cast<unsigned int>(sizeof(op->buffer)));
  op->read_req.data = op;
  if (op->inject_submit_failure) {
    // Deterministic fault injection at this single submit boundary: no
    // uv_fs_read call is made, so no callback can ever be queued for
    // read_req and libuv returns nothing here. The negative status is
    // returned to the GENERATED ramp exactly as a libuv submission
    // rejection would be (rc<0 branch), but its source is recorded as
    // INJECTED, never LIBUV. The generated branch's
    // adapter_cleanup_request_once then releases read_req exactly once
    // (same finished-request shape as the accepted Step 3 injection).
    const int rc = UV_EINVAL;
    op->submit_source = 2;  // INJECTED
    op->injected_rc = rc;
    op->libuv_rc = INT_MAX;  // sentinel: LIBUV_RC=NOT_CALLED
    {
      const long s = ev(op);
      op->submit_returned_seq = s;
      std::printf("EVENT seq=%ld name=adapter_submit_read_returned tid=%ld rc=%d source=INJECTED libuv_called=0 req_ptr=%p op_ptr=%p file=%d\n",
                  s, os_tid(), rc, static_cast<void *>(&op->read_req),
                  static_cast<void *>(op), op->file);
    }
    return rc;
  }
  if (op->hook_before_yield || op->hook_after_yield) {
    // Hook modes: NO uv_fs_read call and NO outcome publication here.
    // Return the hook acceptance value 0 to the GENERATED ramp (source
    // HOOK, libuv never invoked for a read), so the ramp suspends
    // pending exactly as after a real accepted submit. The controlled
    // publication happens later at the hook points in on_open / the
    // hook timer -- that separation is the experiment.
    op->submit_source = 3;  // HOOK
    op->libuv_rc = INT_MAX;  // sentinel: LIBUV_RC=NOT_CALLED
    {
      const long s = ev(op);
      op->submit_returned_seq = s;
      std::printf("EVENT seq=%ld name=adapter_submit_read_returned tid=%ld rc=0 source=HOOK libuv_called=0 req_ptr=%p op_ptr=%p file=%d\n",
                  s, os_tid(), static_cast<void *>(&op->read_req),
                  static_cast<void *>(op), op->file);
    }
    return 0;
  }
  if (op->cancel_accepted_read) {
    // Cancel mode (accepted Step 5 trigger, at this submit boundary):
    // occupy the sole threadpool thread BEFORE submitting the read, and
    // observe (on this loop thread) that the blocker actually started.
    // With UV_THREADPOOL_SIZE=1 the uv_fs_read below is then queued
    // behind the running blocker: accepted (rc=0) but not started, so
    // the uv_cancel the host issues after the generated coroutine
    // yields back to it can be accepted by libuv. The wait here is on
    // the loop thread inside the open callback (via mutex/cv); the
    // blocker work runs independently on the pool thread.
    op->blocker_req.data = op;
    const int brc = uv_queue_work(op->loop, &op->blocker_req, blocker_work,
                                  blocker_after);
    op->blocker_submit_rc = brc;
    {
      const long s = ev(op);
      op->blocker_submit_seq = s;
      std::printf("EVENT seq=%ld name=blocker_submit_returned tid=%ld rc=%d req_ptr=%p read_req_ptr=%p op_ptr=%p\n",
                  s, os_tid(), brc, static_cast<void *>(&op->blocker_req),
                  static_cast<void *>(&op->read_req),
                  static_cast<void *>(op));
    }
    if (brc < 0) {
      // No controlled queued-not-started cancellation is possible.
      // Return the failure to the GENERATED ramp exactly like a libuv
      // submission rejection (its rc<0 branch then runs); recorded as
      // a LIBUV-source submit return so the runner can distinguish it
      // from the controlled cancel path. (Not the expected path.)
      op->submit_source = 1;  // LIBUV
      op->libuv_rc = brc;
      const long s = ev(op);
      op->submit_returned_seq = s;
      std::printf("EVENT seq=%ld name=adapter_submit_read_returned tid=%ld rc=%d source=LIBUV libuv_called=1 req_ptr=%p op_ptr=%p file=%d\n",
                  s, os_tid(), brc, static_cast<void *>(&op->read_req),
                  static_cast<void *>(op), op->file);
      return brc;
    }
    {
      std::unique_lock<std::mutex> lock(op->blocker_mutex);
      op->blocker_cv.wait(lock, [&op] { return op->blocker_started; });
    }
    {
      const long s = ev(op);
      op->blocker_started_seq = s;
      std::printf("EVENT seq=%ld name=blocker_started_observed tid=%ld req_ptr=%p read_req_ptr=%p op_ptr=%p\n",
                  s, os_tid(), static_cast<void *>(&op->blocker_req),
                  static_cast<void *>(&op->read_req),
                  static_cast<void *>(op));
    }
  }
  const int rc = uv_fs_read(op->loop, &op->read_req, op->file, &op->buf, 1, 0,
                            on_read);
  op->submit_source = 1;  // LIBUV
  op->libuv_rc = rc;
  {
    const long s = ev(op);
    op->submit_returned_seq = s;
    std::printf("EVENT seq=%ld name=adapter_submit_read_returned tid=%ld rc=%d source=LIBUV libuv_called=1 req_ptr=%p op_ptr=%p file=%d\n",
                s, os_tid(), rc, static_cast<void *>(&op->read_req),
                static_cast<void *>(op), op->file);
  }
  return rc;
}

extern "C" void adapter_cleanup_request_once(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->generated_cleanup_calls;
  const long s = ev(op);
  op->generated_cleanup_seq = s;
  std::printf("EVENT seq=%ld name=adapter_cleanup_request_once_from_generated tid=%ld call_count=%d op_ptr=%p\n",
              s, os_tid(), op->generated_cleanup_calls, static_cast<void *>(op));
  cleanup_read_req_once(op);
}

extern "C" void adapter_publish_submit_rejected(void *opv, int32_t rc) {
  Op *op = static_cast<Op *>(opv);
  ++op->publish_rejected_calls;
  op->publish_rejected_rc = rc;
  const long s = ev(op);
  op->publish_rejected_seq = s;
  std::printf("EVENT seq=%ld name=adapter_publish_submit_rejected_from_generated tid=%ld rc=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), static_cast<int>(rc), op->publish_rejected_calls,
              static_cast<void *>(op));
}

extern "C" int32_t adapter_outcome_tag(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->tag_getter_calls;
  const long s = ev(op);
  op->tag_call_seq = s;
  std::printf("EVENT seq=%ld name=adapter_outcome_tag_call tid=%ld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), static_cast<int>(op->outcome_tag),
              op->tag_getter_calls, static_cast<void *>(op));
  return op->outcome_tag;
}

extern "C" int32_t adapter_outcome_count(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->count_getter_calls;
  const long s = ev(op);
  op->count_call_seq = s;
  std::printf("EVENT seq=%ld name=adapter_outcome_count_call tid=%ld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), static_cast<int>(op->outcome_count),
              op->count_getter_calls, static_cast<void *>(op));
  return op->outcome_count;
}

extern "C" uint8_t adapter_copied_first_byte(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->first_getter_calls;
  const long s = ev(op);
  op->first_call_seq = s;
  std::printf("EVENT seq=%ld name=adapter_copied_first_byte_call tid=%ld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), static_cast<int>(op->copied_first_byte),
              op->first_getter_calls, static_cast<void *>(op));
  return op->copied_first_byte;
}

extern "C" void adapter_store_result_valid(void *opv, bool valid) {
  Op *op = static_cast<Op *>(opv);
  ++op->store_valid_count;
  op->have_result_valid = true;
  op->result_valid = valid;
  const long s = ev(op);
  op->store_valid_seq = s;
  std::printf("EVENT seq=%ld name=adapter_store_result_valid tid=%ld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), valid ? 1 : 0, op->store_valid_count,
              static_cast<void *>(op));
}

int main(int argc, char **argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);
  const bool inject =
      argc == 4 && std::strcmp(argv[3], "--inject-read-submit-failure") == 0;
  const bool async_err =
      argc == 4 && std::strcmp(argv[3], "--async-read-error") == 0;
  const bool cancel =
      argc == 4 && std::strcmp(argv[3], "--cancel-accepted-read") == 0;
  const bool hook_before =
      argc == 4 && std::strcmp(argv[3], "--hook-outcome-before-yield") == 0;
  const bool hook_after =
      argc == 4 && std::strcmp(argv[3], "--hook-outcome-after-yield") == 0;
  if (!((argc == 3) || inject || async_err || cancel || hook_before ||
        hook_after) ||
      argv[1][0] == '\0' ||
      std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr,
                 "usage: host <known-input-path> <seed-decimal> "
                 "[--inject-read-submit-failure | --async-read-error | "
                 "--cancel-accepted-read | --hook-outcome-before-yield | "
                 "--hook-outcome-after-yield]\n");
    return 2;
  }
  char *end = nullptr;
  const long seed_long = std::strtol(argv[2], &end, 10);
  if (end == argv[2] || *end != '\0' || seed_long < INT32_MIN ||
      seed_long > INT32_MAX) {
    std::fprintf(stderr,
                 "usage: host <known-input-path> <seed-decimal> "
                 "[--inject-read-submit-failure | --async-read-error | "
                 "--cancel-accepted-read | --hook-outcome-before-yield | "
                 "--hook-outcome-after-yield]\n");
    return 2;
  }
  const char *path = argv[1];

  if (cancel) {
    // Force a one-thread pool BEFORE any threadpool submission in this
    // process (libuv reads UV_THREADPOOL_SIZE lazily at first use): the
    // blocker submitted inside adapter_submit_read then deterministically
    // occupies the only worker, leaving the accepted read
    // queued-not-started at uv_cancel time. The runner passes the same
    // env value; setting it here keeps the mode self-contained and
    // reproducible. Recorded in HOST_START below.
    ::setenv("UV_THREADPOOL_SIZE", "1", 1);
  }

  uv_loop_t loop{};
  if (uv_loop_init(&loop) < 0) {
    std::fprintf(stderr, "uv_loop_init failed\n");
    return 1;
  }

  Op *op = new Op();
  op->loop = &loop;
  op->loop_owner_tid = os_tid();
  op->seed = static_cast<int32_t>(seed_long);
  op->inject_submit_failure = inject;
  op->async_read_error = async_err;
  op->cancel_accepted_read = cancel;
  op->hook_before_yield = hook_before;
  op->hook_after_yield = hook_after;
  op->open_req.data = op;
  op->read_req.data = op;
  op->close_req.data = op;
  op->blocker_req.data = op;
  op->hook_timer.data = op;

  std::printf("HOST_START loop_owner_tid=%ld libuv_version=%d.%d.%d seed=%d op_ptr=%p buffer_ptr=%p read_req_ptr=%p inject_submit_failure=%d async_read_error=%d cancel_accepted_read=%d hook_before_yield=%d hook_after_yield=%d threadpool_env=%s\n",
              op->loop_owner_tid, UV_VERSION_MAJOR, UV_VERSION_MINOR,
              UV_VERSION_PATCH, static_cast<int>(op->seed),
              static_cast<void *>(op), static_cast<void *>(op->buffer),
              static_cast<void *>(&op->read_req),
              op->inject_submit_failure ? 1 : 0,
              op->async_read_error ? 1 : 0,
              op->cancel_accepted_read ? 1 : 0,
              op->hook_before_yield ? 1 : 0, op->hook_after_yield ? 1 : 0,
              std::getenv("UV_THREADPOOL_SIZE") != nullptr
                  ? std::getenv("UV_THREADPOOL_SIZE")
                  : "unset");

  const int rc = uv_fs_open(&loop, &op->open_req, path, O_RDONLY, 0, on_open);
  {
    const long s = ev(op);
    op->open_submit_seq = s;
    std::printf("EVENT seq=%ld name=open_submit_returned tid=%ld rc=%d req_ptr=%p\n",
                s, os_tid(), rc, static_cast<void *>(&op->open_req));
  }
  if (rc < 0) {
    std::printf("RESULT=FAIL failure=uv_fs_open_submit_rejected\n");
    uv_fs_req_cleanup(&op->open_req);
    const int crc = uv_loop_close(&loop);
    std::printf("LOOP_CLOSE_RC=%d\n", crc);
    delete op;
    return 1;
  }

  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=before_uv_run tid=%ld\n", s, os_tid());
  }
  const int run_rc = uv_run(&loop, UV_RUN_DEFAULT);
  std::printf("UV_RUN_RC=%d\n", run_rc);
  const int alive = uv_loop_alive(&loop);

  const bool success_order_ok =
      op->open_submit_seq >= 0 &&
      op->open_callback_seq > op->open_submit_seq &&
      op->open_cleanup_seq > op->open_callback_seq &&
      op->suspend_call_seq > op->open_cleanup_seq &&
      op->submit_begin_seq > op->suspend_call_seq &&
      op->submit_returned_seq > op->submit_begin_seq &&
      op->suspend_returned_seq > op->submit_returned_seq &&
      op->yield_confirmed_seq > op->suspend_returned_seq &&
      op->read_callback_seq > op->yield_confirmed_seq &&
      op->bytes_copied_seq > op->read_callback_seq &&
      op->read_cleanup_seq > op->bytes_copied_seq &&
      op->outcome_published_seq > op->read_cleanup_seq &&
      op->resume_begin_seq > op->outcome_published_seq &&
      op->tag_call_seq > op->resume_begin_seq &&
      op->count_call_seq > op->tag_call_seq &&
      op->first_call_seq > op->count_call_seq &&
      op->store_valid_seq > op->first_call_seq &&
      op->resume_end_seq > op->store_valid_seq &&
      op->buffer_reusable_seq > op->resume_end_seq &&
      op->destroy_begin_seq > op->buffer_reusable_seq &&
      op->destroy_end_seq > op->destroy_begin_seq &&
      op->close_submit_seq > op->destroy_end_seq &&
      op->close_callback_seq > op->close_submit_seq &&
      op->close_cleanup_seq > op->close_callback_seq;

  // Reject order: the generated cleanup/publish/store events must sit
  // strictly between the injected submit return and the ramp return --
  // i.e. they were executed by generated code inside suspend_read,
  // before the host regained control -- and the host's terminal
  // detection, destroy and buffer-reuse point follow the ramp return.
  const bool reject_order_ok =
      op->inject_submit_failure && op->open_submit_seq >= 0 &&
      op->open_callback_seq > op->open_submit_seq &&
      op->open_cleanup_seq > op->open_callback_seq &&
      op->suspend_call_seq > op->open_cleanup_seq &&
      op->submit_begin_seq > op->suspend_call_seq &&
      op->submit_returned_seq > op->submit_begin_seq &&
      op->generated_cleanup_seq > op->submit_returned_seq &&
      op->read_cleanup_seq > op->generated_cleanup_seq &&
      op->publish_rejected_seq > op->read_cleanup_seq &&
      op->store_valid_seq > op->publish_rejected_seq &&
      op->suspend_returned_seq > op->store_valid_seq &&
      op->terminal_reject_seq > op->suspend_returned_seq &&
      op->destroy_begin_seq > op->terminal_reject_seq &&
      op->destroy_end_seq > op->destroy_begin_seq &&
      op->buffer_reusable_seq > op->destroy_end_seq &&
      op->close_submit_seq > op->buffer_reusable_seq &&
      op->close_callback_seq > op->close_submit_seq &&
      op->close_cleanup_seq > op->close_callback_seq &&
      op->read_callback_seq == -1 && op->yield_confirmed_seq == -1 &&
      op->resume_begin_seq == -1 && op->resume_end_seq == -1 &&
      op->bytes_copied_seq == -1 && op->outcome_published_seq == -1 &&
      op->tag_call_seq == -1 && op->count_call_seq == -1 &&
      op->first_call_seq == -1;

  // Async-error order: real accepted submit inside the ramp, return to
  // host BEFORE the callback (suspend_returned/yield before
  // read_callback), then callback(req->result<0) -> exactly-once cleanup
  // -> publish non-success tag=2 carrying error_rc -> single resume ->
  // generated tag read (value=2) -> generated store false -> resume end
  // -> buffer reuse -> destroy -> close. No bytes-copied event and no
  // success getters (count/first) on this path.
  const bool async_order_ok =
      op->async_read_error && op->open_submit_seq >= 0 &&
      op->open_callback_seq > op->open_submit_seq &&
      op->open_cleanup_seq > op->open_callback_seq &&
      op->suspend_call_seq > op->open_cleanup_seq &&
      op->submit_begin_seq > op->suspend_call_seq &&
      op->submit_returned_seq > op->submit_begin_seq &&
      op->suspend_returned_seq > op->submit_returned_seq &&
      op->yield_confirmed_seq > op->suspend_returned_seq &&
      op->read_callback_seq > op->yield_confirmed_seq &&
      op->read_cleanup_seq > op->read_callback_seq &&
      op->outcome_published_seq > op->read_cleanup_seq &&
      op->resume_begin_seq > op->outcome_published_seq &&
      op->tag_call_seq > op->resume_begin_seq &&
      op->store_valid_seq > op->tag_call_seq &&
      op->resume_end_seq > op->store_valid_seq &&
      op->buffer_reusable_seq > op->resume_end_seq &&
      op->destroy_begin_seq > op->buffer_reusable_seq &&
      op->destroy_end_seq > op->destroy_begin_seq &&
      op->close_submit_seq > op->destroy_end_seq &&
      op->close_callback_seq > op->close_submit_seq &&
      op->close_cleanup_seq > op->close_callback_seq &&
      op->bytes_copied_seq == -1 && op->count_call_seq == -1 &&
      op->first_call_seq == -1 && op->generated_cleanup_seq == -1 &&
      op->publish_rejected_seq == -1 && op->terminal_reject_seq == -1;

  // Cancel order: blocker occupies the sole pool thread BEFORE the
  // accepted submit (blocker events between submit_begin and
  // submit_returned), ramp returns/yields BEFORE the callback, and
  // uv_cancel is requested and ACCEPTED only AFTER that return/yield
  // (cancel events after yield_confirmed). Acceptance is not
  // completion: the terminal callback, the exactly-once cleanup, the
  // publication, the single resume and only then the buffer-reuse
  // point all follow the cancel acceptance -- cleanup/reuse strictly
  // after the callback prove frame/request/buffer were retained until
  // the actual completion. The blocker after-callback is required only
  // to follow the cancel acceptance (its order vs the read callback is
  // a libuv scheduling detail and is not asserted). No bytes-copied
  // event and no success getters (count/first) on this path.
  const bool cancel_order_ok =
      op->cancel_accepted_read && op->open_submit_seq >= 0 &&
      op->open_callback_seq > op->open_submit_seq &&
      op->open_cleanup_seq > op->open_callback_seq &&
      op->suspend_call_seq > op->open_cleanup_seq &&
      op->submit_begin_seq > op->suspend_call_seq &&
      op->blocker_submit_seq > op->submit_begin_seq &&
      op->blocker_started_seq > op->blocker_submit_seq &&
      op->submit_returned_seq > op->blocker_started_seq &&
      op->suspend_returned_seq > op->submit_returned_seq &&
      op->yield_confirmed_seq > op->suspend_returned_seq &&
      op->cancel_requested_seq > op->yield_confirmed_seq &&
      op->cancel_returned_seq > op->cancel_requested_seq &&
      op->blocker_released_seq > op->cancel_returned_seq &&
      op->read_callback_seq > op->cancel_returned_seq &&
      op->blocker_after_seq > op->cancel_returned_seq &&
      op->read_cleanup_seq > op->read_callback_seq &&
      op->outcome_published_seq > op->read_cleanup_seq &&
      op->resume_begin_seq > op->outcome_published_seq &&
      op->tag_call_seq > op->resume_begin_seq &&
      op->store_valid_seq > op->tag_call_seq &&
      op->resume_end_seq > op->store_valid_seq &&
      op->buffer_reusable_seq > op->resume_end_seq &&
      op->destroy_begin_seq > op->buffer_reusable_seq &&
      op->destroy_end_seq > op->destroy_begin_seq &&
      op->close_submit_seq > op->destroy_end_seq &&
      op->close_callback_seq > op->close_submit_seq &&
      op->close_cleanup_seq > op->close_callback_seq &&
      op->bytes_copied_seq == -1 && op->count_call_seq == -1 &&
      op->first_call_seq == -1 && op->generated_cleanup_seq == -1 &&
      op->publish_rejected_seq == -1 && op->terminal_reject_seq == -1;

  // Hook-before order (Step 15): real open, generated ramp calls the
  // hook submit (rc=0 HOOK, no uv_fs_read), ramp RETURNS pending
  // (suspend_returned, done=0: the actual yield point), hook outcome
  // published in the gap, THEN yield_confirmed, then the recheck in
  // the same serialization point finds it, then the single resume
  // (generated tag/count/first getters + store inside), buffer reuse,
  // destroy, real close. No read callback/cleanup (nothing submitted).
  const bool hook_before_order_ok =
      op->hook_before_yield && !op->hook_after_yield &&
      op->open_submit_seq >= 0 &&
      op->open_callback_seq > op->open_submit_seq &&
      op->open_cleanup_seq > op->open_callback_seq &&
      op->suspend_call_seq > op->open_cleanup_seq &&
      op->submit_begin_seq > op->suspend_call_seq &&
      op->submit_returned_seq > op->submit_begin_seq &&
      op->suspend_returned_seq > op->submit_returned_seq &&
      op->hook_outcome_published_seq > op->suspend_returned_seq &&
      op->yield_confirmed_seq > op->hook_outcome_published_seq &&
      op->hook_recheck_seq > op->yield_confirmed_seq &&
      op->resume_begin_seq > op->hook_recheck_seq &&
      op->tag_call_seq > op->resume_begin_seq &&
      op->count_call_seq > op->tag_call_seq &&
      op->first_call_seq > op->count_call_seq &&
      op->store_valid_seq > op->first_call_seq &&
      op->resume_end_seq > op->store_valid_seq &&
      op->buffer_reusable_seq > op->resume_end_seq &&
      op->destroy_begin_seq > op->buffer_reusable_seq &&
      op->destroy_end_seq > op->destroy_begin_seq &&
      op->close_submit_seq > op->destroy_end_seq &&
      op->close_callback_seq > op->close_submit_seq &&
      op->close_cleanup_seq > op->close_callback_seq &&
      op->read_callback_seq == -1 && op->read_cleanup_seq == -1 &&
      op->bytes_copied_seq == -1 && op->generated_cleanup_seq == -1 &&
      op->publish_rejected_seq == -1 && op->terminal_reject_seq == -1 &&
      op->blocker_submit_seq == -1 && op->cancel_requested_seq == -1 &&
      op->hook_timer_started_seq == -1 &&
      op->hook_timer_callback_seq == -1 &&
      op->hook_timer_close_requested_seq == -1;

  // Hook-after order (Step 15): same ramp/hook submit, ramp returns,
  // yield_confirmed recorded FIRST, 0ms timer armed, frame held
  // suspended while uv_run iterates, timer callback publishes the
  // hook outcome, single resume (generated getters + store inside),
  // buffer reuse, destroy, timer close requested, real close. The
  // timer-closed callback must follow its request (order vs the fs
  // close callback is a scheduling detail and is not asserted).
  const bool hook_after_order_ok =
      op->hook_after_yield && !op->hook_before_yield &&
      op->open_submit_seq >= 0 &&
      op->open_callback_seq > op->open_submit_seq &&
      op->open_cleanup_seq > op->open_callback_seq &&
      op->suspend_call_seq > op->open_cleanup_seq &&
      op->submit_begin_seq > op->suspend_call_seq &&
      op->submit_returned_seq > op->submit_begin_seq &&
      op->suspend_returned_seq > op->submit_returned_seq &&
      op->yield_confirmed_seq > op->suspend_returned_seq &&
      op->hook_timer_started_seq > op->yield_confirmed_seq &&
      op->hook_timer_callback_seq > op->hook_timer_started_seq &&
      op->hook_outcome_published_seq > op->hook_timer_callback_seq &&
      op->resume_begin_seq > op->hook_outcome_published_seq &&
      op->tag_call_seq > op->resume_begin_seq &&
      op->count_call_seq > op->tag_call_seq &&
      op->first_call_seq > op->count_call_seq &&
      op->store_valid_seq > op->first_call_seq &&
      op->resume_end_seq > op->store_valid_seq &&
      op->buffer_reusable_seq > op->resume_end_seq &&
      op->destroy_begin_seq > op->buffer_reusable_seq &&
      op->destroy_end_seq > op->destroy_begin_seq &&
      op->hook_timer_close_requested_seq > op->destroy_end_seq &&
      op->hook_timer_closed_seq > op->hook_timer_close_requested_seq &&
      op->close_submit_seq > op->destroy_end_seq &&
      op->close_callback_seq > op->close_submit_seq &&
      op->close_cleanup_seq > op->close_callback_seq &&
      op->hook_recheck_seq == -1 && op->read_callback_seq == -1 &&
      op->read_cleanup_seq == -1 && op->bytes_copied_seq == -1 &&
      op->generated_cleanup_seq == -1 && op->publish_rejected_seq == -1 &&
      op->terminal_reject_seq == -1 && op->blocker_submit_seq == -1 &&
      op->cancel_requested_seq == -1;

  const bool order_ok = op->inject_submit_failure ? reject_order_ok
                        : op->async_read_error    ? async_order_ok
                        : op->cancel_accepted_read ? cancel_order_ok
                        : op->hook_before_yield    ? hook_before_order_ok
                        : op->hook_after_yield     ? hook_after_order_ok
                                                  : success_order_ok;

  const bool success_expected =
      !op->inject_submit_failure && !op->async_read_error &&
      !op->cancel_accepted_read && !op->cancel_detected &&
      op->cancel_rc == INT_MAX && op->blocker_submit_rc == INT_MAX &&
      !op->failed && op->yield_confirmed &&
      !op->done_before_resume && op->done_after_resume &&
      op->submit_source == 1 && op->libuv_rc == 0 &&
      op->read_callback_result == op->copied_count && op->copied_count > 0 &&
      op->read_callback_count == 1 && op->resume_count == 1 &&
      op->destroy_count == 1 && op->open_cleanup_count == 1 &&
      op->read_cleanup_count == 1 && op->close_cleanup_count == 1 &&
      op->close_callback_count == 1 && op->store_valid_count == 1 &&
      op->tag_getter_calls == 1 && op->count_getter_calls == 1 &&
      op->first_getter_calls == 1 && op->generated_cleanup_calls == 0 &&
      op->publish_rejected_calls == 0 && op->have_result_valid &&
      op->result_valid && op->outcome_tag == 1 && op->outcome_error_rc == 0 &&
      !op->async_error_detected && success_order_ok &&
      alive == 0 && !op->file_open && !op->terminal_reject_detected;

  // Expected-negative terminal rejection: exactly one generated failure
  // outcome, final-suspend done at ramp return (not a pending yield), no
  // read callback, no resume, no outcome getters, no successful bytes.
  const bool reject_expected =
      op->inject_submit_failure && op->failed &&
      op->terminal_reject_detected && !op->yield_confirmed &&
      op->done_before_resume && !op->done_after_resume &&
      op->submit_source == 2 && op->injected_rc == UV_EINVAL &&
      op->libuv_rc == INT_MAX && op->publish_rejected_calls == 1 &&
      op->publish_rejected_rc == UV_EINVAL &&
      op->generated_cleanup_calls == 1 && op->read_cleanup_count == 1 &&
      op->open_cleanup_count == 1 && op->close_cleanup_count == 1 &&
      op->close_callback_count == 1 && op->store_valid_count == 1 &&
      op->have_result_valid && !op->result_valid &&
      op->tag_getter_calls == 0 && op->count_getter_calls == 0 &&
      op->first_getter_calls == 0 && op->read_callback_count == 0 &&
      op->resume_count == 0 && op->destroy_count == 1 &&
      op->outcome_tag == 0 && op->outcome_count == 0 &&
      op->copied_count == 0 && op->read_n == -1 && reject_order_ok &&
      alive == 0 && !op->file_open;

  // Expected-negative real async callback error: submission ACCEPTED by
  // real libuv (rc=0, source LIBUV, no injection), ramp returned BEFORE
  // the callback (pending yield, done=0), exactly one callback of the
  // same request delivered req->result<0 (recorded verbatim; runner
  // binds it to UV_EISDIR/-EISDIR), exactly-once cleanup, publication of
  // tag=2 with that error code, exactly one resume of the same frame in
  // which the GENERATED continuation read tag=2 (only the tag getter)
  // and stored false via validate.failure, then destroy/close exactly
  // once and a clean loop. No successful bytes, no success outcome.
  const bool async_expected =
      op->async_read_error && !op->inject_submit_failure &&
      !op->cancel_accepted_read && !op->cancel_detected &&
      op->cancel_rc == INT_MAX && op->blocker_submit_rc == INT_MAX &&
      op->failed &&
      op->async_error_detected && op->yield_confirmed &&
      !op->done_before_resume && op->done_after_resume &&
      !op->terminal_reject_detected && op->submit_source == 1 &&
      op->libuv_rc == 0 && op->injected_rc == 0 &&
      op->read_callback_count == 1 && op->read_callback_result < 0 &&
      op->outcome_error_rc ==
          static_cast<int32_t>(op->read_callback_result) &&
      op->outcome_tag == 2 && op->outcome_count == 0 &&
      op->copied_count == 0 && op->read_n == -1 && op->read_hex.empty() &&
      op->resume_count == 1 && op->destroy_count == 1 &&
      op->open_cleanup_count == 1 && op->read_cleanup_count == 1 &&
      op->close_cleanup_count == 1 && op->close_callback_count == 1 &&
      op->store_valid_count == 1 && op->have_result_valid &&
      !op->result_valid && op->tag_getter_calls == 1 &&
      op->count_getter_calls == 0 && op->first_getter_calls == 0 &&
      op->generated_cleanup_calls == 0 && op->publish_rejected_calls == 0 &&
      async_order_ok && alive == 0 && !op->file_open;

  // Expected-negative real cancellation of an accepted queued-not-
  // started read: submission ACCEPTED by real libuv (rc=0, source
  // LIBUV, no injection) behind the running blocker on the sole pool
  // thread, ramp returned BEFORE the callback (pending yield, done=0),
  // uv_cancel ACCEPTED (rc=0) only after that return/yield, exactly one
  // callback of the same request delivered UV_ECANCELED (recorded
  // verbatim; runner binds it to UV_ECANCELED/-ECANCELED), exactly-once
  // cleanup strictly after the callback, publication of tag=2 with
  // error_rc=UV_ECANCELED, exactly one resume of the same frame in
  // which the GENERATED continuation read tag=2 (only the tag getter)
  // and stored false via validate.failure, buffer reuse only after
  // callback+cleanup+resume, then destroy/close exactly once and a
  // clean loop. No successful bytes, no success outcome.
  const bool cancel_expected =
      op->cancel_accepted_read && !op->inject_submit_failure &&
      !op->async_read_error && op->failed && op->cancel_detected &&
      !op->async_error_detected && op->yield_confirmed &&
      !op->done_before_resume && op->done_after_resume &&
      !op->terminal_reject_detected && op->submit_source == 1 &&
      op->libuv_rc == 0 && op->injected_rc == 0 && op->cancel_rc == 0 &&
      op->blocker_submit_rc == 0 && op->blocker_after_count == 1 &&
      op->blocker_after_status == 0 &&
      op->read_callback_count == 1 &&
      op->read_callback_result == UV_ECANCELED &&
      op->outcome_error_rc == UV_ECANCELED &&
      op->outcome_tag == 2 && op->outcome_count == 0 &&
      op->copied_count == 0 && op->read_n == -1 && op->read_hex.empty() &&
      op->resume_count == 1 && op->destroy_count == 1 &&
      op->open_cleanup_count == 1 && op->read_cleanup_count == 1 &&
      op->close_cleanup_count == 1 && op->close_callback_count == 1 &&
      op->store_valid_count == 1 && op->have_result_valid &&
      !op->result_valid && op->tag_getter_calls == 1 &&
      op->count_getter_calls == 0 && op->first_getter_calls == 0 &&
      op->generated_cleanup_calls == 0 && op->publish_rejected_calls == 0 &&
      cancel_order_ok && alive == 0 && !op->file_open;

  // Expected hook outcome (either ordering): hook submit accepted by
  // the generated ramp's rc test (source HOOK, uv_fs_read NOT called,
  // no read callback/cleanup), pending yield acknowledged, hook
  // outcome published exactly once on the correct side of the yield
  // acknowledgement (snapshot fields prove the side), exactly one
  // resume of the same frame whose GENERATED validate.success branch
  // read tag=1/count/first and stored true, buffer reuse only after
  // resume, destroy/close exactly once, clean loop. The before
  // ordering additionally requires the found recheck; the after
  // ordering requires the timer callback/close exactly once.
  const bool hook_common_expected =
      (op->hook_before_yield != op->hook_after_yield) &&
      !op->inject_submit_failure && !op->async_read_error &&
      !op->cancel_accepted_read && !op->cancel_detected &&
      op->cancel_rc == INT_MAX && op->blocker_submit_rc == INT_MAX &&
      !op->failed && op->hook_outcome_published_flag &&
      op->hook_publish_resume_count == 0 && op->yield_confirmed &&
      !op->done_before_resume && op->done_after_resume &&
      !op->terminal_reject_detected && op->submit_source == 3 &&
      op->libuv_rc == INT_MAX && op->injected_rc == 0 &&
      op->read_callback_count == 0 && op->read_callback_result == 0 &&
      op->read_n == -1 && op->read_hex.empty() &&
      op->outcome_tag == 1 && op->outcome_error_rc == 0 &&
      op->outcome_count == 15 && op->copied_count == 15 &&
      op->copied_first_byte == static_cast<uint8_t>('h') &&
      op->resume_count == 1 && op->destroy_count == 1 &&
      op->open_cleanup_count == 1 && op->read_cleanup_count == 0 &&
      op->close_cleanup_count == 1 && op->close_callback_count == 1 &&
      op->store_valid_count == 1 && op->have_result_valid &&
      op->result_valid && op->tag_getter_calls == 1 &&
      op->count_getter_calls == 1 && op->first_getter_calls == 1 &&
      op->generated_cleanup_calls == 0 &&
      op->publish_rejected_calls == 0 && alive == 0 && !op->file_open;
  const bool hook_before_expected =
      hook_common_expected && op->hook_before_yield &&
      op->async_error_detected == false &&
      op->hook_publish_yield_confirmed == 0 && op->hook_recheck_found == 1 &&
      op->hook_timer_callback_count == 0 &&
      op->hook_timer_close_count == 0 && hook_before_order_ok;
  const bool hook_after_expected =
      hook_common_expected && op->hook_after_yield &&
      !op->async_error_detected &&
      op->hook_publish_yield_confirmed == 1 && op->hook_recheck_found == 0 &&
      op->hook_timer_start_rc == 0 && op->hook_timer_callback_count == 1 &&
      op->hook_timer_close_count == 1 && hook_after_order_ok;
  const bool hook_expected = hook_before_expected || hook_after_expected;

  const bool expected = op->inject_submit_failure ? reject_expected
                        : op->async_read_error    ? async_expected
                        : op->cancel_accepted_read ? cancel_expected
                        : (op->hook_before_yield || op->hook_after_yield)
                                                  ? hook_expected
                                                  : success_expected;

  std::printf("MODE=%s\n", op->inject_submit_failure
                               ? "native_reject_generated_coroutine_injected_submit"
                               : op->async_read_error
                                     ? "native_async_error_generated_coroutine"
                               : op->cancel_accepted_read
                                     ? "native_cancel_generated_coroutine"
                               : op->hook_before_yield
                                     ? "native_hook_before_yield_generated_coroutine"
                               : op->hook_after_yield
                                     ? "native_hook_after_yield_generated_coroutine"
                                     : "native_run_generated_coroutine");
  std::printf("SEED=%d\n", static_cast<int>(op->seed));
  std::printf("HANDLE_PTR=%p\n", op->handle_value);
  std::printf("FRAME_DONE_BEFORE_RESUME=%d\n", op->done_before_resume ? 1 : 0);
  std::printf("FRAME_DONE_AT_RAMP_RETURN=%d\n", op->done_before_resume ? 1 : 0);
  std::printf("FRAME_DONE_AFTER_RESUME=%d\n", op->done_after_resume ? 1 : 0);
  std::printf("YIELD_CONFIRMED=%d\n", op->yield_confirmed ? 1 : 0);
  std::printf("TERMINAL_REJECT_DETECTED=%d\n",
              op->terminal_reject_detected ? 1 : 0);
  std::printf("SUBMIT_SOURCE=%s\n", op->submit_source == 2 ? "INJECTED"
                                  : op->submit_source == 1 ? "LIBUV"
                                  : op->submit_source == 3 ? "HOOK" : "NONE");
  std::printf("SUBMIT_RC=%d\n", op->submit_source == 2 ? op->injected_rc
                                  : op->submit_source == 3 ? 0
                                                            : op->libuv_rc);
  if (op->submit_source == 2) {
    std::printf("INJECTED_RC=%d\n", op->injected_rc);
    std::printf("LIBUV_RC=NOT_CALLED\n");
  } else if (op->submit_source == 3) {
    std::printf("INJECTED_RC=NOT_INJECTED\n");
    std::printf("LIBUV_RC=NOT_CALLED\n");
  } else if (op->submit_source == 1) {
    std::printf("INJECTED_RC=NOT_INJECTED\n");
    std::printf("LIBUV_RC=%d\n", op->libuv_rc);
  } else {
    std::printf("INJECTED_RC=NONE\n");
    std::printf("LIBUV_RC=NONE\n");
  }
  std::printf("READ_CALLBACK_COUNT=%d\n", op->read_callback_count);
  std::printf("READ_CALLBACK_RESULT=%lld\n", op->read_callback_result);
  std::printf("READ_N=%lld\n", static_cast<long long>(op->read_n));
  std::printf("READ_HEX=%s\n", op->read_hex.c_str());
  std::printf("COPIED_COUNT=%d\n", static_cast<int>(op->copied_count));
  std::printf("OUTCOME_TAG=%d\n", static_cast<int>(op->outcome_tag));
  std::printf("OUTCOME_ERROR_RC=%d\n", static_cast<int>(op->outcome_error_rc));
  std::printf("READ_CALLBACK_ERROR=%d\n",
              (op->read_callback_count > 0 && op->read_callback_result < 0) ? 1 : 0);
  std::printf("ASYNC_ERROR_NAME=%s\n",
              op->outcome_error_rc < 0 ? uv_err_name(op->outcome_error_rc) : "NONE");
  std::printf("ASYNC_READ_ERROR_MODE=%d\n", op->async_read_error ? 1 : 0);
  std::printf("CANCEL_ACCEPTED_READ_MODE=%d\n",
              op->cancel_accepted_read ? 1 : 0);
  std::printf("CANCEL_ATTEMPTED=%d\n", op->cancel_rc != INT_MAX ? 1 : 0);
  if (op->cancel_rc != INT_MAX) {
    std::printf("CANCEL_RC=%d\n", op->cancel_rc);
    std::printf("CANCEL_ACCEPTED=%d\n", op->cancel_rc == 0 ? 1 : 0);
  } else {
    std::printf("CANCEL_RC=NOT_ATTEMPTED\n");
    std::printf("CANCEL_ACCEPTED=0\n");
  }
  std::printf("CANCEL_DETECTED=%d\n", op->cancel_detected ? 1 : 0);
  std::printf("CANCEL_ERROR_NAME=%s\n",
              op->outcome_error_rc == UV_ECANCELED ? "ECANCELED" : "NONE");
  std::printf("HOOK_BEFORE_YIELD_MODE=%d\n", op->hook_before_yield ? 1 : 0);
  std::printf("HOOK_AFTER_YIELD_MODE=%d\n", op->hook_after_yield ? 1 : 0);
  std::printf("HOOK_OUTCOME_PUBLISHED=%d\n",
              op->hook_outcome_published_flag ? 1 : 0);
  std::printf("HOOK_PHASE=%s\n",
              op->hook_phase.empty() ? "none" : op->hook_phase.c_str());
  std::printf("HOOK_OUTCOME_SEQ=%ld\n", op->hook_outcome_published_seq);
  std::printf("HOOK_PUBLISH_YIELD_CONFIRMED=%d\n",
              op->hook_publish_yield_confirmed);
  std::printf("HOOK_PUBLISH_RESUME_COUNT=%d\n",
              op->hook_publish_resume_count);
  std::printf("HOOK_RECHECK_FOUND=%d\n", op->hook_recheck_found);
  std::printf("HOOK_RECHECK_SEQ=%ld\n", op->hook_recheck_seq);
  std::printf("HOOK_TIMER_START_RC=%s\n",
              op->hook_timer_start_rc == INT_MAX
                  ? "NOT_USED"
                  : std::to_string(op->hook_timer_start_rc).c_str());
  std::printf("HOOK_TIMER_CALLBACK_COUNT=%d\n",
              op->hook_timer_callback_count);
  std::printf("HOOK_TIMER_CLOSE_COUNT=%d\n", op->hook_timer_close_count);
  std::printf("HOOK_PAYLOAD_HEX=%s\n", op->hook_payload_hex.c_str());
  std::printf("OUTCOME_SOURCE=%s\n",
              op->hook_outcome_published_flag
                  ? "HOOK"
                  : (op->outcome_tag != 0 ? "LIBUV_CALLBACK" : "NONE"));
  if (op->blocker_submit_rc != INT_MAX) {
    std::printf("BLOCKER_SUBMIT_RC=%d\n", op->blocker_submit_rc);
  } else {
    std::printf("BLOCKER_SUBMIT_RC=NOT_USED\n");
  }
  std::printf("BLOCKER_AFTER_COUNT=%d\n", op->blocker_after_count);
  std::printf("BLOCKER_AFTER_STATUS=%d\n", op->blocker_after_status);
  std::printf("THREADPOOL_ENV=%s\n",
              std::getenv("UV_THREADPOOL_SIZE") != nullptr
                  ? std::getenv("UV_THREADPOOL_SIZE")
                  : "unset");
  std::printf("OUTCOME_COUNT=%d\n", static_cast<int>(op->outcome_count));
  std::printf("COPIED_FIRST_BYTE=%d\n", static_cast<int>(op->copied_first_byte));
  std::printf("RESUME_COUNT=%d\n", op->resume_count);
  std::printf("DESTROY_COUNT=%d\n", op->destroy_count);
  std::printf("GENERATED_CLEANUP_CALLS=%d\n", op->generated_cleanup_calls);
  std::printf("PUBLISH_REJECTED_CALLS=%d\n", op->publish_rejected_calls);
  std::printf("PUBLISH_REJECTED_RC=%d\n", op->publish_rejected_rc);
  std::printf("TAG_GETTER_CALLS=%d\n", op->tag_getter_calls);
  std::printf("COUNT_GETTER_CALLS=%d\n", op->count_getter_calls);
  std::printf("FIRST_GETTER_CALLS=%d\n", op->first_getter_calls);
  std::printf("STORE_VALID_COUNT=%d\n", op->store_valid_count);
  std::printf("RESULT_VALID_STORED=%d\n", op->have_result_valid ? (op->result_valid ? 1 : 0) : -1);
  std::printf("OPEN_CLEANUP_COUNT=%d\n", op->open_cleanup_count);
  std::printf("READ_CLEANUP_COUNT=%d\n", op->read_cleanup_count);
  std::printf("CLOSE_CLEANUP_COUNT=%d\n", op->close_cleanup_count);
  std::printf("CLOSE_CALLBACK_COUNT=%d\n", op->close_callback_count);
  std::printf("BUFFER_REUSABLE_AFTER_COMPLETION=%d\n",
              op->buffer_reusable_seq >= 0 ? 1 : 0);
  std::printf("ORDER_OK=%d\n", order_ok ? 1 : 0);
  std::printf("LOOP_ALIVE_AFTER_RUN=%d\n", alive);
  if (op->hook_before_yield && expected) {
    std::printf("RESULT=OK_HOOK_BEFORE_YIELD_FROM_GENERATED\n");
  } else if (op->hook_after_yield && expected) {
    std::printf("RESULT=OK_HOOK_AFTER_YIELD_FROM_GENERATED\n");
  } else if (!op->inject_submit_failure && !op->async_read_error &&
             !op->cancel_accepted_read && expected) {
    std::printf("RESULT=OK\n");
  } else if (op->inject_submit_failure && expected) {
    std::printf("RESULT=FAIL_SUBMIT_REJECTED_FROM_GENERATED failure=%s\n",
                op->failure.c_str());
  } else if (op->async_read_error && expected) {
    std::printf("RESULT=FAIL_ASYNC_READ_ERROR_FROM_GENERATED failure=%s\n",
                op->failure.c_str());
  } else if (op->cancel_accepted_read && expected) {
    std::printf("RESULT=FAIL_READ_CANCELLED_FROM_GENERATED failure=%s\n",
                op->failure.c_str());
  } else if (!op->inject_submit_failure && op->have_result_valid &&
             !op->result_valid && op->resume_count == 1) {
    std::printf("RESULT=FAIL_GENERATED_VALIDATION failure=%s\n",
                op->failure.c_str());
  } else {
    std::printf("RESULT=FAIL failure=%s\n", op->failure.c_str());
  }

  const int close_rc = uv_loop_close(&loop);
  std::printf("LOOP_CLOSE_RC=%d\n", close_rc);

  // Success mode: exit 0 only on the full success expectation. Reject,
  // async-error and cancel modes: exit 1 is the expected-negative
  // terminal outcome when (and only when) every condition held; any
  // deviation is also exit 1 but with RESULT=FAIL, which the runner
  // distinguishes.
  const int exit_code =
      (expected && close_rc == 0 && !op->inject_submit_failure &&
       !op->async_read_error && !op->cancel_accepted_read)
          ? 0
          : 1;
  delete op;
  return exit_code;
}
