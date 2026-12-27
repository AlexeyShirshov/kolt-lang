// Step 17 (#104) -- successor measurement host for the 8-cell matrix
// O0/O2 x direct/runtime-indirect entry x {suspend_read_small,
// suspend_read_large}. Derived from the accepted Step 16 host (same
// libuv workload, same --wrap frame accounting); the generated object
// linked in differs (O0/O2 pipeline) and the entry path is selected
// at runtime by argv: direct calls go to call_entry_direct_small /
// call_entry_direct_large, indirect calls go through
// call_entry_indirect(fn, ...) where fn is produced by the noinline
// resolve_target() from the runtime target code -- the selected
// target is therefore not a compile-time constant at the entry call
// site in the generated object. Both targets share one ABI
// (i8*(i32,i8*,i8*)); the large target additionally obtains eight
// opaque adapter_live_word(op,i) values before suspension and checks
// their weighted checksum in the generated resume continuation via
// adapter_live_checksum(op). A read counts successful iff every
// per-iteration condition held, including generated result_valid and
// the target-correct live-checksum call count (small: 0, large: 1).
// Frame accounting identical to Step 16: wrapped malloc in the
// synchronous entry window whose pointer equals the returned handle;
// snapshot at first measured iteration; startup/warmup excluded.
//
// Usage: host <known-input-path> <seed-decimal> <warmup> <measured>
//            <direct|indirect> <small|large>
#include <uv.h>

#include <atomic>
#include <climits>
#include <cstddef>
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

// Defined in the generated coroutine object (Step 17 O0/O2 variants).
using TargetFn = void *(*)(int32_t, void *, void *);
extern "C" void *suspend_read_small(int32_t seed, void *op, void *buf);
extern "C" void *suspend_read_large(int32_t seed, void *op, void *buf);
extern "C" void *call_entry_direct_small(int32_t seed, void *op, void *buf);
extern "C" void *call_entry_direct_large(int32_t seed, void *op, void *buf);
extern "C" void *call_entry_indirect(TargetFn fn, int32_t seed, void *op,
                                     void *buf);
// Runtime selection of the indirect target: noinline and in this TU,
// but call_entry_indirect lives in the separately compiled generated
// object (no LTO), so its call through fn stays an indirect call.
[[gnu::noinline]] TargetFn resolve_target(int target_code) {
  return target_code == 1 ? &suspend_read_large : &suspend_read_small;
}
extern "C" bool adapter_coro_done(void *handle);
extern "C" void adapter_resume_or_destroy(void *handle, bool destroy);

// ---- --wrap accounting -------------------------------------------------
extern "C" void *__real_malloc(std::size_t size);
extern "C" void __real_free(void *ptr);

struct WrapRec {
  void *ptr = nullptr;
  std::size_t size = 0;
  void *caller = nullptr;
};

std::atomic<long long> g_wrap_malloc_calls{0};
std::atomic<long long> g_wrap_malloc_bytes{0};
std::atomic<long long> g_wrap_free_calls{0};
std::atomic<long long> g_frame_alloc_calls{0};
std::atomic<long long> g_frame_alloc_bytes{0};
std::atomic<long long> g_frame_free_matched{0};

thread_local bool t_in_ramp = false;
thread_local WrapRec t_ramp_recs[32];
thread_local int t_ramp_n = 0;
thread_local long long t_ramp_overflow = 0;
thread_local bool t_in_rd = false;
thread_local WrapRec t_rd_recs[32];
thread_local int t_rd_n = 0;
thread_local long long t_rd_overflow = 0;

}  // namespace

extern "C" void *__wrap_malloc(std::size_t size) {
  g_wrap_malloc_calls.fetch_add(1, std::memory_order_relaxed);
  g_wrap_malloc_bytes.fetch_add(static_cast<long long>(size),
                                 std::memory_order_relaxed);
  void *caller = __builtin_return_address(0);
  void *p = __real_malloc(size);
  if (t_in_ramp && p != nullptr) {
    if (t_ramp_n < 32) {
      t_ramp_recs[t_ramp_n++] = WrapRec{p, size, caller};
    } else {
      ++t_ramp_overflow;
    }
  }
  return p;
}

extern "C" void __wrap_free(void *ptr) {
  g_wrap_free_calls.fetch_add(1, std::memory_order_relaxed);
  if (ptr != nullptr && t_in_rd) {
    void *caller = __builtin_return_address(0);
    if (t_rd_n < 32) {
      t_rd_recs[t_rd_n++] = WrapRec{ptr, 0, caller};
    } else {
      ++t_rd_overflow;
    }
  }
  __real_free(ptr);
}

namespace {

struct Op {
  uv_loop_t *loop = nullptr;
  long loop_owner_tid = 0;
  long seq = 0;
  int32_t seed = 0;
  long long warmup = 0;
  long long measured = 0;
  long long iteration = 0;  // current/next iteration index (0-based)
  int mode_code = 0;        // 0 direct, 1 runtime-indirect
  int target_code = 0;      // 0 small, 1 large

  uv_fs_t open_req{};
  uv_fs_t read_req{};
  uv_fs_t close_req{};

  uv_file file = -1;
  bool file_open = false;

  static constexpr std::size_t kBufSize = 64;
  char buffer[kBufSize]{};
  uv_buf_t buf{};

  void *handle = nullptr;
  void *handle_value = nullptr;
  bool yield_confirmed = false;

