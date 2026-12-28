// Step 20 (#104) -- separated allocation accounting on ONE accepted
// configuration: O0 / direct / small from Step 17, real uv_fs_read
// through the generated coroutine, repeated post-warmup series.
//
// This host is a measurement successor of the accepted Step 17 host
// (same generated object ABI, same real libuv read at offset 0, same
// per-iteration success conditions for target small). Deliberate
// changes, all measurement-side only, declared here:
//  * only direct/small is exercised (the Step 20 contract);
//  * Op (embedding read/open/close uv_fs_t requests, the 64-byte read
//    buffer and the uv_buf_t) is a single static object reused for
//    every iteration -- no per-read heap allocation of request,
//    buffer or adapter storage is possible by construction;
//  * the per-iteration printf/std::string tracing of Step 17 is
//    REMOVED from the measured window (it allocated inside the
//    window). Instead the host emits allocation-trace marks through
//    the weak alloctrace symbols and prints only a start/summary
//    block outside the window. Marks never allocate.
// Allocation events themselves are recorded by the LD_PRELOAD
// interposer alloctrace.so (src/alloctrace.c), which sees PLT
// malloc/calloc/realloc/free/... from the executable, libuv (loop
// thread and worker threads) and other libraries alike.
//
// Usage: host20 <known-input-path> <seed-decimal> <warmup> <measured>
#include <uv.h>

#include <climits>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sys/syscall.h>
#include <unistd.h>
#include <fcntl.h>

namespace {

long os_tid() { return static_cast<long>(::syscall(SYS_gettid)); }

// Step 17 generated coroutine object (O0 variant linked in).
extern "C" void *suspend_read_small(int32_t seed, void *op, void *buf);
extern "C" void *call_entry_direct_small(int32_t seed, void *op, void *buf);
extern "C" bool adapter_coro_done(void *handle);
extern "C" void adapter_resume_or_destroy(void *handle, bool destroy);

// alloctrace.so marks (weak: a run without the preload still executes
// the workload, it only loses observability -- never a measured zero).
extern "C" __attribute__((weak)) void alloc_trace_mark(uint32_t code,
                                                       uint64_t a1, uint64_t a2);
extern "C" __attribute__((weak)) uint64_t alloc_trace_dropped(void);
extern "C" __attribute__((weak)) long alloc_trace_loop_tid(void);

enum Mark : uint32_t {
  M_SNAPSHOT = 1, M_ITER_BEGIN = 2, M_SUBMIT_BEGIN = 3, M_SUBMIT_END = 4,
  M_RAMP_RETURN = 5, M_YIELD = 6, M_CALLBACK_BEGIN = 7,
  M_REQ_CLEANUP_BEGIN = 8, M_REQ_CLEANUP_END = 9, M_OUTCOME = 10,
  M_RESUME_BEGIN = 11, M_RESUME_END = 12, M_DESTROY_BEGIN = 13,
  M_DESTROY_END = 14, M_ITER_COMPLETE = 15, M_HOST_END = 16,
};
inline void TM(uint32_t code, uint64_t a1 = 0, uint64_t a2 = 0) {
  if (&alloc_trace_mark) alloc_trace_mark(code, a1, a2);
}

struct Op {
  uv_loop_t *loop = nullptr;
  long long iteration = 0;
  long long warmup = 0;
  long long measured = 0;
  int32_t seed = 0;

  uv_fs_t open_req{};
  uv_fs_t read_req{};
  uv_fs_t close_req{};

  uv_file file = -1;
  bool file_open = false;

  static constexpr std::size_t kBufSize = 64;
  char buffer[kBufSize]{};
  uv_buf_t buf{};

  void *handle = nullptr;
  bool yield_confirmed = false;

  int32_t outcome_tag = 0;
  int32_t outcome_count = 0;
  uint8_t first_byte = 0;
  bool have_result_valid = false;
  bool result_valid = false;
  int submit_source = 0;  // 1 == LIBUV
  int libuv_rc = INT_MAX;
  ssize_t read_n = -1;

  int iter_tag_calls = 0, iter_count_calls = 0, iter_first_calls = 0,
      iter_store_calls = 0, iter_live_word_calls = 0,
      iter_live_checksum_calls = 0;
  int iter_resume_count = 0, iter_destroy_count = 0, iter_read_cleanup_count = 0;
  int iter_generated_cleanup_calls = 0, iter_publish_rejected_calls = 0;
  bool iter_read_req_cleaned = false, iter_resume_claimed = false,
       iter_destroy_claimed = false;
  int iter_done_before_resume = -1, iter_done_after_resume = -1;
  long long iter_callback_result = LLONG_MIN;

