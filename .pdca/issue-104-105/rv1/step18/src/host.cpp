// Step 18 (#104) -- suspend/resume timing host for the accepted
// 8-cell matrix (O0/O2 x direct/runtime-indirect x small/large).
// Successor measurement context to Step 17 (same generated targets
// and entry callers, same ABI) and to the Step 15 native test hook
// (publish after yield acknowledgement), but executed
// synchronously on the host main thread with NO file and NO libuv
// at all: adapter_submit_read is the hook branch only -- it returns
// 0 (source=HOOK, libuv_called=0) and never calls uv_fs_read, so
// no libuv worker pool is waited on. adapter_* functions are
// silent counters (no printf) so per-call logging cost is not
// inside the measured intervals; the only per-iteration output is
// one TIMING line printed AFTER both intervals and the separate
// destroy have completed (between iterations, outside intervals).
//
// Per iteration (one confirmed suspend/resume pair):
//   reset (outside) -> t0=now -> entry call -> t1=now
//   -> pending check + yield acknowledgement + hook publish
//      (inter-interval completion preparation, excluded)
//   -> t2=now -> adapter_resume_or_destroy(handle,false) -> t3=now
//   -> done check (outside) -> separate destroy call (outside pair,
//      its own duration reported as destroy_ns, not in pair_ns)
// entry_ns = t1-t0, resume_ns = t3-t2, pair_ns = entry_ns+resume_ns,
// gap_ns = t2-t1 (excluded wait/preparation, reported separately).
// The same frame must be resumed exactly once and validate true.
//
// Usage: host <seed-decimal> <warmup> <measured> <direct|indirect> <small|large>
#include <algorithm>
#include <chrono>
#include <climits>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <sys/syscall.h>
#include <unistd.h>
#include <vector>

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
[[gnu::noinline]] TargetFn resolve_target(int target_code) {
  return target_code == 1 ? &suspend_read_large : &suspend_read_small;
}
extern "C" bool adapter_coro_done(void *handle);
extern "C" void adapter_resume_or_destroy(void *handle, bool destroy);

inline int64_t now_ns() {
  return std::chrono::duration_cast<std::chrono::nanoseconds>(
             std::chrono::steady_clock::now().time_since_epoch())
      .count();
}

struct Op {
  int32_t seed = 0;
  long long warmup = 0;
  long long measured = 0;
  int mode_code = 0;    // 0 direct, 1 runtime-indirect
  int target_code = 0;  // 0 small, 1 large

  static constexpr std::size_t kBufSize = 64;
  char buffer[kBufSize]{};

  // Hook outcome slot (filled between intervals by publish).
  int32_t outcome_tag = 0;
  int32_t outcome_count = 0;
  int32_t outcome_error_rc = 0;
  uint8_t copied_first_byte = 0;
  char copied_bytes[kBufSize]{};
  int32_t copied_count = 0;
  bool yield_confirmed = false;
  bool hook_published = false;

  // Per-iteration silent adapter counters (reset each iteration).
  int submit_calls = 0;
  int submit_source = 0;  // 3 == HOOK
  bool libuv_called = false;
  int cleanup_calls = 0;
  int publish_rejected_calls = 0;
  int tag_calls = 0;
  int count_calls = 0;
  int first_calls = 0;
  int store_calls = 0;
  int live_word_calls = 0;
  int live_checksum_calls = 0;
  bool have_result_valid = false;
  bool result_valid = false;
  int resume_count = 0;
  int destroy_count = 0;
  int done_before_resume = -1;
  int done_after_resume = -1;

  // Cumulative totals.
  long long successful_warmup = 0;
  long long successful_measured = 0;
  long long iterations_completed = 0;
  long long submit_total = 0;
  long long hook_publish_total = 0;
  long long resume_total = 0;
  long long destroy_total = 0;
  long long live_word_total = 0;
  long long live_checksum_total = 0;
  long long confirmed_pairs_measured = 0;

  bool failed = false;
  std::string failure;
};