  // Per-iteration outcome (reset at every iteration start).
  int32_t outcome_tag = 0;
  int32_t outcome_count = 0;
  int32_t outcome_error_rc = 0;
  uint8_t copied_first_byte = 0;
  char copied_bytes[kBufSize]{};
  int32_t copied_count = 0;
  std::string read_hex;
  bool have_result_valid = false;
  bool result_valid = false;
  int submit_source = 0;  // 1 == LIBUV
  int libuv_rc = INT_MAX;
  ssize_t read_n = -1;
  long long read_callback_result = 0;

  int iter_tag_calls = 0;
  int iter_count_calls = 0;
  int iter_first_calls = 0;
  int iter_store_calls = 0;
  int iter_live_word_calls = 0;
  int iter_live_checksum_calls = 0;
  int iter_resume_count = 0;
  int iter_destroy_count = 0;
  int iter_read_cleanup_count = 0;
  int iter_generated_cleanup_calls = 0;
  int iter_publish_rejected_calls = 0;
  bool iter_read_req_cleaned = false;
  bool iter_resume_claimed = false;
  bool iter_destroy_claimed = false;
  long long iter_frame_alloc_matched = 0;
  long long iter_frame_alloc_size = -1;
  long long iter_frame_free_matched = 0;
  int iter_done_before_resume = -1;
  int iter_done_after_resume = -1;

  // Cumulative totals.
  long long successful_total = 0;
  long long successful_warmup = 0;
  long long successful_measured = 0;
  long long iterations_completed = 0;
  long long live_word_total = 0;
  long long live_checksum_total = 0;
  long long resume_total = 0;
  long long destroy_total = 0;
  long long read_cleanup_total = 0;
  long long read_callback_total = 0;
  int open_cleanup_count = 0;
  int close_cleanup_count = 0;
  bool close_req_cleaned = false;

  // Measured-phase snapshot (taken when iteration == warmup starts).
  bool snapshot_taken = false;
  long long snap_frame_alloc_calls = 0;
  long long snap_frame_alloc_bytes = 0;
  long long snap_frame_free_matched = 0;
  long long snap_wrap_malloc_calls = 0;
  long long snap_wrap_malloc_bytes = 0;
  long long snap_wrap_free_calls = 0;

  bool failed = false;
  std::string failure;
  bool done = false;
};

long ev(Op *op) { return ++op->seq; }

void cleanup_read_req_once(Op *op) {
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=read_cleanup tid=%ld count=%d req_ptr=%p iteration=%lld\n",
              s, os_tid(), op->iter_read_cleanup_count + 1,
              static_cast<void *>(&op->read_req), op->iteration);
  if (op->iter_read_req_cleaned) {
    op->failed = true;
    op->failure = "read request cleanup attempted twice in one iteration";
    return;
  }
  op->iter_read_req_cleaned = true;
  ++op->iter_read_cleanup_count;
  ++op->read_cleanup_total;
  uv_fs_req_cleanup(&op->read_req);
}

void start_iteration(Op *op);
void on_read(uv_fs_t *req);

void on_close(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=close_callback tid=%ld result=%lld req_ptr=%p\n",
              s, os_tid(), static_cast<long long>(req->result),
              static_cast<void *>(req));
  if (op->close_req_cleaned) {
    op->failed = true;
    op->failure = "close request cleanup attempted twice";
  } else {
    op->close_req_cleaned = true;
    ++op->close_cleanup_count;
    const long cs = ev(op);
    std::printf("EVENT seq=%ld name=close_cleanup tid=%ld count=%d req_ptr=%p\n",
                cs, os_tid(), op->close_cleanup_count,
                static_cast<void *>(&op->close_req));
    uv_fs_req_cleanup(&op->close_req);
  }
  if (req->result < 0) {
    op->failed = true;
    op->failure = "uv_fs_close failed";
  }
  op->file_open = false;
  op->file = -1;
  op->done = true;
}

void submit_close(Op *op) {
  op->close_req.data = op;
  const int rc = uv_fs_close(op->loop, &op->close_req, op->file, on_close);
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=close_submit_returned tid=%ld rc=%d file=%d req_ptr=%p iteration=%lld\n",
              s, os_tid(), rc, op->file,
              static_cast<void *>(&op->close_req), op->iteration);
  if (rc < 0) {
    op->failed = true;
    op->failure = "uv_fs_close submit failed";
    op->done = true;
  }
}

std::string join_sizes(const WrapRec *recs, int n) {
  std::string out;
  for (int i = 0; i < n; ++i) {
    if (i) out += ",";
    out += std::to_string(recs[i].size);
  }
  return out;
}

