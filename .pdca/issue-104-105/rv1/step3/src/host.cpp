// Isolated libuv host for issue #104, Step 3 successor of accepted Step 2.
//
// Scope: ONE deterministic immediate uv_fs_read submission failure via
// fault injection (mode --inject-read-submit-failure), plus the preserved
// successful asynchronous uv_fs_read path (no flag, as in Step 2).
// No open failure, no late/async callback failure, no LLVM, no coroutine,
// no Kolt/compiler integration, no normal-build changes.
//
// Submission contract used (libuv docs, Context7 /libuv/libuv):
//   - error codes are negative; when a callback-taking function returns
//     an error, the callback will never be called;
//   - uv_fs_req_cleanup must always be called on filesystem requests to
//     free internal allocations, after the request has finished.
// The injection wrapper emulates that finished-failed-submission shape:
// in inject mode it returns UV_EINVAL immediately WITHOUT calling
// uv_fs_read (LIBUV_RC=NOT_CALLED, see summary), so an injected status is
// never presented as an error actually returned by libuv. In success mode
// the wrapper calls the real uv_fs_read and any negative return takes the
// same host failure path with READ_SUBMIT_SOURCE=LIBUV.
//
// Ownership (both paths; REPORTED behaviour, not a static proof):
//   Op owns open_req/read_req/close_req (uv_fs_t storage inside the heap
//   Op), the file handle, and the 64-byte read buffer storage; Op::buf is
//   a view into that buffer. Op is allocated by main before submit and
//   freed only after uv_run has drained and the loop is closed.
//   - success: open callback cleans open_req once, submits read; the read
//     callback copies/validates bytes while buffer+request are valid,
//     cleans read_req exactly once, then submits close; close callback
//     cleans close_req exactly once.
//   - reject: open callback cleans open_req once, installs the buffer
//     view, attempts submission (injected UV_EINVAL, no libuv call, no
//     callback queued and none awaited). The host then cleans read_req
//     exactly once on this path (guarded; the callback path cannot also
//     run because no callback is delivered), never reads buffer bytes
//     after that cleanup, and submits uv_fs_close for the acquired file.
//     uv_run ends because the close callback drains the loop -- this host
//     never stops the loop to fake the absence of a read callback.

#include <uv.h>

#include <climits>
#include <cstdio>
#include <cstring>
#include <string>
#include <sys/syscall.h>
#include <unistd.h>

namespace {

long os_tid() { return static_cast<long>(::syscall(SYS_gettid)); }

enum SubmitSource { kSubmitNone = 0, kSubmitLibuv = 1, kSubmitInjected = 2 };

struct Op {
  uv_loop_t* loop = nullptr;
  long loop_owner_tid = 0;
  long seq = 0;

  uv_fs_t open_req{};
  uv_fs_t read_req{};
  uv_fs_t close_req{};

  uv_file file = -1;
  bool file_open = false;

  static constexpr std::size_t kBufSize = 64;
  char buffer[kBufSize]{};
  uv_buf_t buf{};

  bool inject_read_submit_failure = false;
  int submit_source = kSubmitNone;
  int injected_rc = 0;
  int libuv_rc = INT_MAX;  // INT_MAX prints as NOT_CALLED below

  int open_cleanup_count = 0;
  int read_cleanup_count = 0;
  int close_cleanup_count = 0;
  bool read_req_cleaned = false;
  bool close_req_cleaned = false;
  int read_callback_count = 0;
  int close_callback_count = 0;

  long read_submit_seq = -1;
  long read_callback_seq = -1;
  long read_cleanup_seq = -1;
  long close_callback_seq = -1;
  long read_callback_tid = -1;
  long close_callback_tid = -1;

