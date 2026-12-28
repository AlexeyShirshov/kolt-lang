// Step 11 (#104) -- standalone adapter/host that executes the GENERATED
// coroutine from the accepted Step 10 object with a real libuv read.
//
// The generated module (accepted Step 9 post-lowering IR, emitted as the
// accepted Step 10 object) defines suspend_read(seed, op, buf) -> handle
// plus the caller-side helpers adapter_coro_done / adapter_resume_or_destroy,
// and leaves seven adapter_* operations external. This file provides those
// operations for real (no fake callback, no hand-written coroutine):
//
//   adapter_submit_read(op, buf)      -> real uv_fs_read submitted from
//                                        inside the generated ramp, before
//                                        the ramp returns to the host
//   adapter_cleanup_request_once(op)  -> guarded exactly-once cleanup of the
//                                        read request (generated-code path;
//                                        never taken on the success path)
//   adapter_publish_submit_rejected   -> records a submit rejection
//                                        (never taken on the success path)
//   adapter_outcome_tag/count/first   -> terminal outcome published by the
//                                        host callback into the op record
//   adapter_store_result_valid(op, v) -> bool stored by the GENERATED
//                                        continuation after it recomputes
//                                        trunc(seed + 41) from the seed it
//                                        spilled in its frame before suspend
//                                        and compares it with the first byte
//
// Sequence on the single successful path (all on the loop-owner thread
// except libuv's internal worker, which never touches Op or the frame):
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
// terminal callback. No CLR/Kolt integration, no failure/cancel scenario
// is delivered by this step; the submit-rejected adapter entries exist only
// because the accepted object references them at link time.
//
// Usage: host <known-input-path> <seed-decimal>
// The caller chooses seed so that trunc(seed+41) equals the fixture's first
// byte for the successful run; the validation itself happens in generated
// code, not here. Host exit 0 iff the generated continuation stored
// result_valid=true and every exactly-once/order condition held.

#include <uv.h>

#include <climits>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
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
  int32_t outcome_tag = 0;  // 0 empty, 1 success
  int32_t outcome_count = 0;
  uint8_t copied_first_byte = 0;
  char copied_bytes[kBufSize]{};
  int32_t copied_count = 0;
  std::string read_hex;

  bool have_result_valid = false;
  bool result_valid = false;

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

  bool failed = false;
  std::string failure;
  bool done = false;
};

long ev(Op *op) { return ++op->seq; }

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
    op->failed = true;
    op->failure = "uv_fs_read failed in callback";
    op->read_n = -1;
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

  if (req->result >= 0 && op->copied_count > 0) {
    // Publish the terminal outcome into the op record AFTER cleanup, then
    // claim the single transition and resume the same frame exactly once.
    // The generated continuation reads this copy through the getters.
    op->outcome_tag = 1;
    op->outcome_count = op->copied_count;
    op->copied_first_byte = static_cast<uint8_t>(op->copied_bytes[0]);
    const long ps = ev(op);
    op->outcome_published_seq = ps;
    std::printf("EVENT seq=%ld name=outcome_published tid=%ld tag=%d count=%d first_byte=%d op_ptr=%p\n",
                ps, os_tid(), op->outcome_tag, op->outcome_count,
                static_cast<int>(op->copied_first_byte), static_cast<void *>(op));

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
  // consumed only the copied bytes). libuv no longer references the buffer.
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
  // First (and only) entry into the generated coroutine. Its ramp submits
  // the real read through adapter_submit_read below and then suspends,
  // returning the frame handle here -- before any callback can be delivered
  // (this callback is still executing on the loop thread inside uv_run).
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
    op->yield_confirmed = true;
    const long ys = ev(op);
    op->yield_confirmed_seq = ys;
    std::printf("EVENT seq=%ld name=yield_confirmed tid=%ld handle_ptr=%p op_ptr=%p read_req_ptr=%p\n",
                ys, os_tid(), h, static_cast<void *>(op),
                static_cast<void *>(&op->read_req));
  } else {
    op->failed = true;
    op->failure = "generated coroutine did not yield a suspended frame";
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
  const int rc = uv_fs_read(op->loop, &op->read_req, op->file, &op->buf, 1, 0,
                            on_read);
  op->libuv_rc = rc;
  {
    const long s = ev(op);
    op->submit_returned_seq = s;
    std::printf("EVENT seq=%ld name=adapter_submit_read_returned tid=%ld rc=%d source=LIBUV req_ptr=%p op_ptr=%p file=%d\n",
                s, os_tid(), rc, static_cast<void *>(&op->read_req),
                static_cast<void *>(op), op->file);
  }
  return rc;
}

extern "C" void adapter_cleanup_request_once(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->generated_cleanup_calls;
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_cleanup_request_once_from_generated tid=%ld call_count=%d op_ptr=%p\n",
              s, os_tid(), op->generated_cleanup_calls, static_cast<void *>(op));
  cleanup_read_req_once(op);
}