void start_iteration(Op *op) {
  if (op->failed || op->iteration >= op->warmup + op->measured) {
    if (op->file_open && !op->done) submit_close(op);
    return;
  }
  const bool is_measured = op->iteration >= op->warmup;
  if (is_measured && !op->snapshot_taken) {
    op->snapshot_taken = true;
    op->snap_frame_alloc_calls =
        g_frame_alloc_calls.load(std::memory_order_relaxed);
    op->snap_frame_alloc_bytes =
        g_frame_alloc_bytes.load(std::memory_order_relaxed);
    op->snap_frame_free_matched =
        g_frame_free_matched.load(std::memory_order_relaxed);
    op->snap_wrap_malloc_calls =
        g_wrap_malloc_calls.load(std::memory_order_relaxed);
    op->snap_wrap_malloc_bytes =
        g_wrap_malloc_bytes.load(std::memory_order_relaxed);
    op->snap_wrap_free_calls =
        g_wrap_free_calls.load(std::memory_order_relaxed);
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=measurement_snapshot tid=%ld iteration=%lld frame_alloc_calls=%lld frame_alloc_bytes=%lld frame_free_matched=%lld wrap_malloc_calls=%lld wrap_malloc_bytes=%lld wrap_free_calls=%lld successful_total=%lld\n",
                s, os_tid(), op->iteration, op->snap_frame_alloc_calls,
                op->snap_frame_alloc_bytes, op->snap_frame_free_matched,
                op->snap_wrap_malloc_calls, op->snap_wrap_malloc_bytes,
                op->snap_wrap_free_calls, op->successful_total);
  }
  // Reset per-iteration state.
  op->outcome_tag = 0;
  op->outcome_count = 0;
  op->outcome_error_rc = 0;
  op->copied_first_byte = 0;
  std::memset(op->copied_bytes, 0, sizeof(op->copied_bytes));
  op->copied_count = 0;
  op->read_hex.clear();
  op->have_result_valid = false;
  op->result_valid = false;
  op->submit_source = 0;
  op->libuv_rc = INT_MAX;
  op->read_n = -1;
  op->read_callback_result = 0;
  op->iter_tag_calls = 0;
  op->iter_count_calls = 0;
  op->iter_first_calls = 0;
  op->iter_store_calls = 0;
  op->iter_live_word_calls = 0;
  op->iter_live_checksum_calls = 0;
  op->iter_resume_count = 0;
  op->iter_destroy_count = 0;
  op->iter_read_cleanup_count = 0;
  op->iter_generated_cleanup_calls = 0;
  op->iter_publish_rejected_calls = 0;
  op->iter_read_req_cleaned = false;
  op->iter_resume_claimed = false;
  op->iter_destroy_claimed = false;
  op->iter_frame_alloc_matched = 0;
  op->iter_frame_alloc_size = -1;
  op->iter_frame_free_matched = 0;
  op->iter_done_before_resume = -1;
  op->iter_done_after_resume = -1;
  op->handle = nullptr;
  op->handle_value = nullptr;
  op->yield_confirmed = false;
  std::memset(op->buffer, 0, sizeof(op->buffer));
  t_ramp_n = 0;
  t_ramp_overflow = 0;
  t_rd_n = 0;
  t_rd_overflow = 0;

  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=iteration_begin tid=%ld iteration=%lld phase=%s seed=%d op_ptr=%p buf_ptr=%p file=%d entry_mode=%s selected_target=%s\n",
                s, os_tid(), op->iteration,
                is_measured ? "measured" : "warmup", static_cast<int>(op->seed),
                static_cast<void *>(op), static_cast<void *>(op->buffer),
                op->file, op->mode_code == 1 ? "indirect" : "direct",
                op->target_code == 1 ? "large" : "small");
  }
  TargetFn selected_fn = resolve_target(op->target_code);
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=suspend_read_call_begin tid=%ld iteration=%lld seed=%d op_ptr=%p buf_ptr=%p file=%d entry_mode=%s selected_target=%s selected_fn_ptr=%p direct_call=%d indirect_call=%d\n",
                s, os_tid(), op->iteration, static_cast<int>(op->seed),
                static_cast<void *>(op), static_cast<void *>(op->buffer),
                op->file, op->mode_code == 1 ? "indirect" : "direct",
                op->target_code == 1 ? "large" : "small",
                reinterpret_cast<void *>(selected_fn),
                op->mode_code == 0 ? 1 : 0, op->mode_code == 1 ? 1 : 0);
  }
  t_in_ramp = true;
  t_ramp_n = 0;
  void *h = nullptr;
  if (op->mode_code == 1) {
    h = call_entry_indirect(selected_fn, op->seed, static_cast<void *>(op),
                            static_cast<void *>(op->buffer));
  } else if (op->target_code == 1) {
    h = call_entry_direct_large(op->seed, static_cast<void *>(op),
                                static_cast<void *>(op->buffer));
  } else {
    h = call_entry_direct_small(op->seed, static_cast<void *>(op),
                                static_cast<void *>(op->buffer));
  }
  t_in_ramp = false;
  op->handle = h;
  op->handle_value = h;
  op->iter_done_before_resume =
      (h != nullptr && adapter_coro_done(h)) ? 1 : 0;
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=suspend_read_returned tid=%ld iteration=%lld handle_ptr=%p done=%d op_ptr=%p direct_call=%d indirect_call=%d entry_mode=%s selected_target=%s\n",
                s, os_tid(), op->iteration, h, op->iter_done_before_resume,
                static_cast<void *>(op), op->mode_code == 0 ? 1 : 0,
                op->mode_code == 1 ? 1 : 0,
                op->mode_code == 1 ? "indirect" : "direct",
                op->target_code == 1 ? "large" : "small");
  }
  // Classify the frame allocation: exactly the wrapped malloc during
  // this ramp window whose returned pointer is the handle.
  long long matched = 0;
  long long matched_size = -1;
  void *matched_caller = nullptr;
  for (int i = 0; i < t_ramp_n; ++i) {
    if (t_ramp_recs[i].ptr == h && h != nullptr) {
      ++matched;
      matched_size = static_cast<long long>(t_ramp_recs[i].size);
      matched_caller = t_ramp_recs[i].caller;
    }
  }
  op->iter_frame_alloc_matched = matched;
  op->iter_frame_alloc_size = matched_size;
  if (matched == 1) {
    g_frame_alloc_calls.fetch_add(1, std::memory_order_relaxed);
    g_frame_alloc_bytes.fetch_add(matched_size, std::memory_order_relaxed);
  } else if (matched > 1) {
    op->failed = true;
    op->failure = "more than one ramp-window wrapped malloc returned iteration handle";
  }
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=frame_allocation_classified tid=%ld iteration=%lld phase=%s matched=%lld requested_size=%lld handle_ptr=%p candidate_count=%d candidate_overflow=%lld candidate_sizes=%s matched_caller=%p op_ptr=%p\n",
                s, os_tid(), op->iteration,
                is_measured ? "measured" : "warmup", matched, matched_size,
                h, t_ramp_n, t_ramp_overflow,
                join_sizes(t_ramp_recs, t_ramp_n).c_str(), matched_caller,
                static_cast<void *>(op));
  }
  if (h == nullptr || op->iter_done_before_resume != 0) {
    op->failed = true;
    op->failure = "generated ramp did not return a pending frame";
    ++op->iterations_completed;
    if (op->file_open && !op->done) submit_close(op);
    return;
  }
  op->yield_confirmed = true;
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=yield_confirmed tid=%ld iteration=%lld handle_ptr=%p op_ptr=%p read_req_ptr=%p\n",
                s, os_tid(), op->iteration, h, static_cast<void *>(op),
                static_cast<void *>(&op->read_req));
  }
}