  std::string read_bytes;
  ssize_t read_n = -1;
  int status = 0;
  bool done = false;
  bool failed = false;
  std::string failure;
};

void event(Op* op, const char* name) {
  ++op->seq;
  std::printf("EVENT seq=%ld name=%s tid=%ld\n", op->seq, name, os_tid());
}

// Exactly-once cleanup of the read request, guarded. Emits the sequenced
// read_cleanup event used to order the rejection path.
void cleanup_read_req_once(Op* op) {
  ++op->seq;
  op->read_cleanup_seq = op->seq;
  if (op->read_req_cleaned) {
    op->failed = true;
    op->failure = "read request cleanup attempted twice";
    std::printf("EVENT seq=%ld name=read_cleanup_double tid=%ld count=%d req_ptr=%p\n",
                op->seq, os_tid(), op->read_cleanup_count,
                static_cast<void*>(&op->read_req));
    return;
  }
  op->read_req_cleaned = true;
  ++op->read_cleanup_count;
  std::printf("EVENT seq=%ld name=read_cleanup tid=%ld count=%d req_ptr=%p\n",
              op->seq, os_tid(), op->read_cleanup_count,
              static_cast<void*>(&op->read_req));
  uv_fs_req_cleanup(&op->read_req);
  // After this point the host does not access Op::buffer bytes on this
  // path: reject path never copied any; success path copied before here.
}

void cleanup_close_req_once(Op* op) {
  if (op->close_req_cleaned) {
    op->failed = true;
    op->failure = "close request cleanup attempted twice";
    return;
  }
  op->close_req_cleaned = true;
  ++op->close_cleanup_count;
  std::printf("CLEANUP which=close count=%d req_ptr=%p\n", op->close_cleanup_count,
              static_cast<void*>(&op->close_req));
  uv_fs_req_cleanup(&op->close_req);
}

void on_close(uv_fs_t* req) {
  Op* op = static_cast<Op*>(req->data);
  ++op->seq;
  std::printf("EVENT seq=%ld name=close_callback tid=%ld status=%lld result=%lld\n",
              op->seq, os_tid(), static_cast<long long>(req->result < 0 ? req->result : 0),
              static_cast<long long>(req->result));
  op->close_callback_seq = op->seq;
  op->close_callback_tid = os_tid();
  ++op->close_callback_count;
  cleanup_close_req_once(op);
  if (req->result < 0) {
    op->failed = true;
    op->failure = "uv_fs_close failed";
  }
  op->file_open = false;
  op->file = -1;
  op->done = true;
}

void submit_close(Op* op) {
  const int rc = uv_fs_close(op->loop, &op->close_req, op->file, on_close);
  std::printf("CLOSE_SUBMIT rc=%d file=%d req_ptr=%p\n", rc, op->file,
              static_cast<void*>(&op->close_req));
  if (rc < 0) {
    // Close itself was rejected at submission: no close callback will
    // arrive, so release the close request here exactly once and drop
    // the file handle record. (Not exercised by the Step 3 scenarios;
    // keeps the failure path from leaking the request.)
    op->failed = true;
    op->failure = "uv_fs_close submit failed";
    cleanup_close_req_once(op);
    op->file_open = false;
    op->file = -1;
    op->done = true;
  }
}

void on_read(uv_fs_t* req) {
  Op* op = static_cast<Op*>(req->data);
  ++op->seq;
  op->read_callback_seq = op->seq;
  op->read_callback_tid = os_tid();
  ++op->read_callback_count;
  std::printf(
      "EVENT seq=%ld name=read_callback tid=%ld status=%lld result=%lld req_ptr=%p\n",
      op->seq, os_tid(), static_cast<long long>(req->result < 0 ? req->result : 0),
      static_cast<long long>(req->result),
      static_cast<void*>(req));
  if (req->result < 0) {
    op->failed = true;
    op->failure = "uv_fs_read failed";
  } else {
    op->read_n = req->result;
    if (req->result > 0) {
      // Last byte access to Op::buffer on the success path.
      op->read_bytes.assign(op->buffer, static_cast<std::size_t>(req->result));
    }
    std::printf("READ_CALLBACK_VALIDATED nread=%lld\n",
                static_cast<long long>(req->result));
  }
  // Buffer and request were valid up to this point; cleanup exactly once, now.
  cleanup_read_req_once(op);
  submit_close(op);
}

// Submission wrapper: the single injection point. In inject mode it
// returns UV_EINVAL without calling libuv; otherwise it forwards to the
// real uv_fs_read. Output params keep injected vs actual libuv status
// explicitly separate for the run record.
int submit_read(Op* op) {
  op->buf = uv_buf_init(op->buffer, static_cast<unsigned int>(sizeof(op->buffer)));
  op->read_req.data = op;
  if (op->inject_read_submit_failure) {
    op->submit_source = kSubmitInjected;
    op->injected_rc = UV_EINVAL;
    op->libuv_rc = INT_MAX;
    std::printf("FAULT_INJECTION op_id=1 action=read_submit_rejected_without_libuv_call injected_rc=%d req_ptr=%p file=%d\n",
                op->injected_rc, static_cast<void*>(&op->read_req), op->file);
    return op->injected_rc;
  }
  const int rc = uv_fs_read(op->loop, &op->read_req, op->file, &op->buf, 1, 0, on_read);
  op->submit_source = kSubmitLibuv;
  op->injected_rc = 0;
  op->libuv_rc = rc;
  return rc;
}

const char* submit_source_name(int source) {
  if (source == kSubmitLibuv) return "LIBUV";
  if (source == kSubmitInjected) return "INJECTED";
  return "NONE";
}

void on_open(uv_fs_t* req) {
  Op* op = static_cast<Op*>(req->data);
  ++op->seq;
  std::printf("EVENT seq=%ld name=open_callback tid=%ld status=%lld result=%lld\n",
              op->seq, os_tid(), static_cast<long long>(req->result < 0 ? req->result : 0),
              static_cast<long long>(req->result));
  ++op->open_cleanup_count;
  std::printf("CLEANUP which=open count=%d req_ptr=%p\n", op->open_cleanup_count,
              static_cast<void*>(req));
  uv_fs_req_cleanup(&op->open_req);
  if (req->result < 0) {
    op->failed = true;
    op->failure = "uv_fs_open failed";
    op->done = true;
    return;
  }
  op->file = static_cast<uv_file>(req->result);
  op->file_open = true;
  const int rc = submit_read(op);
  ++op->seq;
  op->read_submit_seq = op->seq;
  std::printf(
      "EVENT seq=%ld name=read_submit_returned tid=%ld rc=%d source=%s op_id=1 req_ptr=%p file=%d\n",
      op->seq, os_tid(), rc, submit_source_name(op->submit_source),
      static_cast<void*>(&op->read_req), op->file);
  if (rc < 0) {
    // Immediate submission rejection: per the libuv contract no read
    // callback will be delivered for this request, so the host must not
    // wait for one. It releases the read request exactly once here and
    // closes the acquired file; uv_run then drains via the close
    // callback alone (no loop stop is used on this path).
    op->failed = true;
    op->failure = "uv_fs_read submit rejected (no callback expected)";
    cleanup_read_req_once(op);
    submit_close(op);
  }
}

}  // namespace