  long long successful_total = 0, successful_warmup = 0, successful_measured = 0;
  long long iterations_completed = 0;
  long long tag_total = 0, count_total = 0, first_total = 0, store_total = 0;
  long long live_word_total = 0, live_checksum_total = 0;
  long long resume_total = 0, destroy_total = 0, read_cleanup_total = 0;
  long long read_callback_total = 0;
  long long generated_cleanup_total = 0, publish_rejected_total = 0;
  int open_cleanup_count = 0, close_cleanup_count = 0;
  bool close_req_cleaned = false, snapshot_taken = false;
  bool failed = false, done = false;
  const char *failure = "";
};

Op g_op;  // the single preallocated operation object (BSS, never heap)

void cleanup_read_req_once(Op *op) {
  TM(M_REQ_CLEANUP_BEGIN, (uint64_t)op->iteration);
  if (op->iter_read_req_cleaned) {
    op->failed = true;
    op->failure = "read request cleanup attempted twice in one iteration";
    TM(M_REQ_CLEANUP_END, (uint64_t)op->iteration, 1);
    return;
  }
  op->iter_read_req_cleaned = true;
  ++op->iter_read_cleanup_count;
  ++op->read_cleanup_total;
  uv_fs_req_cleanup(&op->read_req);
  TM(M_REQ_CLEANUP_END, (uint64_t)op->iteration, 0);
}

void start_iteration(Op *op);
void on_read(uv_fs_t *req);

void on_close(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  if (op->close_req_cleaned) {
    op->failed = true;
    op->failure = "close request cleanup attempted twice";
  } else {
    op->close_req_cleaned = true;
    ++op->close_cleanup_count;
    uv_fs_req_cleanup(&op->close_req);
  }
  if (req->result < 0) { op->failed = true; op->failure = "uv_fs_close failed"; }
  op->file_open = false;
  op->file = -1;
  op->done = true;
}

void submit_close(Op *op) {
  op->close_req.data = op;
  const int rc = uv_fs_close(op->loop, &op->close_req, op->file, on_close);
  if (rc < 0) { op->failed = true; op->failure = "uv_fs_close submit failed"; op->done = true; }
}

void start_iteration(Op *op) {
  if (op->failed || op->iteration >= op->warmup + op->measured) {
    if (op->file_open && !op->done) submit_close(op);
    return;
  }
  if (op->iteration >= op->warmup && !op->snapshot_taken) {
    op->snapshot_taken = true;
    const uint64_t d = (&alloc_trace_dropped) ? alloc_trace_dropped() : 0;
    TM(M_SNAPSHOT, (uint64_t)op->iteration, d);
  }
  // Trace boundary of one read operation: preparation starts here.
  TM(M_ITER_BEGIN, (uint64_t)op->iteration);
  op->outcome_tag = 0; op->outcome_count = 0; op->first_byte = 0;
  op->have_result_valid = false; op->result_valid = false;
  op->submit_source = 0; op->libuv_rc = INT_MAX; op->read_n = -1;
  op->iter_tag_calls = op->iter_count_calls = op->iter_first_calls = 0;
  op->iter_store_calls = op->iter_live_word_calls = op->iter_live_checksum_calls = 0;
  op->iter_resume_count = op->iter_destroy_count = op->iter_read_cleanup_count = 0;
  op->iter_generated_cleanup_calls = op->iter_publish_rejected_calls = 0;
  op->iter_read_req_cleaned = op->iter_resume_claimed = op->iter_destroy_claimed = false;
  op->iter_done_before_resume = -1; op->iter_done_after_resume = -1;
  op->iter_callback_result = LLONG_MIN;
  op->handle = nullptr; op->yield_confirmed = false;
  std::memset(op->buffer, 0, sizeof(op->buffer));

  void *h = call_entry_direct_small(op->seed, static_cast<void *>(op),
                                    static_cast<void *>(op->buffer));
  op->handle = h;
  op->iter_done_before_resume = (h != nullptr && adapter_coro_done(h)) ? 1 : 0;
  TM(M_RAMP_RETURN, (uint64_t)(uintptr_t)h,
     (uint64_t)(uint32_t)op->iter_done_before_resume);
  if (h == nullptr || op->iter_done_before_resume != 0) {
    op->failed = true;
    op->failure = "generated ramp did not return a pending frame";
    ++op->iterations_completed;
    TM(M_ITER_COMPLETE, (uint64_t)op->iteration, 0);
    if (op->file_open && !op->done) submit_close(op);
    return;
  }
  op->yield_confirmed = true;
  TM(M_YIELD, (uint64_t)op->iteration);  // stage -> INFLIGHT (worker window)
}

void on_read(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  const long long current_iteration = op->iteration;
  const bool is_measured = current_iteration >= op->warmup;
  ++op->read_callback_total;
  op->iter_callback_result = (long long)req->result;
  TM(M_CALLBACK_BEGIN, (uint64_t)current_iteration,
     (uint64_t)(int64_t)req->result);  // stage -> CALLBACK
  bool io_failed = false;
  if (req->result < 0) {
    io_failed = true;
    op->read_n = -1;
    op->outcome_tag = 2; op->outcome_count = 0; op->first_byte = 0;
  } else {
    op->read_n = req->result;
    if (req->result > 0) {
      if ((size_t)req->result > Op::kBufSize) {
        io_failed = true; op->failed = true; op->failure = "read result exceeds buffer";
        op->outcome_tag = 2;
      } else {
        op->outcome_tag = 1;
        op->outcome_count = (int32_t)req->result;
        op->first_byte = (uint8_t)op->buffer[0];
      }
    } else {  // zero-byte read: not a one-buffer success for this fixture
      io_failed = true; op->outcome_tag = 2; op->outcome_count = 0;
    }
  }
  cleanup_read_req_once(op);
  TM(M_OUTCOME, (uint64_t)current_iteration,
     ((uint64_t)(uint32_t)op->outcome_tag << 32) | (uint64_t)(uint32_t)op->outcome_count);

  if (op->handle == nullptr || op->iter_resume_claimed || !op->yield_confirmed) {
    op->failed = true;
    op->failure = "resume claim refused (no yielded frame)";
  } else {
    op->iter_resume_claimed = true;
    ++op->iter_resume_count;
    ++op->resume_total;
    TM(M_RESUME_BEGIN, (uint64_t)current_iteration);
    adapter_resume_or_destroy(op->handle, false);
    op->iter_done_after_resume = adapter_coro_done(op->handle) ? 1 : 0;
    TM(M_RESUME_END, (uint64_t)current_iteration,
       (uint64_t)(uint32_t)op->iter_done_after_resume);
  }
  std::memset(op->buffer, 0, sizeof(op->buffer));
  if (op->handle != nullptr && !op->iter_destroy_claimed) {
    op->iter_destroy_claimed = true;
    ++op->iter_destroy_count;
    ++op->destroy_total;
    TM(M_DESTROY_BEGIN, (uint64_t)current_iteration);
    adapter_resume_or_destroy(op->handle, true);
    TM(M_DESTROY_END, (uint64_t)current_iteration);
    op->handle = nullptr;
  }
  const bool ok = !io_failed && !op->failed && req->result >= 0 &&
                  op->outcome_tag == 1 && op->outcome_count > 0 &&
                  op->have_result_valid && op->result_valid &&
                  op->iter_tag_calls == 1 && op->iter_count_calls == 1 &&
                  op->iter_first_calls == 1 && op->iter_store_calls == 1 &&
                  op->iter_resume_count == 1 && op->iter_destroy_count == 1 &&
                  op->iter_read_cleanup_count == 1 &&
                  op->iter_live_word_calls == 0 && op->iter_live_checksum_calls == 0 &&
                  op->iter_generated_cleanup_calls == 0 &&
                  op->iter_publish_rejected_calls == 0 &&
                  op->iter_done_before_resume == 0 && op->iter_done_after_resume == 1 &&
                  op->submit_source == 1 && op->libuv_rc == 0;
  if (ok) {
    ++op->successful_total;
    if (is_measured) ++op->successful_measured; else ++op->successful_warmup;
  } else if (!op->failed) {
    op->failed = true;
    op->failure = "iteration did not meet successful-read conditions";
  }
  ++op->iterations_completed;
  const uint64_t packed = (uint64_t)(ok ? 1 : 0) |
      ((uint64_t)(uint32_t)((int64_t)op->read_n + 1) << 8) |
      ((uint64_t)(uint32_t)((int64_t)op->outcome_count + 1) << 40);
  TM(M_ITER_COMPLETE, (uint64_t)current_iteration, packed);
  op->iteration = current_iteration + 1;
  if (!op->failed && op->iteration < op->warmup + op->measured) {
    start_iteration(op);
  } else if (op->file_open && !op->done) {
    submit_close(op);
  }
}

void on_open(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  ++op->open_cleanup_count;
  uv_fs_req_cleanup(&op->open_req);
  if (req->result < 0) {
    op->failed = true; op->failure = "uv_fs_open failed"; op->done = true;
    return;
  }
  op->file = static_cast<uv_file>(req->result);
  op->file_open = true;
  start_iteration(op);
}

}  // namespace