void on_read(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  const long long current_iteration = op->iteration;
  const bool is_measured = current_iteration >= op->warmup;
  ++op->read_callback_total;
  op->read_callback_result = static_cast<long long>(req->result);
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=read_callback tid=%ld iteration=%lld result=%lld req_ptr=%p op_ptr=%p\n",
                s, os_tid(), current_iteration,
                static_cast<long long>(req->result),
                static_cast<void *>(req), static_cast<void *>(op));
  }
  bool io_failed = false;
  if (req->result < 0) {
    io_failed = true;
    op->read_n = -1;
    op->outcome_error_rc = static_cast<int32_t>(req->result);
  } else {
    op->read_n = req->result;
    if (req->result > 0) {
      if (static_cast<std::size_t>(req->result) > Op::kBufSize) {
        io_failed = true;
        op->failed = true;
        op->failure = "read result exceeds buffer";
      } else {
        std::memcpy(op->copied_bytes, op->buffer,
                    static_cast<std::size_t>(req->result));
        op->copied_count = static_cast<int32_t>(req->result);
        static const char *kHex = "0123456789abcdef";
        op->read_hex.clear();
        for (ssize_t i = 0; i < req->result; ++i) {
          const unsigned char c =
              static_cast<unsigned char>(op->copied_bytes[i]);
          op->read_hex += kHex[(c >> 4) & 0xF];
          op->read_hex += kHex[c & 0xF];
        }
        const long cs = ev(op);
        std::printf("EVENT seq=%ld name=read_bytes_copied tid=%ld iteration=%lld count=%lld first_byte=%d buffer_ptr=%p req_ptr=%p\n",
                    cs, os_tid(), current_iteration,
                    static_cast<long long>(req->result),
                    op->copied_count > 0
                        ? static_cast<int>(
                              static_cast<unsigned char>(op->copied_bytes[0]))
                        : -1,
                    static_cast<void *>(op->buffer),
                    static_cast<void *>(req));
      }
    }
  }
  cleanup_read_req_once(op);
  if (req->result >= 0 && op->copied_count > 0) {
    op->outcome_tag = 1;
    op->outcome_count = op->copied_count;
    op->copied_first_byte = static_cast<uint8_t>(op->copied_bytes[0]);
    op->outcome_error_rc = 0;
  } else {
    op->outcome_tag = 2;
    op->outcome_count = 0;
    op->copied_first_byte = 0;
  }
  {
    const long ps = ev(op);
    std::printf("EVENT seq=%ld name=outcome_published tid=%ld iteration=%lld tag=%d count=%d first_byte=%d error_rc=%d op_ptr=%p\n",
                ps, os_tid(), current_iteration, op->outcome_tag,
                op->outcome_count, static_cast<int>(op->copied_first_byte),
                static_cast<int>(op->outcome_error_rc),
                static_cast<void *>(op));
  }
  // Exactly one resume of the same frame (generated helper).
  if (op->handle == nullptr || op->iter_resume_claimed ||
      !op->yield_confirmed) {
    op->failed = true;
    op->failure = "resume claim refused (no yielded frame)";
  } else {
    op->iter_resume_claimed = true;
    ++op->iter_resume_count;
    ++op->resume_total;
    const long rs = ev(op);
    std::printf("EVENT seq=%ld name=resume_begin tid=%ld iteration=%lld handle_ptr=%p op_ptr=%p\n",
                rs, os_tid(), current_iteration, op->handle,
                static_cast<void *>(op));
    t_in_rd = true;
    adapter_resume_or_destroy(op->handle, false);
    t_in_rd = false;
    op->iter_done_after_resume = adapter_coro_done(op->handle) ? 1 : 0;
    const long re = ev(op);
    std::printf("EVENT seq=%ld name=resume_end tid=%ld iteration=%lld handle_ptr=%p done=%d op_ptr=%p\n",
                re, os_tid(), current_iteration, op->handle,
                op->iter_done_after_resume, static_cast<void *>(op));
  }
  std::memset(op->buffer, 0, sizeof(op->buffer));
  {
    const long bs = ev(op);
    std::printf("EVENT seq=%ld name=buffer_reusable_after_completion tid=%ld iteration=%lld buffer_ptr=%p req_ptr=%p\n",
                bs, os_tid(), current_iteration,
                static_cast<void *>(op->buffer), static_cast<void *>(req));
  }
  if (op->handle != nullptr && !op->iter_destroy_claimed) {
    op->iter_destroy_claimed = true;
    ++op->iter_destroy_count;
    ++op->destroy_total;
    const long ds = ev(op);
    std::printf("EVENT seq=%ld name=destroy_begin tid=%ld iteration=%lld handle_ptr=%p done=%d\n",
                ds, os_tid(), current_iteration, op->handle,
                op->iter_done_after_resume);
    t_in_rd = true;
    adapter_resume_or_destroy(op->handle, true);
    t_in_rd = false;
    const long de = ev(op);
    std::printf("EVENT seq=%ld name=destroy_end tid=%ld iteration=%lld handle_ptr=%p\n",
                de, os_tid(), current_iteration, op->handle);
    op->handle = nullptr;
  }
  // Classify frame frees over resume/destroy windows (balance check).
  long long free_matched = 0;
  for (int i = 0; i < t_rd_n; ++i) {
    if (t_rd_recs[i].ptr == op->handle_value &&
        op->handle_value != nullptr) {
      ++free_matched;
    }
  }
  op->iter_frame_free_matched = free_matched;
  if (free_matched > 0) {
    g_frame_free_matched.fetch_add(free_matched, std::memory_order_relaxed);
  }
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=frame_free_classified tid=%ld iteration=%lld phase=%s matched=%lld handle_ptr=%p candidate_count=%d candidate_overflow=%lld op_ptr=%p\n",
                s, os_tid(), current_iteration,
                is_measured ? "measured" : "warmup", free_matched,
                op->handle_value, t_rd_n, t_rd_overflow,
                static_cast<void *>(op));
  }
  const bool ok = !io_failed && !op->failed && req->result >= 0 &&
                  op->copied_count > 0 && op->outcome_tag == 1 &&
                  op->have_result_valid && op->result_valid &&
                  op->iter_tag_calls == 1 && op->iter_count_calls == 1 &&
                  op->iter_first_calls == 1 && op->iter_store_calls == 1 &&
                  op->iter_resume_count == 1 && op->iter_destroy_count == 1 &&
                  op->iter_read_cleanup_count == 1 &&
                  ((op->target_code == 1 && op->iter_live_checksum_calls == 1 &&
                    op->iter_live_word_calls == 8) ||
                   (op->target_code == 0 && op->iter_live_checksum_calls == 0 &&
                    op->iter_live_word_calls == 0)) &&
                  op->iter_generated_cleanup_calls == 0 &&
                  op->iter_publish_rejected_calls == 0 &&
                  op->iter_done_before_resume == 0 &&
                  op->iter_done_after_resume == 1 &&
                  op->submit_source == 1 && op->libuv_rc == 0;
  if (ok) {
    ++op->successful_total;
    if (is_measured) {
      ++op->successful_measured;
    } else {
      ++op->successful_warmup;
    }
  } else if (!op->failed) {
    op->failed = true;
    op->failure = "iteration did not meet successful-read conditions (see events)";
  }
  ++op->iterations_completed;
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=iteration_complete tid=%ld iteration=%lld phase=%s ok=%d successful=%d read_n=%lld copied_count=%d result_valid=%d resume_count=%d destroy_count=%d read_cleanup_count=%d frame_alloc_matched=%lld frame_alloc_size=%lld frame_free_matched=%lld tag_calls=%d count_calls=%d first_calls=%d store_calls=%d libuv_rc=%d live_word_calls=%d live_checksum_calls=%d entry_mode=%s selected_target=%s\n",
                s, os_tid(), current_iteration,
                is_measured ? "measured" : "warmup", ok ? 1 : 0, ok ? 1 : 0,
                static_cast<long long>(op->read_n), op->copied_count,
                (op->have_result_valid && op->result_valid) ? 1 : 0,
                op->iter_resume_count, op->iter_destroy_count,
                op->iter_read_cleanup_count, op->iter_frame_alloc_matched,
                op->iter_frame_alloc_size, op->iter_frame_free_matched,
                op->iter_tag_calls, op->iter_count_calls, op->iter_first_calls,
                op->iter_store_calls, op->libuv_rc, op->iter_live_word_calls,
                op->iter_live_checksum_calls,
                op->mode_code == 1 ? "indirect" : "direct",
                op->target_code == 1 ? "large" : "small");
  }
  op->iteration = current_iteration + 1;
  if (!op->failed && op->iteration < op->warmup + op->measured) {
    start_iteration(op);
  } else if (op->file_open && !op->done) {
    submit_close(op);
  }
}