void reset_iteration(Op *op) {
  op->outcome_tag = 0;
  op->outcome_count = 0;
  op->outcome_error_rc = 0;
  op->copied_first_byte = 0;
  std::memset(op->copied_bytes, 0, sizeof(op->copied_bytes));
  op->copied_count = 0;
  op->yield_confirmed = false;
  op->hook_published = false;
  op->submit_calls = 0;
  op->submit_source = 0;
  op->libuv_called = false;
  op->cleanup_calls = 0;
  op->publish_rejected_calls = 0;
  op->tag_calls = 0;
  op->count_calls = 0;
  op->first_calls = 0;
  op->store_calls = 0;
  op->live_word_calls = 0;
  op->live_checksum_calls = 0;
  op->have_result_valid = false;
  op->result_valid = false;
  op->resume_count = 0;
  op->destroy_count = 0;
  op->done_before_resume = -1;
  op->done_after_resume = -1;
  std::memset(op->buffer, 0, sizeof(op->buffer));
}

// Completion preparation: called AFTER the suspended return has
// been acknowledged (yield_confirmed). Writes the single hook
// outcome into the operation record; lives between intervals.
void publish_hook_outcome(Op *op) {
  static constexpr char kHookPayload[] = "hook-step18-ok\n";
  static constexpr std::size_t kLen = sizeof(kHookPayload) - 1;  // 15
  op->hook_published = true;
  op->outcome_tag = 1;
  op->outcome_count = static_cast<int32_t>(kLen);
  op->copied_first_byte = static_cast<uint8_t>(kHookPayload[0]);  // 'h'
  op->outcome_error_rc = 0;
  std::memcpy(op->copied_bytes, kHookPayload, kLen);
  op->copied_count = static_cast<int32_t>(kLen);
  ++op->hook_publish_total;
}

}  // namespace

// ---- adapter_* operations referenced by the generated object ----
// All silent (counter/arithmetic only, no I/O, no libuv calls).
extern "C" int32_t adapter_submit_read(void *opv, void * /*bufv*/) {
  Op *op = static_cast<Op *>(opv);
  ++op->submit_calls;
  ++op->submit_total;
  op->submit_source = 3;  // HOOK
  op->libuv_called = false;
  return 0;  // hook acceptance: generated ramp suspends pending
}

extern "C" void adapter_cleanup_request_once(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->cleanup_calls;
}

extern "C" void adapter_publish_submit_rejected(void *opv, int32_t rc) {
  Op *op = static_cast<Op *>(opv);
  (void)rc;
  ++op->publish_rejected_calls;
}

extern "C" int32_t adapter_outcome_tag(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->tag_calls;
  return op->outcome_tag;
}

extern "C" int32_t adapter_outcome_count(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->count_calls;
  return op->outcome_count;
}

extern "C" uint8_t adapter_copied_first_byte(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->first_calls;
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
  ++op->live_word_calls;
  ++op->live_word_total;
  return static_cast<int32_t>(live_word_value(op->seed, idx));
}

extern "C" int32_t adapter_live_checksum(void *opv) {
  Op *op = static_cast<Op *>(opv);
  ++op->live_checksum_calls;
  ++op->live_checksum_total;
  uint32_t sum = 0;
  for (int i = 0; i < 8; ++i) {
    const uint32_t acc =
        live_word_value(op->seed, i) + static_cast<uint32_t>(op->seed);
    sum += acc * static_cast<uint32_t>(2 * i + 1);
  }
  return static_cast<int32_t>(sum);
}

extern "C" void adapter_store_result_valid(void *opv, bool valid) {
  Op *op = static_cast<Op *>(opv);
  ++op->store_calls;
  op->have_result_valid = true;
  op->result_valid = valid;
}

