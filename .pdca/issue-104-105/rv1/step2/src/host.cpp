// Isolated libuv host for issue #104, Step 2 (104-HOST-1..3).
//
// Scope: ONE successful asynchronous uv_fs_read path, no coroutine,
// no LLVM, no Kolt/compiler integration, no normal-build changes.
//
// Ownership model (success path; REPORTED behaviour, not a static proof):
//   Op owns: open_req, read_req, close_req (uv_fs_t objects on the heap
//   via the Op allocation), the file handle, and the read buffer storage
//   (Op::buffer + Op::buf views). Op is allocated by main before submit
//   and freed only after uv_run has drained and the loop is closed.
//   - open callback:  validates, cleans open_req exactly once, stores
//     file, submits uv_fs_read, records READ_SUBMIT_RETURNED (seq order
//     proves control returned to the host before the read callback is
//     delivered by uv_run; it makes no claim about worker I/O progress).
//   - read callback:  runs on the loop-owner thread, copies/validates
//     the bytes while buffer+request are still valid, cleans read_req
//     exactly once, then submits uv_fs_close.
//   - close callback: cleans close_req exactly once, marks done.
//   - after uv_run:   every cleanup count must be 1, then uv_loop_close.
// The buffer/request must not be freed or reused before the read
// callback finishes using them; this host never does so.

#include <uv.h>

#include <cstdio>
#include <cstring>
#include <string>
#include <sys/syscall.h>
#include <unistd.h>
#include <vector>

namespace {

long os_tid() { return static_cast<long>(::syscall(SYS_gettid)); }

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

  int open_cleanup_count = 0;
  int read_cleanup_count = 0;
  int close_cleanup_count = 0;
  int read_callback_count = 0;
  int close_callback_count = 0;

  long read_submit_seq = -1;
  long read_callback_seq = -1;
  long read_cleanup_seq = -1;
  long close_callback_seq = -1;
  long read_callback_tid = -1;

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

void on_close(uv_fs_t* req) {
  Op* op = static_cast<Op*>(req->data);
  ++op->seq;
  std::printf("EVENT seq=%ld name=close_callback tid=%ld status=%lld result=%lld\n",
              op->seq, os_tid(), static_cast<long long>(req->result < 0 ? req->result : 0),
              static_cast<long long>(req->result));
  op->close_callback_seq = op->seq;
  ++op->close_callback_count;
  ++op->close_cleanup_count;
  std::printf("CLEANUP which=close count=%d req_ptr=%p\n", op->close_cleanup_count,
              static_cast<void*>(&op->close_req));
  uv_fs_req_cleanup(&op->close_req);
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
    op->failed = true;
    op->failure = "uv_fs_close submit failed";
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
      op->read_bytes.assign(op->buffer, static_cast<std::size_t>(req->result));
    }
    std::printf("READ_CALLBACK_VALIDATED nread=%lld\n",
                static_cast<long long>(req->result));
  }
  // Buffer and request were valid up to this point; cleanup exactly once, now.
  ++op->seq;
  op->read_cleanup_seq = op->seq;
  ++op->read_cleanup_count;
  std::printf("EVENT seq=%ld name=read_cleanup tid=%ld count=%d req_ptr=%p\n",
              op->seq, os_tid(), op->read_cleanup_count, static_cast<void*>(req));
  uv_fs_req_cleanup(&op->read_req);
  submit_close(op);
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
  op->buf = uv_buf_init(op->buffer, static_cast<unsigned int>(sizeof(op->buffer)));
  op->read_req.data = op;
  const int rc = uv_fs_read(op->loop, &op->read_req, op->file, &op->buf, 1, 0, on_read);
  ++op->seq;
  op->read_submit_seq = op->seq;
  std::printf(
      "EVENT seq=%ld name=read_submit_returned tid=%ld rc=%d op_id=1 req_ptr=%p file=%d\n",
      op->seq, os_tid(), rc, static_cast<void*>(&op->read_req), op->file);
  if (rc < 0) {
    op->failed = true;
    op->failure = "uv_fs_read submit failed";
    // No callback will arrive; clean the submitted-failed request once here
    // is NOT done: libuv documents cleanup after finish. To keep the loop
    // from hanging on this success-path-only host, close the file and stop.
    uv_stop(op->loop);
  }
}

}  // namespace

int main(int argc, char** argv) {
  if (argc != 2 || argv[1][0] == '\0' || std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr, "usage: host <known-input-path>\n");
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
  op->open_req.data = op;
  op->read_req.data = op;
  op->close_req.data = op;

  std::printf("HOST_START loop_owner_tid=%ld libuv_version=%d.%d.%d\n",
              op->loop_owner_tid, UV_VERSION_MAJOR, UV_VERSION_MINOR,
              UV_VERSION_PATCH);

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
  const bool order_ok = op->read_submit_seq >= 0 &&
                        op->read_callback_seq > op->read_submit_seq &&
                        op->read_cleanup_seq > op->read_callback_seq &&
                        op->close_callback_seq > op->read_cleanup_seq;
  const bool thread_ok = op->read_callback_tid == op->loop_owner_tid &&
                         op->read_callback_tid > 0;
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
  if (op->failed) {
    std::printf("RESULT=FAIL failure=%s\n", op->failure.c_str());
  } else {
    std::printf("RESULT=OK\n");
  }

  const int close_rc = uv_loop_close(&loop);
  std::printf("LOOP_CLOSE_RC=%d\n", close_rc);

  const int exit_code =
      (!op->failed && alive == 0 && close_rc == 0 && order_ok && thread_ok &&
       op->read_callback_count == 1 && op->read_cleanup_count == 1 &&
       op->open_cleanup_count == 1 && op->close_cleanup_count == 1 &&
       op->close_callback_count == 1)
          ? 0
          : 1;
  delete op;
  return exit_code;
}