void on_open(uv_fs_t *req) {
  Op *op = static_cast<Op *>(req->data);
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=open_callback tid=%ld result=%lld req_ptr=%p\n",
              s, os_tid(), static_cast<long long>(req->result),
              static_cast<void *>(req));
  ++op->open_cleanup_count;
  {
    const long cs = ev(op);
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
  start_iteration(op);
}

}  // namespace

// ---- adapter_* operations referenced by the generated object ----
extern "C" int32_t adapter_submit_read(void *opv, void *bufv) {
  Op *op = static_cast<Op *>(opv);
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=adapter_submit_read_begin tid=%ld iteration=%lld buf_ptr=%p buffer_ptr=%p buf_is_buffer=%d op_ptr=%p file=%d\n",
                s, os_tid(), op->iteration, bufv,
                static_cast<void *>(op->buffer),
                bufv == static_cast<void *>(op->buffer) ? 1 : 0,
                static_cast<void *>(op), op->file);
  }
  op->buf = uv_buf_init(op->buffer,
                        static_cast<unsigned int>(sizeof(op->buffer)));
  op->read_req.data = op;
  const int rc = uv_fs_read(op->loop, &op->read_req, op->file, &op->buf, 1, 0,
                            on_read);
  op->submit_source = 1;  // LIBUV
  op->libuv_rc = rc;
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=adapter_submit_read_returned tid=%ld iteration=%lld rc=%d source=LIBUV libuv_called=1 req_ptr=%p op_ptr=%p file=%d offset=0\n",
                s, os_tid(), op->iteration, rc,
                static_cast<void *>(&op->read_req), static_cast<void *>(op),
                op->file);
  }
  return rc;
}