// ---- adapter_* operations referenced by the generated object ----
extern "C" int32_t adapter_submit_read(void *opv, void *bufv) {
  Op *op = static_cast<Op *>(opv);
  TM(M_SUBMIT_BEGIN, (uint64_t)op->iteration);
  op->buf = uv_buf_init(op->buffer, (unsigned int)sizeof(op->buffer));
  op->read_req.data = op;
  const int rc = uv_fs_read(op->loop, &op->read_req, op->file, &op->buf, 1, 0, on_read);
  op->submit_source = 1;  // LIBUV
  op->libuv_rc = rc;
  TM(M_SUBMIT_END, (uint64_t)op->iteration, (uint64_t)(int64_t)rc);
  (void)bufv;
  return rc;
}
extern "C" void adapter_cleanup_request_once(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_generated_cleanup_calls;
  ++op->generated_cleanup_total;
  cleanup_read_req_once(op);
}
extern "C" void adapter_publish_submit_rejected(void *opv, int32_t) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_publish_rejected_calls;
  ++op->publish_rejected_total;
}
extern "C" int32_t adapter_outcome_tag(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_tag_calls; ++op->tag_total;
  return op->outcome_tag;
}
extern "C" int32_t adapter_outcome_count(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_count_calls; ++op->count_total;
  return op->outcome_count;
}
extern "C" uint8_t adapter_copied_first_byte(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_first_calls; ++op->first_total;
  return op->first_byte;
}
extern "C" int32_t adapter_live_word(void *opv, int32_t) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_live_word_calls; ++op->live_word_total;
  return 0;  // unreachable for target small
}
extern "C" int32_t adapter_live_checksum(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_live_checksum_calls; ++op->live_checksum_total;
  return 0;  // unreachable for target small
}
extern "C" void adapter_store_result_valid(void *opv, bool valid) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_store_calls; ++op->store_total;
  op->have_result_valid = true;
  op->result_valid = valid;
}