int main(int argc, char **argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);
  if (argc != 6) {
    std::fprintf(stderr,
                 "usage: host <seed-decimal> <warmup> <measured> "
                 "<direct|indirect> <small|large>\n");
    return 2;
  }
  char *end = nullptr;
  const long seed_long = std::strtol(argv[1], &end, 10);
  if (end == argv[1] || *end != '\0' || seed_long < INT32_MIN ||
      seed_long > INT32_MAX) {
    std::fprintf(stderr, "usage: bad seed\n");
    return 2;
  }
  const long warm_long = std::strtol(argv[2], &end, 10);
  if (end == argv[2] || *end != '\0' || warm_long < 1 || warm_long > 100000) {
    std::fprintf(stderr, "usage: bad warmup\n");
    return 2;
  }
  const long meas_long = std::strtol(argv[3], &end, 10);
  if (end == argv[3] || *end != '\0' || meas_long < 1 || meas_long > 100000) {
    std::fprintf(stderr, "usage: bad measured\n");
    return 2;
  }
  int mode_code;
  if (std::strcmp(argv[4], "direct") == 0) mode_code = 0;
  else if (std::strcmp(argv[4], "indirect") == 0) mode_code = 1;
  else { std::fprintf(stderr, "usage: mode must be direct|indirect\n"); return 2; }
  int target_code;
  if (std::strcmp(argv[5], "small") == 0) target_code = 0;
  else if (std::strcmp(argv[5], "large") == 0) target_code = 1;
  else { std::fprintf(stderr, "usage: target must be small|large\n"); return 2; }

  Op op;
  op.mode_code = mode_code;
  op.target_code = target_code;
  op.seed = static_cast<int32_t>(seed_long);
  op.warmup = warm_long;
  op.measured = meas_long;

  // Timer calibration (before iterations, outside all intervals):
  // back-to-back steady_clock::now() deltas in this process.
  {
    constexpr int kCalib = 10000;
    std::vector<int64_t> deltas;
    deltas.reserve(kCalib);
    int64_t prev = now_ns();
    long long zero_count = 0;
    for (int i = 0; i < kCalib; ++i) {
      const int64_t cur = now_ns();
      const int64_t d = cur - prev;
      if (d == 0) ++zero_count;
      deltas.push_back(d);
      prev = cur;
    }
    std::sort(deltas.begin(), deltas.end());
    const int64_t cmin = deltas.front();
    const int64_t cmed = deltas[deltas.size() / 2];
    const int64_t cp90 = deltas[(deltas.size() * 9) / 10];
    const int64_t cmax = deltas.back();
    std::printf("CALIB n=%d min_ns=%lld median_ns=%lld p90_ns=%lld max_ns=%lld zero_count=%lld tid=%ld\n",
                kCalib, static_cast<long long>(cmin),
                static_cast<long long>(cmed), static_cast<long long>(cp90),
                static_cast<long long>(cmax), zero_count, os_tid());
  }

  // Runtime selection happens once, BEFORE every interval.
  TargetFn selected_fn = resolve_target(op.target_code);
  void *target_ptr = op.target_code == 1
                         ? reinterpret_cast<void *>(&suspend_read_large)
                         : reinterpret_cast<void *>(&suspend_read_small);
  std::printf("HOST_START tid=%ld seed=%d warmup=%lld measured=%lld buffer_ptr=%p op_ptr=%p entry_mode=%s selected_target=%s selected_fn_ptr=%p target_ptr=%p suspend_read_small_ptr=%p suspend_read_large_ptr=%p call_entry_direct_small_ptr=%p call_entry_direct_large_ptr=%p call_entry_indirect_ptr=%p adapter_coro_done_ptr=%p adapter_resume_or_destroy_ptr=%p clock=steady_clock submit_path=HOOK_NO_LIBUV no_file=1\n",
              os_tid(), static_cast<int>(op.seed), op.warmup, op.measured,
              static_cast<void *>(op.buffer), static_cast<void *>(&op),
              op.mode_code == 1 ? "indirect" : "direct",
              op.target_code == 1 ? "large" : "small",
              reinterpret_cast<void *>(selected_fn), target_ptr,
              reinterpret_cast<void *>(&suspend_read_small),
              reinterpret_cast<void *>(&suspend_read_large),
              reinterpret_cast<void *>(&call_entry_direct_small),
              reinterpret_cast<void *>(&call_entry_direct_large),
              reinterpret_cast<void *>(&call_entry_indirect),
              reinterpret_cast<void *>(&adapter_coro_done),
              reinterpret_cast<void *>(&adapter_resume_or_destroy));

  int64_t sum_entry_meas = 0, sum_resume_meas = 0, sum_pair_meas = 0;
  int64_t sum_gap_meas = 0, sum_destroy_meas = 0;
  const long long total_iters = op.warmup + op.measured;

  for (long long iter = 0; iter < total_iters; ++iter) {
    const bool is_measured = iter >= op.warmup;
    reset_iteration(&op);

    const int64_t t0 = now_ns();
    void *h = nullptr;
    if (op.mode_code == 1) {
      h = call_entry_indirect(selected_fn, op.seed, static_cast<void *>(&op),
                              static_cast<void *>(op.buffer));
    } else if (op.target_code == 1) {
      h = call_entry_direct_large(op.seed, static_cast<void *>(&op),
                                  static_cast<void *>(op.buffer));
    } else {
      h = call_entry_direct_small(op.seed, static_cast<void *>(&op),
                                  static_cast<void *>(op.buffer));
    }
    const int64_t t1 = now_ns();
    const int64_t entry_ns = t1 - t0;

    // Acknowledgement of the suspended return (excluded interval):
    // pending check, then yield confirmed, then hook publish.
    op.done_before_resume =
        (h != nullptr && adapter_coro_done(h)) ? 1 : 0;
    const bool pending = (h != nullptr && op.done_before_resume == 0);
    op.yield_confirmed = pending;
    if (pending) publish_hook_outcome(&op);

    // Resume claim is recorded before t2 (prep, outside interval);
    // the first resume execution is what the interval measures.
    if (pending && op.hook_published) ++op.resume_count;
    const int64_t t2 = now_ns();
    if (pending && op.hook_published) {
      adapter_resume_or_destroy(h, false);
    }
    const int64_t t3 = now_ns();
    const int64_t resume_ns = t3 - t2;
    op.done_after_resume =
        (h != nullptr && adapter_coro_done(h)) ? 1 : 0;

    // Separate destroy (outside pair; duration reported separately).
    int64_t destroy_ns = 0;
    if (h != nullptr) {
      ++op.destroy_count;
      const int64_t td0 = now_ns();
      adapter_resume_or_destroy(h, true);
      const int64_t td1 = now_ns();
      destroy_ns = td1 - td0;
    }

    ++op.resume_total;
    ++op.destroy_total;
    ++op.iterations_completed;

    const bool ok = pending && op.yield_confirmed && op.hook_published &&
                    op.done_after_resume == 1 && op.have_result_valid &&
                    op.result_valid && op.tag_calls == 1 &&
                    op.count_calls == 1 && op.first_calls == 1 &&
                    op.store_calls == 1 && op.submit_calls == 1 &&
                    op.submit_source == 3 && !op.libuv_called &&
                    op.cleanup_calls == 0 &&
                    op.publish_rejected_calls == 0 &&
                    op.resume_count == 1 && op.destroy_count == 1 &&
                    entry_ns >= 0 && resume_ns >= 0 &&
                    ((op.target_code == 1 && op.live_word_calls == 8 &&
                      op.live_checksum_calls == 1) ||
                     (op.target_code == 0 && op.live_word_calls == 0 &&
                      op.live_checksum_calls == 0));
    if (ok) {
      if (is_measured) {
        ++op.successful_measured;
        ++op.confirmed_pairs_measured;
        sum_entry_meas += entry_ns;
        sum_resume_meas += resume_ns;
        sum_pair_meas += entry_ns + resume_ns;
        sum_gap_meas += (t2 - t1);
        sum_destroy_meas += destroy_ns;
      } else {
        ++op.successful_warmup;
      }
    } else if (!op.failed) {
      op.failed = true;
      op.failure = "iteration did not meet confirmed-pair conditions";
    }

    std::printf("TIMING iteration=%lld phase=%s entry_ns=%lld resume_ns=%lld pair_ns=%lld gap_ns=%lld destroy_ns=%lld ok=%d handle_ptr=%p selected_fn_ptr=%p done_before=%d done_after=%d result_valid=%d resume_count=%d destroy_count=%d submit_source=%d live_word_calls=%d live_checksum_calls=%d\n",
                iter, is_measured ? "measured" : "warmup",
                static_cast<long long>(entry_ns),
                static_cast<long long>(resume_ns),
                static_cast<long long>(entry_ns + resume_ns),
                static_cast<long long>(t2 - t1),
                static_cast<long long>(destroy_ns), ok ? 1 : 0, h,
                reinterpret_cast<void *>(selected_fn), op.done_before_resume,
                op.done_after_resume,
                (op.have_result_valid && op.result_valid) ? 1 : 0,
                op.resume_count, op.destroy_count, op.submit_source,
                op.live_word_calls, op.live_checksum_calls);
    if (!ok) break;
  }

  const bool ok = !op.failed &&
                  op.successful_warmup == op.warmup &&
                  op.successful_measured == op.measured &&
                  op.confirmed_pairs_measured == op.measured &&
                  op.iterations_completed == total_iters;
  std::printf("MODE=timing_generated_coroutine_hook_pairs\n");
  std::printf("ENTRY_MODE=%s\n", op.mode_code == 1 ? "indirect" : "direct");
  std::printf("SELECTED_TARGET=%s\n", op.target_code == 1 ? "large" : "small");
  std::printf("RESULT=%s\n", ok ? "OK" : "FAIL_HOOK_TIMING_PAIRS");
  std::printf("FAILURE=%s\n", op.failure.c_str());
  std::printf("SEED=%d\n", static_cast<int>(op.seed));
  std::printf("WARMUP_REQUESTED=%lld\n", op.warmup);
  std::printf("MEASURED_REQUESTED=%lld\n", op.measured);
  std::printf("ITERATIONS_COMPLETED=%lld\n", op.iterations_completed);
  std::printf("SUCCESSFUL_WARMUP=%lld\n", op.successful_warmup);
  std::printf("SUCCESSFUL_MEASURED=%lld\n", op.successful_measured);
  std::printf("CONFIRMED_PAIRS_MEASURED=%lld\n", op.confirmed_pairs_measured);
  std::printf("HOOK_SUBMIT_TOTAL=%lld\n", op.submit_total);
  std::printf("HOOK_PUBLISH_TOTAL=%lld\n", op.hook_publish_total);
  std::printf("LIBUV_CALLED_TOTAL=0\n");
  std::printf("READ_CALLBACK_TOTAL=0\n");
  std::printf("RESUME_TOTAL=%lld\n", op.resume_total);
  std::printf("DESTROY_TOTAL=%lld\n", op.destroy_total);
  std::printf("LIVE_WORD_TOTAL=%lld\n", op.live_word_total);
  std::printf("LIVE_CHECKSUM_TOTAL=%lld\n", op.live_checksum_total);
  std::printf("SUM_ENTRY_NS_MEASURED=%lld\n", static_cast<long long>(sum_entry_meas));
  std::printf("SUM_RESUME_NS_MEASURED=%lld\n", static_cast<long long>(sum_resume_meas));
  std::printf("SUM_PAIR_NS_MEASURED=%lld\n", static_cast<long long>(sum_pair_meas));
  std::printf("SUM_GAP_NS_MEASURED=%lld\n", static_cast<long long>(sum_gap_meas));
  std::printf("SUM_DESTROY_NS_MEASURED=%lld\n", static_cast<long long>(sum_destroy_meas));
  std::printf("DENOMINATOR_DEFINITION=confirmed_measured_pairs_pending_yield_resumed_once_result_valid_same_frame\n");
  std::printf("ENTRY_INTERVAL=t0_before_entry_call_to_t1_immediately_after_entry_return\n");
  std::printf("RESUME_INTERVAL=t2_before_resume_call_to_t3_immediately_after_resume_return\n");
  std::printf("INTERVAL_EXCLUSIONS=resolve_and_reset_before_t0_ack_publish_done_checks_between_t1_t2_separate_destroy_after_t3_printf_between_iterations\n");
  return ok ? 0 : 1;
}