extern "C" void adapter_cleanup_request_once(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_generated_cleanup_calls;
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_cleanup_request_once_from_generated tid=%ld iteration=%lld call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration, op->iter_generated_cleanup_calls,
              static_cast<void *>(op));
  cleanup_read_req_once(op);
}

extern "C" void adapter_publish_submit_rejected(void *opv, int32_t rc) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_publish_rejected_calls;
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_publish_submit_rejected_from_generated tid=%ld iteration=%lld rc=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration, static_cast<int>(rc),
              op->iter_publish_rejected_calls, static_cast<void *>(op));
}

extern "C" int32_t adapter_outcome_tag(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_tag_calls;
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_outcome_tag_call tid=%ld iteration=%lld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration, static_cast<int>(op->outcome_tag),
              op->iter_tag_calls, static_cast<void *>(op));
  return op->outcome_tag;
}

extern "C" int32_t adapter_outcome_count(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_count_calls;
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_outcome_count_call tid=%ld iteration=%lld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration, static_cast<int>(op->outcome_count),
              op->iter_count_calls, static_cast<void *>(op));
  return op->outcome_count;
}

extern "C" uint8_t adapter_copied_first_byte(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_first_calls;
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_copied_first_byte_call tid=%ld iteration=%lld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration,
              static_cast<int>(op->copied_first_byte), op->iter_first_calls,
              static_cast<void *>(op));
  return op->copied_first_byte;
}

uint32_t live_word_value(int32_t seed, int32_t idx) {
  uint32_t w = static_cast<uint32_t>(seed) * 1103515245u + 12345u;
  w += static_cast<uint32_t>(idx + 1) * 2654435761u;
  w ^= w >> 16;
  w *= 2246822519u;
  w ^= w >> 13;
  return w;
}

extern "C" int32_t adapter_live_word(void *opv, int32_t idx) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_live_word_calls;
  ++op->live_word_total;
  const int32_t v = static_cast<int32_t>(live_word_value(op->seed, idx));
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_live_word_call tid=%ld iteration=%lld idx=%d value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration, static_cast<int>(idx),
              static_cast<int>(v), op->iter_live_word_calls,
              static_cast<void *>(op));
  return v;
}

extern "C" int32_t adapter_live_checksum(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_live_checksum_calls;
  ++op->live_checksum_total;
  uint32_t sum = 0;
  for (int i = 0; i < 8; ++i) {
    const uint32_t acc =
        live_word_value(op->seed, i) + static_cast<uint32_t>(op->seed);
    sum += acc * static_cast<uint32_t>(2 * i + 1);
  }
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_live_checksum_call tid=%ld iteration=%lld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration, static_cast<int32_t>(sum),
              op->iter_live_checksum_calls, static_cast<void *>(op));
  return static_cast<int32_t>(sum);
}

extern "C" void adapter_store_result_valid(void *opv, bool valid) {
  Op *op = static_cast<Op *>(opv);
  ++op->iter_store_calls;
  op->have_result_valid = true;
  op->result_valid = valid;
  const long s = ev(op);
  std::printf("EVENT seq=%ld name=adapter_store_result_valid tid=%ld iteration=%lld value=%d call_count=%d op_ptr=%p\n",
              s, os_tid(), op->iteration, valid ? 1 : 0, op->iter_store_calls,
              static_cast<void *>(op));
}