extern "C" void adapter_publish_submit_rejected(void *opv, int32_t rc) {
  Op *op = static_cast<Op *>(opv);
  ++op->publish_rejected_calls;
  op->publish_rejected_rc = rc;
  const long s = ev(op);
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
  if (argc != 3 || argv[1][0] == '\0' || std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr, "usage: host <known-input-path> <seed-decimal>\n");
    return 2;
  }
  char *end = nullptr;
  const long seed_long = std::strtol(argv[2], &end, 10);
  if (end == argv[2] || *end != '\0' || seed_long < INT32_MIN ||
      seed_long > INT32_MAX) {
    std::fprintf(stderr, "usage: host <known-input-path> <seed-decimal>\n");
    return 2;
  }
  const char *path = argv[1];

  uv_loop_t loop{};
  if (uv_loop_init(&loop) < 0) {
    std::fprintf(stderr, "uv_loop_init failed\n");
    return 1;
  }

  Op *op = new Op();
  op->loop = &loop;
  op->loop_owner_tid = os_tid();
  op->seed = static_cast<int32_t>(seed_long);
  op->open_req.data = op;
  op->read_req.data = op;
  op->close_req.data = op;

  std::printf("HOST_START loop_owner_tid=%ld libuv_version=%d.%d.%d seed=%d op_ptr=%p buffer_ptr=%p read_req_ptr=%p\n",
              op->loop_owner_tid, UV_VERSION_MAJOR, UV_VERSION_MINOR,
              UV_VERSION_PATCH, static_cast<int>(op->seed),
              static_cast<void *>(op), static_cast<void *>(op->buffer),
              static_cast<void *>(&op->read_req));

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

  const bool order_ok =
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

  const bool expected =
      !op->failed && op->yield_confirmed && !op->done_before_resume &&
      op->done_after_resume && op->libuv_rc == 0 &&
      op->read_callback_result == op->copied_count && op->copied_count > 0 &&
      op->read_callback_count == 1 && op->resume_count == 1 &&
      op->destroy_count == 1 && op->open_cleanup_count == 1 &&
      op->read_cleanup_count == 1 && op->close_cleanup_count == 1 &&
      op->close_callback_count == 1 && op->store_valid_count == 1 &&
      op->tag_getter_calls == 1 && op->count_getter_calls == 1 &&
      op->first_getter_calls == 1 && op->generated_cleanup_calls == 0 &&
      op->publish_rejected_calls == 0 && op->have_result_valid &&
      op->result_valid && op->outcome_tag == 1 && order_ok && alive == 0 &&
      !op->file_open;

  std::printf("MODE=native_run_generated_coroutine\n");
  std::printf("SEED=%d\n", static_cast<int>(op->seed));
  std::printf("HANDLE_PTR=%p\n", op->handle_value);
  std::printf("FRAME_DONE_BEFORE_RESUME=%d\n", op->done_before_resume ? 1 : 0);
  std::printf("FRAME_DONE_AFTER_RESUME=%d\n", op->done_after_resume ? 1 : 0);
  std::printf("YIELD_CONFIRMED=%d\n", op->yield_confirmed ? 1 : 0);
  std::printf("SUBMIT_SOURCE=LIBUV\n");
  std::printf("SUBMIT_RC=%d\n", op->libuv_rc);
  std::printf("READ_CALLBACK_COUNT=%d\n", op->read_callback_count);
  std::printf("READ_CALLBACK_RESULT=%lld\n", op->read_callback_result);
  std::printf("READ_N=%lld\n", static_cast<long long>(op->read_n));
  std::printf("READ_HEX=%s\n", op->read_hex.c_str());
  std::printf("COPIED_COUNT=%d\n", static_cast<int>(op->copied_count));
  std::printf("OUTCOME_TAG=%d\n", static_cast<int>(op->outcome_tag));
  std::printf("OUTCOME_COUNT=%d\n", static_cast<int>(op->outcome_count));
  std::printf("COPIED_FIRST_BYTE=%d\n", static_cast<int>(op->copied_first_byte));
  std::printf("RESUME_COUNT=%d\n", op->resume_count);
  std::printf("DESTROY_COUNT=%d\n", op->destroy_count);
  std::printf("GENERATED_CLEANUP_CALLS=%d\n", op->generated_cleanup_calls);
  std::printf("PUBLISH_REJECTED_CALLS=%d\n", op->publish_rejected_calls);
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
  if (expected) {
    std::printf("RESULT=OK\n");
  } else if (op->have_result_valid && !op->result_valid &&
             op->resume_count == 1) {
    std::printf("RESULT=FAIL_GENERATED_VALIDATION failure=%s\n",
                op->failure.c_str());
  } else {
    std::printf("RESULT=FAIL failure=%s\n", op->failure.c_str());
  }

  const int close_rc = uv_loop_close(&loop);
  std::printf("LOOP_CLOSE_RC=%d\n", close_rc);

  const int exit_code = (expected && close_rc == 0) ? 0 : 1;
  delete op;
  return exit_code;
}