int main(int argc, char **argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);
  if (argc != 5 || argv[1][0] == '\0' || std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr, "usage: host20 <known-input-path> <seed-decimal> <warmup> <measured>\n");
    return 2;
  }
  char *end = nullptr;
  const long seed_long = std::strtol(argv[2], &end, 10);
  if (end == argv[2] || *end != '\0' || seed_long < INT32_MIN || seed_long > INT32_MAX) {
    std::fprintf(stderr, "usage: seed out of range\n"); return 2;
  }
  const long warm_long = std::strtol(argv[3], &end, 10);
  if (end == argv[3] || *end != '\0' || warm_long < 1 || warm_long > 100000) {
    std::fprintf(stderr, "usage: warmup out of range\n"); return 2;
  }
  const long meas_long = std::strtol(argv[4], &end, 10);
  if (end == argv[4] || *end != '\0' || meas_long < 1 || meas_long > 100000) {
    std::fprintf(stderr, "usage: measured out of range\n"); return 2;
  }
  Op &op = g_op;
  op.seed = (int32_t)seed_long;
  op.warmup = warm_long;
  op.measured = meas_long;
  op.loop = uv_default_loop();
  const long loop_tid = os_tid();
  const long trace_loop_tid = (&alloc_trace_loop_tid) ? alloc_trace_loop_tid() : -1;
  std::printf("HOST_START loop_owner_tid=%ld trace_loop_tid=%ld trace_present=%d libuv_version=%s seed=%d warmup=%lld measured=%lld entry_mode=direct selected_target=small op_ptr=%p read_req_offset=%zu buffer_offset=%zu buf_offset=%zu open_req_offset=%zu close_req_offset=%zu op_sizeof=%zu uv_fs_t_sizeof=%zu uv_buf_t_sizeof=%zu buffer_capacity=%zu read_nbufs=1\n",
              loop_tid, trace_loop_tid, (&alloc_trace_mark) ? 1 : 0,
              uv_version_string(), (int)op.seed, op.warmup, op.measured,
              static_cast<void *>(&op),
              offsetof(Op, read_req), offsetof(Op, buffer), offsetof(Op, buf),
              offsetof(Op, open_req), offsetof(Op, close_req), sizeof(Op),
              sizeof(uv_fs_t), sizeof(uv_buf_t), sizeof(op.buffer));
  op.open_req.data = &op;
  const int orc = uv_fs_open(op.loop, &op.open_req, argv[1], O_RDONLY, 0, on_open);
  if (orc < 0) { op.failed = true; op.failure = "uv_fs_open submit failed"; op.done = true; }
  const int run_rc = uv_run(op.loop, UV_RUN_DEFAULT);
  const int alive = uv_loop_alive(op.loop);
  int close_rc = -999;
  if (alive == 0) close_rc = uv_loop_close(op.loop);
  const uint64_t dropped = (&alloc_trace_dropped) ? alloc_trace_dropped() : UINT64_MAX;
  TM(M_HOST_END, (uint64_t)op.iterations_completed, dropped);
  const bool loop_ok = (run_rc == 0 && alive == 0 && close_rc == 0);
  const bool reads_ok = !op.failed && op.snapshot_taken &&
                        op.successful_warmup == op.warmup &&
                        op.successful_measured == op.measured &&
                        op.iterations_completed == op.warmup + op.measured;
  const bool ok = loop_ok && reads_ok;
  std::printf("MODE=generated_coroutine_separated_read_allocations\n");
  std::printf("RESULT=%s\n", ok ? "OK" : "FAIL_MEASURED_REPEATED_READS");
  std::printf("FAILURE=%s\n", op.failure);
  std::printf("LIBUV_VERSION=%s\n", uv_version_string());
  std::printf("SEED=%d\n", (int)op.seed);
  std::printf("WARMUP_REQUESTED=%lld\n", op.warmup);
  std::printf("MEASURED_REQUESTED=%lld\n", op.measured);
  std::printf("ITERATIONS_COMPLETED=%lld\n", op.iterations_completed);
  std::printf("SUCCESSFUL_READS_TOTAL=%lld\n", op.successful_total);
  std::printf("SUCCESSFUL_WARMUP_READS=%lld\n", op.successful_warmup);
  std::printf("SUCCESSFUL_MEASURED_READS=%lld\n", op.successful_measured);
  std::printf("MEASUREMENT_SNAPSHOT_TAKEN=%d\n", op.snapshot_taken ? 1 : 0);
  std::printf("READ_CALLBACK_TOTAL=%lld\n", op.read_callback_total);
  std::printf("RESUME_TOTAL=%lld\n", op.resume_total);
  std::printf("DESTROY_TOTAL=%lld\n", op.destroy_total);
  std::printf("READ_CLEANUP_TOTAL=%lld\n", op.read_cleanup_total);
  std::printf("GENERATED_CLEANUP_TOTAL=%lld\n", op.generated_cleanup_total);
  std::printf("PUBLISH_REJECTED_TOTAL=%lld\n", op.publish_rejected_total);
  std::printf("TAG_CALLS_TOTAL=%lld\n", op.tag_total);
  std::printf("COUNT_CALLS_TOTAL=%lld\n", op.count_total);
  std::printf("FIRST_CALLS_TOTAL=%lld\n", op.first_total);
  std::printf("STORE_CALLS_TOTAL=%lld\n", op.store_total);
  std::printf("LIVE_WORD_CALLS_TOTAL=%lld\n", op.live_word_total);
  std::printf("LIVE_CHECKSUM_CALLS_TOTAL=%lld\n", op.live_checksum_total);
  std::printf("OPEN_CLEANUP_COUNT=%d\n", op.open_cleanup_count);
  std::printf("CLOSE_CLEANUP_COUNT=%d\n", op.close_cleanup_count);
  std::printf("UV_RUN_RC=%d\n", run_rc);
  std::printf("LOOP_ALIVE_AFTER_RUN=%d\n", alive);
  std::printf("LOOP_CLOSE_RC=%d\n", close_rc);
  std::printf("LOOP_OK=%d\n", loop_ok ? 1 : 0);
  std::printf("READS_OK=%d\n", reads_ok ? 1 : 0);
  std::printf("TRACE_DROPPED=%llu\n", (unsigned long long)dropped);
  std::printf("TRACE_PRESENT=%d\n", (&alloc_trace_mark) ? 1 : 0);
  std::printf("DENOMINATOR_DEFINITION=successful_measured_reads_iterations_ge_warmup_same_process\n");
  return ok ? 0 : 1;
}