int main(int argc, char** argv) {
  const bool inject =
      argc == 3 && std::strcmp(argv[2], "--inject-read-submit-failure") == 0;
  if (!((argc == 2) || inject) || argv[1][0] == '\0' || std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr,
                 "usage: host <known-input-path> [--inject-read-submit-failure]\n");
    return 2;
  }
  const char* path = argv[1];

  uv_loop_t loop{};
  if (uv_loop_init(&loop) < 0) {
    std::fprintf(stderr, "uv_loop_init failed\n");
    return 1;
  }

  Op* op = new Op();
  op->loop = &loop;
  op->loop_owner_tid = os_tid();
  op->inject_read_submit_failure = inject;
  op->open_req.data = op;
  op->read_req.data = op;
  op->close_req.data = op;

  std::printf("HOST_START loop_owner_tid=%ld libuv_version=%d.%d.%d mode=%s\n",
              op->loop_owner_tid, UV_VERSION_MAJOR, UV_VERSION_MINOR,
              UV_VERSION_PATCH, inject ? "inject_read_submit_failure" : "success");

  const int rc = uv_fs_open(&loop, &op->open_req, path, O_RDONLY, 0, on_open);
  ++op->seq;
  std::printf("EVENT seq=%ld name=open_submit_returned tid=%ld rc=%d req_ptr=%p\n",
              op->seq, os_tid(), rc, static_cast<void*>(&op->open_req));
  if (rc < 0) {
    std::printf("RESULT=FAIL stage=open_submit rc=%d\n", rc);
    uv_fs_req_cleanup(&op->open_req);
    const int crc = uv_loop_close(&loop);
    std::printf("LOOP_CLOSE_RC=%d\n", crc);
    delete op;
    return 1;
  }

  event(op, "before_uv_run");
  const int run_rc = uv_run(&loop, UV_RUN_DEFAULT);
  std::printf("UV_RUN_RC=%d\n", run_rc);
  const int alive = uv_loop_alive(&loop);

  // Summary (machine-readable; verifier re-checks every field).
  std::string hex;
  static const char* kHex = "0123456789abcdef";
  for (unsigned char c : op->read_bytes) {
    hex += kHex[(c >> 4) & 0xF];
    hex += kHex[c & 0xF];
  }
  const bool order_ok =
      op->inject_read_submit_failure
          ? (op->read_submit_seq >= 0 && op->read_callback_seq == -1 &&
             op->read_cleanup_seq > op->read_submit_seq &&
             op->close_callback_seq > op->read_cleanup_seq)
          : (op->read_submit_seq >= 0 &&
             op->read_callback_seq > op->read_submit_seq &&
             op->read_cleanup_seq > op->read_callback_seq &&
             op->close_callback_seq > op->read_cleanup_seq);
  const bool thread_ok =
      op->inject_read_submit_failure
          ? (op->read_callback_count == 0 && op->close_callback_tid > 0 &&
             op->close_callback_tid == op->loop_owner_tid)
          : (op->read_callback_tid == op->loop_owner_tid &&
             op->read_callback_tid > 0);
  std::printf("MODE=%s\n", op->inject_read_submit_failure
                               ? "inject_read_submit_failure"
                               : "success");
  std::printf("READ_SUBMIT_SOURCE=%s\n", submit_source_name(op->submit_source));
  std::printf("READ_SUBMIT_RC=%d\n",
              op->submit_source == kSubmitInjected ? op->injected_rc : op->libuv_rc);
  if (op->submit_source == kSubmitInjected) {
    std::printf("INJECTED_RC=%d\n", op->injected_rc);
    std::printf("LIBUV_RC=NOT_CALLED\n");
  } else if (op->submit_source == kSubmitLibuv) {
    std::printf("INJECTED_RC=NOT_INJECTED\n");
    std::printf("LIBUV_RC=%d\n", op->libuv_rc);
  } else {
    std::printf("INJECTED_RC=NONE\n");
    std::printf("LIBUV_RC=NONE\n");
  }
  std::printf("READ_LEN=%lld\n", static_cast<long long>(op->read_n));
  std::printf("READ_HEX=%s\n", hex.c_str());
  std::printf("READ_CALLBACK_COUNT=%d\n", op->read_callback_count);
  std::printf("READ_CLEANUP_COUNT=%d\n", op->read_cleanup_count);
  std::printf("OPEN_CLEANUP_COUNT=%d\n", op->open_cleanup_count);
  std::printf("CLOSE_CLEANUP_COUNT=%d\n", op->close_cleanup_count);
  std::printf("CLOSE_CALLBACK_COUNT=%d\n", op->close_callback_count);
  std::printf("THREAD_MATCH=%d\n", thread_ok ? 1 : 0);
  std::printf("ORDER_OK=%d\n", order_ok ? 1 : 0);
  std::printf("LOOP_ALIVE_AFTER_RUN=%d\n", alive);
  if (op->inject_read_submit_failure && op->failed &&
      op->submit_source == kSubmitInjected) {
    std::printf("RESULT=FAIL_SUBMIT_REJECTED failure=%s\n", op->failure.c_str());
  } else if (op->failed) {
    std::printf("RESULT=FAIL failure=%s\n", op->failure.c_str());
  } else {
    std::printf("RESULT=OK\n");
  }

  const int close_rc = uv_loop_close(&loop);
  std::printf("LOOP_CLOSE_RC=%d\n", close_rc);

  bool expected = false;
  int expected_exit = 1;
  if (op->inject_read_submit_failure) {
    // Expected-negative scenario: the host behaved exactly as specified
    // for a rejected submission, so the visible operation outcome is the
    // failure (exit 1); the runner records it against this identity.
    expected = op->failed && alive == 0 && close_rc == 0 && order_ok && thread_ok &&
               op->submit_source == kSubmitInjected &&
               op->injected_rc == UV_EINVAL && op->libuv_rc == INT_MAX &&
               op->read_callback_count == 0 && op->read_cleanup_count == 1 &&
               op->read_req_cleaned && op->open_cleanup_count == 1 &&
               op->close_cleanup_count == 1 && op->close_callback_count == 1 &&
               op->read_n == -1 && op->read_bytes.empty() && !op->file_open;
    expected_exit = 1;
  } else {
    expected = !op->failed && alive == 0 && close_rc == 0 && order_ok && thread_ok &&
               op->submit_source == kSubmitLibuv && op->libuv_rc == 0 &&
               op->read_callback_count == 1 && op->read_cleanup_count == 1 &&
               op->open_cleanup_count == 1 && op->close_cleanup_count == 1 &&
               op->close_callback_count == 1;
    expected_exit = 0;
  }
  const int exit_code = expected ? expected_exit : 1;
  delete op;
  return exit_code;
}