int main(int argc, char **argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);
  if (argc != 7 || argv[1][0] == '\0' || std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr,
                 "usage: host <known-input-path> <seed-decimal> <warmup> "
                 "<measured> <direct|indirect> <small|large>\n");
    return 2;
  }
  char *end = nullptr;
  const long seed_long = std::strtol(argv[2], &end, 10);
  if (end == argv[2] || *end != '\0' || seed_long < INT32_MIN ||
      seed_long > INT32_MAX) {
    std::fprintf(stderr, "usage: host <known-input-path> <seed-decimal> <warmup> <measured>\n");
    return 2;
  }
  const long warm_long = std::strtol(argv[3], &end, 10);
  if (end == argv[3] || *end != '\0' || warm_long < 1 || warm_long > 100000) {
    std::fprintf(stderr, "usage: host <known-input-path> <seed-decimal> <warmup> <measured>\n");
    return 2;
  }
  const long meas_long = std::strtol(argv[4], &end, 10);
  if (end == argv[4] || *end != '\0' || meas_long < 1 || meas_long > 100000) {
    std::fprintf(stderr, "usage: host <known-input-path> <seed-decimal> <warmup> <measured>\n");
    return 2;
  }
  const char *path = argv[1];
  int mode_code;
  if (std::strcmp(argv[5], "direct") == 0) mode_code = 0;
  else if (std::strcmp(argv[5], "indirect") == 0) mode_code = 1;
  else { std::fprintf(stderr, "usage: mode must be direct|indirect\n"); return 2; }
  int target_code;
  if (std::strcmp(argv[6], "small") == 0) target_code = 0;
  else if (std::strcmp(argv[6], "large") == 0) target_code = 1;
  else { std::fprintf(stderr, "usage: target must be small|large\n"); return 2; }

  Op op;
  op.mode_code = mode_code;
  op.target_code = target_code;
  op.seed = static_cast<int32_t>(seed_long);
  op.warmup = warm_long;
  op.measured = meas_long;
  op.loop = uv_default_loop();
  op.loop_owner_tid = os_tid();
  std::printf("HOST_START loop_owner_tid=%ld libuv_version=%s seed=%d warmup=%lld measured=%lld buffer_ptr=%p read_req_ptr=%p op_ptr=%p suspend_read_small_ptr=%p suspend_read_large_ptr=%p call_entry_direct_small_ptr=%p call_entry_direct_large_ptr=%p call_entry_indirect_ptr=%p adapter_coro_done_ptr=%p adapter_resume_or_destroy_ptr=%p entry_mode=%s selected_target=%s wrap=gnu_ld_malloc_free candidate=generated_coroutine_object\n",
              op.loop_owner_tid, uv_version_string(), static_cast<int>(op.seed),
              op.warmup, op.measured, static_cast<void *>(op.buffer),
              static_cast<void *>(&op.read_req), static_cast<void *>(&op),
              reinterpret_cast<void *>(&suspend_read_small),
              reinterpret_cast<void *>(&suspend_read_large),
              reinterpret_cast<void *>(&call_entry_direct_small),
              reinterpret_cast<void *>(&call_entry_direct_large),
              reinterpret_cast<void *>(&call_entry_indirect),
              reinterpret_cast<void *>(&adapter_coro_done),
              reinterpret_cast<void *>(&adapter_resume_or_destroy),
              op.mode_code == 1 ? "indirect" : "direct",
              op.target_code == 1 ? "large" : "small");
  op.open_req.data = &op;
  const int orc = uv_fs_open(op.loop, &op.open_req, path, O_RDONLY, 0, on_open);
  {
    const long s = ev(&op);
    std::printf("EVENT seq=%ld name=open_submit_returned tid=%ld rc=%d req_ptr=%p path=%s\n",
                s, os_tid(), orc, static_cast<void *>(&op.open_req), path);
  }
  if (orc < 0) {
    op.failed = true;
    op.failure = "uv_fs_open submit failed";
    op.done = true;
  }
  const int run_rc = uv_run(op.loop, UV_RUN_DEFAULT);
  const int alive = uv_loop_alive(op.loop);
  int close_rc = -999;
  if (alive == 0) {
    close_rc = uv_loop_close(op.loop);
  }

  const long long frame_alloc_total =
      g_frame_alloc_calls.load(std::memory_order_relaxed);
  const long long frame_bytes_total =
      g_frame_alloc_bytes.load(std::memory_order_relaxed);
  const long long frame_free_total =
      g_frame_free_matched.load(std::memory_order_relaxed);
  const long long wrap_malloc_total =
      g_wrap_malloc_calls.load(std::memory_order_relaxed);
  const long long wrap_malloc_bytes_total =
      g_wrap_malloc_bytes.load(std::memory_order_relaxed);
  const long long wrap_free_total =
      g_wrap_free_calls.load(std::memory_order_relaxed);

  long long meas_alloc = -1, meas_bytes = -1, meas_free = -1;
  long long meas_wrap_malloc = -1, meas_wrap_bytes = -1, meas_wrap_free = -1;
  if (op.snapshot_taken) {
    meas_alloc = frame_alloc_total - op.snap_frame_alloc_calls;
    meas_bytes = frame_bytes_total - op.snap_frame_alloc_bytes;
    meas_free = frame_free_total - op.snap_frame_free_matched;
    meas_wrap_malloc = wrap_malloc_total - op.snap_wrap_malloc_calls;
    meas_wrap_bytes = wrap_malloc_bytes_total - op.snap_wrap_malloc_bytes;
    meas_wrap_free = wrap_free_total - op.snap_wrap_free_calls;
  }
  const long long denom = op.successful_measured;
  long long alloc_q6 = -1, bytes_q6 = -1;
  if (denom > 0 && meas_alloc >= 0) {
    alloc_q6 = (meas_alloc * 1000000LL) / denom;
    bytes_q6 = (meas_bytes * 1000000LL) / denom;
  }
  const bool loop_ok = (run_rc == 0 && alive == 0 && close_rc == 0);
  const bool reads_ok = !op.failed && op.snapshot_taken &&
                        op.successful_warmup == op.warmup &&
                        op.successful_measured == op.measured &&
                        op.iterations_completed == op.warmup + op.measured;
  const bool ok = loop_ok && reads_ok;
  const char *result = ok ? "OK" : "FAIL_MEASURED_REPEATED_READS";
  if (!ok && op.failure.empty()) op.failure = "measured repeated-read conditions not met";

  std::printf("MODE=matrix_generated_coroutine_repeated_reads\n");
  std::printf("ENTRY_MODE=%s\n", op.mode_code == 1 ? "indirect" : "direct");
  std::printf("SELECTED_TARGET=%s\n", op.target_code == 1 ? "large" : "small");
  std::printf("LIVE_WORD_CALLS_TOTAL=%lld\n", op.live_word_total);
  std::printf("LIVE_CHECKSUM_CALLS_TOTAL=%lld\n", op.live_checksum_total);
  std::printf("RESULT=%s\n", result);
  std::printf("FAILURE=%s\n", op.failure.c_str());
  std::printf("LIBUV_VERSION=%s\n", uv_version_string());
  std::printf("SEED=%d\n", static_cast<int>(op.seed));
  std::printf("WARMUP_REQUESTED=%lld\n", op.warmup);
  std::printf("MEASURED_REQUESTED=%lld\n", op.measured);
  std::printf("ITERATIONS_COMPLETED=%lld\n", op.iterations_completed);
  std::printf("SUCCESSFUL_READS_TOTAL=%lld\n", op.successful_total);
  std::printf("SUCCESSFUL_WARMUP_READS=%lld\n", op.successful_warmup);
  std::printf("SUCCESSFUL_MEASURED_READS=%lld\n", op.successful_measured);
  std::printf("MEASUREMENT_SNAPSHOT_TAKEN=%d\n", op.snapshot_taken ? 1 : 0);
  std::printf("FRAME_ALLOCATIONS_TOTAL_CLASSIFIED=%lld\n", frame_alloc_total);
  std::printf("FRAME_ALLOCATED_BYTES_TOTAL_CLASSIFIED=%lld\n", frame_bytes_total);
  std::printf("FRAME_FREE_MATCHED_TOTAL=%lld\n", frame_free_total);
  std::printf("MEASURED_FRAME_ALLOCATIONS=%lld\n", meas_alloc);
  std::printf("MEASURED_FRAME_ALLOCATED_BYTES=%lld\n", meas_bytes);
  std::printf("MEASURED_FRAME_FREE_MATCHED=%lld\n", meas_free);
  std::printf("FRAME_ALLOC_PER_SUCCESSFUL_READ_NUM=%lld\n", meas_alloc);
  std::printf("FRAME_ALLOC_PER_SUCCESSFUL_READ_DEN=%lld\n", denom);
  std::printf("FRAME_ALLOC_PER_SUCCESSFUL_READ_Q6=%lld\n", alloc_q6);
  std::printf("FRAME_BYTES_PER_SUCCESSFUL_READ_Q6=%lld\n", bytes_q6);
  std::printf("WRAP_MALLOC_CALLS_TOTAL=%lld\n", wrap_malloc_total);
  std::printf("WRAP_MALLOC_BYTES_TOTAL=%lld\n", wrap_malloc_bytes_total);
  std::printf("WRAP_FREE_CALLS_TOTAL=%lld\n", wrap_free_total);
  std::printf("MEASURED_WRAP_MALLOC_CALLS_DELTA=%lld\n", meas_wrap_malloc);
  std::printf("MEASURED_WRAP_MALLOC_BYTES_DELTA=%lld\n", meas_wrap_bytes);
  std::printf("MEASURED_WRAP_FREE_CALLS_DELTA=%lld\n", meas_wrap_free);
  std::printf("READ_CALLBACK_TOTAL=%lld\n", op.read_callback_total);
  std::printf("RESUME_TOTAL=%lld\n", op.resume_total);
  std::printf("DESTROY_TOTAL=%lld\n", op.destroy_total);
  std::printf("READ_CLEANUP_TOTAL=%lld\n", op.read_cleanup_total);
  std::printf("OPEN_CLEANUP_COUNT=%d\n", op.open_cleanup_count);
  std::printf("CLOSE_CLEANUP_COUNT=%d\n", op.close_cleanup_count);
  std::printf("OPEN_CLEANUP_OK=%d\n", op.open_cleanup_count == 1 ? 1 : 0);
  std::printf("CLOSE_CLEANUP_OK=%d\n", op.close_cleanup_count == 1 ? 1 : 0);
  std::printf("UV_RUN_RC=%d\n", run_rc);
  std::printf("LOOP_ALIVE_AFTER_RUN=%d\n", alive);
  std::printf("LOOP_CLOSE_RC=%d\n", close_rc);
  std::printf("LOOP_OK=%d\n", loop_ok ? 1 : 0);
  std::printf("READS_OK=%d\n", reads_ok ? 1 : 0);
  std::printf("DENOMINATOR_DEFINITION=successful_measured_reads_iterations_ge_warmup_same_process\n");
  std::printf("FRAME_METRIC_DEFINITION=wrapped_malloc_in_ramp_window_ptr_equals_handle_requested_size\n");
  return ok ? 0 : 1;
}
