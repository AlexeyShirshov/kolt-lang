// Step 19 (#104) -- native-stack host for the accepted 8-cell matrix
// (O0/O2 x direct/runtime-indirect x small/large).
// Successor measurement context to Step 18 host (same generated
// targets/entry callers, same ABI, same synchronous hook completion
// after yield acknowledgement, NO file and NO libuv: adapter_submit_read
// returns 0 source=HOOK and never calls uv_fs_read), with stack probes.
//
// Dynamic method (DO-owned): a same-thread RSP sampler. Immediately
// before each phase call statement in main, the host records
// baseline_sp = RSP and activates g_probe.phase (1=entry, 2=resume,
// 3=destroy); iter_max[phase] is reset. Named host functions that the
// generated code calls on the covered path (malloc/free wrappers via
// --wrap, and the silent adapter_* functions) call probe_sample(point)
// as their first statement: it reads RSP (after that function's
// compiled prologue in THIS executable), and when a phase is active
// records depth = baseline_sp - RSP (bytes, stack grows down) into
// iter_max / total_max / point_max and counts the point. The flag is
// cleared immediately after the phase call returns, so compilation,
// startup, reset/resolve, done-checks, acknowledgement/publish
// between phases, printf between iterations and other threads'
// stacks are outside every phase window. Peaks of the three phases
// are recorded separately and never summed. A sampled depth is the
// depth at that instrumentation point in this executable (including
// the sampled function's own prologue frame as built here); it is
// not a proven worst case and does not include uninstrumented
// downstream segments (notably inside libc malloc/free beyond the
// wrapper entry), which are reported as unknown, never as zero.
//
// Host is built with -mno-red-zone (in addition to the Step 18
// g++ -std=c++20 -O2 -Wall -Wextra -Werror form) so host functions
// allocate any locals by moving RSP instead of using below-RSP
// red-zone bytes that an RSP sampler could not see; the generated
// object is unchanged and its functions are scanned separately for
// below-RSP access in the static analysis.
//
// Usage: host <seed-decimal> <warmup> <measured> <direct|indirect> <small|large>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <sys/syscall.h>
#include <unistd.h>

namespace {

// ---- stack probe (globals in BSS; touched only by the sampler) ----
enum ProbePoint {
  POINT_MALLOC_WRAP = 0,
  POINT_FREE_WRAP = 1,
  POINT_SUBMIT = 2,
  POINT_LIVE_WORD = 3,
  POINT_LIVE_CHECKSUM = 4,
  POINT_TAG = 5,
  POINT_COUNT = 6,
  POINT_FIRST = 7,
  POINT_STORE = 8,
  POINT_CLEANUP_ONCE = 9,
  POINT_PUBLISH_REJECTED = 10,
  POINT_COUNT_ALL = 11
};

struct Probe {
  uint64_t baseline_sp = 0;
  uint32_t phase = 0;  // 0 none, 1 entry, 2 resume, 3 destroy
  uint64_t iter_max[4] = {};
  uint64_t total_max[4] = {};
  uint64_t samples[4] = {};
  uint64_t point_count[POINT_COUNT_ALL] = {};
  uint64_t point_max[POINT_COUNT_ALL] = {};
};
Probe g_probe;

inline uint64_t read_rsp() {
  uint64_t sp = 0;
  __asm__ volatile("mov %%rsp,%0" : "=r"(sp));
  return sp;
}

// First statement of every sampled host function. Inline asm reads
// RSP after this function's compiled prologue; no calls, no allocation.
__attribute__((always_inline)) inline void probe_sample(int point) {
  const uint64_t sp = read_rsp();
  const uint32_t phase = g_probe.phase;
  if (phase == 0 || phase > 3) return;
  const uint64_t base = g_probe.baseline_sp;
  const uint64_t depth = (sp < base) ? (base - sp) : 0;
  ++g_probe.point_count[point];
  ++g_probe.samples[phase];
  if (depth > g_probe.iter_max[phase]) g_probe.iter_max[phase] = depth;
  if (depth > g_probe.total_max[phase]) g_probe.total_max[phase] = depth;
  if (depth > g_probe.point_max[point]) g_probe.point_max[point] = depth;
}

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

struct Op {
  int32_t seed = 0;
  long long warmup = 0;
  long long measured = 0;
  int mode_code = 0;    // 0 direct, 1 runtime-indirect
  int target_code = 0;  // 0 small, 1 large

  static constexpr std::size_t kBufSize = 64;
  char buffer[kBufSize]{};

  // Hook outcome slot (filled between phases by publish).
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
// outcome into the operation record; lives between phases.
void publish_hook_outcome(Op *op) {
  static constexpr char kHookPayload[] = "hook-step19-ok\n";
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

// ---- malloc/free wrappers (--wrap): sample, then real allocation ----
extern "C" void *__real_malloc(std::size_t size);
extern "C" void __real_free(void *ptr);

extern "C" void *__wrap_malloc(std::size_t size) {
  probe_sample(POINT_MALLOC_WRAP);
  return __real_malloc(size);
}

extern "C" void __wrap_free(void *ptr) {
  probe_sample(POINT_FREE_WRAP);
  __real_free(ptr);
}

// ---- adapter_* operations referenced by the generated object ----
// All silent (counter/arithmetic only, no I/O, no libuv calls); each
// samples the stack as its first statement.
extern "C" int32_t adapter_submit_read(void *opv, void * /*bufv*/) {
  probe_sample(POINT_SUBMIT);
  Op *op = static_cast<Op *>(opv);
  ++op->submit_calls;
  ++op->submit_total;
  op->submit_source = 3;  // HOOK
  op->libuv_called = false;
  return 0;  // hook acceptance: generated ramp suspends pending
}

extern "C" void adapter_cleanup_request_once(void *opv) {
  probe_sample(POINT_CLEANUP_ONCE);
  Op *op = static_cast<Op *>(opv);
  ++op->cleanup_calls;
}

extern "C" void adapter_publish_submit_rejected(void *opv, int32_t rc) {
  probe_sample(POINT_PUBLISH_REJECTED);
  Op *op = static_cast<Op *>(opv);
  (void)rc;
  ++op->publish_rejected_calls;
}

extern "C" int32_t adapter_outcome_tag(void *opv) {
  probe_sample(POINT_TAG);
  Op *op = static_cast<Op *>(opv);
  ++op->tag_calls;
  return op->outcome_tag;
}

extern "C" int32_t adapter_outcome_count(void *opv) {
  probe_sample(POINT_COUNT);
  Op *op = static_cast<Op *>(opv);
  ++op->count_calls;
  return op->outcome_count;
}

extern "C" uint8_t adapter_copied_first_byte(void *opv) {
  probe_sample(POINT_FIRST);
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
  probe_sample(POINT_LIVE_WORD);
  Op *op = static_cast<Op *>(opv);
  ++op->live_word_calls;
  ++op->live_word_total;
  return static_cast<int32_t>(live_word_value(op->seed, idx));
}

extern "C" int32_t adapter_live_checksum(void *opv) {
  probe_sample(POINT_LIVE_CHECKSUM);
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
  probe_sample(POINT_STORE);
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

  // Runtime selection happens once, BEFORE every phase window.
  TargetFn selected_fn = resolve_target(op.target_code);
  void *target_ptr = op.target_code == 1
                         ? reinterpret_cast<void *>(&suspend_read_large)
                         : reinterpret_cast<void *>(&suspend_read_small);
  std::printf("HOST_START tid=%ld seed=%d warmup=%lld measured=%lld buffer_ptr=%p op_ptr=%p entry_mode=%s selected_target=%s selected_fn_ptr=%p target_ptr=%p suspend_read_small_ptr=%p suspend_read_large_ptr=%p call_entry_direct_small_ptr=%p call_entry_direct_large_ptr=%p call_entry_indirect_ptr=%p adapter_coro_done_ptr=%p adapter_resume_or_destroy_ptr=%p submit_path=HOOK_NO_LIBUV no_file=1 probe=FIXED_POINTS_RSP_SAMPLER host_no_red_zone=1\n",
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

  const long long total_iters = op.warmup + op.measured;

  for (long long iter = 0; iter < total_iters; ++iter) {
    const bool is_measured = iter >= op.warmup;
    reset_iteration(&op);
    uint64_t points_before[POINT_COUNT_ALL];
    for (int i = 0; i < POINT_COUNT_ALL; ++i) points_before[i] = g_probe.point_count[i];

    // --- entry phase window ---
    const uint64_t entry_baseline_sp = read_rsp();
    g_probe.baseline_sp = entry_baseline_sp;
    g_probe.iter_max[1] = 0;
    g_probe.phase = 1;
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
    g_probe.phase = 0;
    const uint64_t entry_depth = g_probe.iter_max[1];

    // Acknowledgement of the suspended return (outside all windows):
    // pending check, then yield confirmed, then hook publish.
    op.done_before_resume =
        (h != nullptr && adapter_coro_done(h)) ? 1 : 0;
    const bool pending = (h != nullptr && op.done_before_resume == 0);
    op.yield_confirmed = pending;
    if (pending) publish_hook_outcome(&op);
    if (pending && op.hook_published) ++op.resume_count;

    // --- resume phase window ---
    const uint64_t resume_baseline_sp = read_rsp();
    g_probe.baseline_sp = resume_baseline_sp;
    g_probe.iter_max[2] = 0;
    g_probe.phase = 2;
    if (pending && op.hook_published) {
      adapter_resume_or_destroy(h, false);
    }
    g_probe.phase = 0;
    const uint64_t resume_depth = g_probe.iter_max[2];
    op.done_after_resume =
        (h != nullptr && adapter_coro_done(h)) ? 1 : 0;

    // --- destroy phase window (separate call, reported separately) ---
    uint64_t destroy_baseline_sp = read_rsp();
    uint64_t destroy_depth = 0;
    if (h != nullptr) {
      ++op.destroy_count;
      destroy_baseline_sp = read_rsp();
      g_probe.baseline_sp = destroy_baseline_sp;
      g_probe.iter_max[3] = 0;
      g_probe.phase = 3;
      adapter_resume_or_destroy(h, true);
      g_probe.phase = 0;
      destroy_depth = g_probe.iter_max[3];
    }

    uint64_t point_delta[POINT_COUNT_ALL];
    for (int i = 0; i < POINT_COUNT_ALL; ++i) {
      point_delta[i] = g_probe.point_count[i] - points_before[i];
    }

    ++op.resume_total;
    ++op.destroy_total;
    ++op.iterations_completed;

    const bool points_ok =
        point_delta[POINT_MALLOC_WRAP] == 1 &&
        point_delta[POINT_FREE_WRAP] == 1 &&
        point_delta[POINT_SUBMIT] == 1 &&
        point_delta[POINT_TAG] == 1 &&
        point_delta[POINT_COUNT] == 1 &&
        point_delta[POINT_FIRST] == 1 &&
        point_delta[POINT_STORE] == 1 &&
        point_delta[POINT_CLEANUP_ONCE] == 0 &&
        point_delta[POINT_PUBLISH_REJECTED] == 0 &&
        ((op.target_code == 1 &&
          point_delta[POINT_LIVE_WORD] == 8 &&
          point_delta[POINT_LIVE_CHECKSUM] == 1) ||
         (op.target_code == 0 &&
          point_delta[POINT_LIVE_WORD] == 0 &&
          point_delta[POINT_LIVE_CHECKSUM] == 0));
    const bool ok = pending && op.yield_confirmed && op.hook_published &&
                    op.done_after_resume == 1 && op.have_result_valid &&
                    op.result_valid && op.tag_calls == 1 &&
                    op.count_calls == 1 && op.first_calls == 1 &&
                    op.store_calls == 1 && op.submit_calls == 1 &&
                    op.submit_source == 3 && !op.libuv_called &&
                    op.cleanup_calls == 0 &&
                    op.publish_rejected_calls == 0 &&
                    op.resume_count == 1 && op.destroy_count == 1 &&
                    entry_depth > 0 && resume_depth > 0 && destroy_depth > 0 &&
                    points_ok &&
                    ((op.target_code == 1 && op.live_word_calls == 8 &&
                      op.live_checksum_calls == 1) ||
                     (op.target_code == 0 && op.live_word_calls == 0 &&
                      op.live_checksum_calls == 0));
    if (ok) {
      if (is_measured) {
        ++op.successful_measured;
        ++op.confirmed_pairs_measured;
      } else {
        ++op.successful_warmup;
      }
    } else if (!op.failed) {
      op.failed = true;
      op.failure = "iteration did not meet confirmed-pair/stack conditions";
    }

    std::printf("STACK iteration=%lld phase=%s entry_depth=%lld resume_depth=%lld destroy_depth=%lld entry_baseline_sp=%p resume_baseline_sp=%p destroy_baseline_sp=%p entry_min_sample_sp=%p resume_min_sample_sp=%p destroy_min_sample_sp=%p ok=%d handle_ptr=%p selected_fn_ptr=%p done_before=%d done_after=%d result_valid=%d resume_count=%d destroy_count=%d submit_source=%d live_word_calls=%d live_checksum_calls=%d points_ok=%d\n",
                iter, is_measured ? "measured" : "warmup",
                static_cast<long long>(entry_depth),
                static_cast<long long>(resume_depth),
                static_cast<long long>(destroy_depth),
                reinterpret_cast<void *>(entry_baseline_sp),
                reinterpret_cast<void *>(resume_baseline_sp),
                reinterpret_cast<void *>(destroy_baseline_sp),
                reinterpret_cast<void *>(entry_baseline_sp - entry_depth),
                reinterpret_cast<void *>(resume_baseline_sp - resume_depth),
                reinterpret_cast<void *>(destroy_baseline_sp - destroy_depth),
                ok ? 1 : 0, h,
                reinterpret_cast<void *>(selected_fn), op.done_before_resume,
                op.done_after_resume,
                (op.have_result_valid && op.result_valid) ? 1 : 0,
                op.resume_count, op.destroy_count, op.submit_source,
                op.live_word_calls, op.live_checksum_calls,
                points_ok ? 1 : 0);
    if (!ok) break;
  }

  const bool ok = !op.failed &&
                  op.successful_warmup == op.warmup &&
                  op.successful_measured == op.measured &&
                  op.confirmed_pairs_measured == op.measured &&
                  op.iterations_completed == total_iters;
  std::printf("MODE=stack_generated_coroutine_hook_pairs\n");
  std::printf("ENTRY_MODE=%s\n", op.mode_code == 1 ? "indirect" : "direct");
  std::printf("SELECTED_TARGET=%s\n", op.target_code == 1 ? "large" : "small");
  std::printf("RESULT=%s\n", ok ? "OK" : "FAIL_HOOK_STACK_PAIRS");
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
  std::printf("TOTAL_MAX_ENTRY_DEPTH=%lld\n", static_cast<long long>(g_probe.total_max[1]));
  std::printf("TOTAL_MAX_RESUME_DEPTH=%lld\n", static_cast<long long>(g_probe.total_max[2]));
  std::printf("TOTAL_MAX_DESTROY_DEPTH=%lld\n", static_cast<long long>(g_probe.total_max[3]));
  std::printf("SAMPLES_ENTRY=%lld\n", static_cast<long long>(g_probe.samples[1]));
  std::printf("SAMPLES_RESUME=%lld\n", static_cast<long long>(g_probe.samples[2]));
  std::printf("SAMPLES_DESTROY=%lld\n", static_cast<long long>(g_probe.samples[3]));
  std::printf("POINT_COUNT_MALLOC_WRAP=%lld\n", static_cast<long long>(g_probe.point_count[POINT_MALLOC_WRAP]));
  std::printf("POINT_COUNT_FREE_WRAP=%lld\n", static_cast<long long>(g_probe.point_count[POINT_FREE_WRAP]));
  std::printf("POINT_COUNT_SUBMIT=%lld\n", static_cast<long long>(g_probe.point_count[POINT_SUBMIT]));
  std::printf("POINT_COUNT_LIVE_WORD=%lld\n", static_cast<long long>(g_probe.point_count[POINT_LIVE_WORD]));
  std::printf("POINT_COUNT_LIVE_CHECKSUM=%lld\n", static_cast<long long>(g_probe.point_count[POINT_LIVE_CHECKSUM]));
  std::printf("POINT_COUNT_TAG=%lld\n", static_cast<long long>(g_probe.point_count[POINT_TAG]));
  std::printf("POINT_COUNT_COUNT=%lld\n", static_cast<long long>(g_probe.point_count[POINT_COUNT]));
  std::printf("POINT_COUNT_FIRST=%lld\n", static_cast<long long>(g_probe.point_count[POINT_FIRST]));
  std::printf("POINT_COUNT_STORE=%lld\n", static_cast<long long>(g_probe.point_count[POINT_STORE]));
  std::printf("POINT_COUNT_CLEANUP_ONCE=%lld\n", static_cast<long long>(g_probe.point_count[POINT_CLEANUP_ONCE]));
  std::printf("POINT_COUNT_PUBLISH_REJECTED=%lld\n", static_cast<long long>(g_probe.point_count[POINT_PUBLISH_REJECTED]));
  std::printf("POINT_MAX_DEPTH_MALLOC_WRAP=%lld\n", static_cast<long long>(g_probe.point_max[POINT_MALLOC_WRAP]));
  std::printf("POINT_MAX_DEPTH_FREE_WRAP=%lld\n", static_cast<long long>(g_probe.point_max[POINT_FREE_WRAP]));
  std::printf("POINT_MAX_DEPTH_SUBMIT=%lld\n", static_cast<long long>(g_probe.point_max[POINT_SUBMIT]));
  std::printf("POINT_MAX_DEPTH_LIVE_WORD=%lld\n", static_cast<long long>(g_probe.point_max[POINT_LIVE_WORD]));
  std::printf("POINT_MAX_DEPTH_LIVE_CHECKSUM=%lld\n", static_cast<long long>(g_probe.point_max[POINT_LIVE_CHECKSUM]));
  std::printf("POINT_MAX_DEPTH_TAG=%lld\n", static_cast<long long>(g_probe.point_max[POINT_TAG]));
  std::printf("POINT_MAX_DEPTH_COUNT=%lld\n", static_cast<long long>(g_probe.point_max[POINT_COUNT]));
  std::printf("POINT_MAX_DEPTH_FIRST=%lld\n", static_cast<long long>(g_probe.point_max[POINT_FIRST]));
  std::printf("POINT_MAX_DEPTH_STORE=%lld\n", static_cast<long long>(g_probe.point_max[POINT_STORE]));
  std::printf("POINT_MAX_DEPTH_CLEANUP_ONCE=%lld\n", static_cast<long long>(g_probe.point_max[POINT_CLEANUP_ONCE]));
  std::printf("POINT_MAX_DEPTH_PUBLISH_REJECTED=%lld\n", static_cast<long long>(g_probe.point_max[POINT_PUBLISH_REJECTED]));
  std::printf("DENOMINATOR_DEFINITION=confirmed_measured_pairs_pending_yield_resumed_once_result_valid_same_frame_destroyed_once\n");
  std::printf("ENTRY_BASELINE=RSP_immediately_before_host_entry_call_statement_in_main_same_thread\n");
  std::printf("RESUME_BASELINE=RSP_immediately_before_adapter_resume_or_destroy_false_call_statement_in_main_same_thread\n");
  std::printf("DESTROY_BASELINE=RSP_immediately_before_adapter_resume_or_destroy_true_call_statement_in_main_same_thread\n");
  std::printf("DEPTH_DEFINITION=max_over_active_phase_samples_of_baseline_sp_minus_sample_rsp_after_sampled_function_prologue_bytes_never_summed_across_phases\n");
  std::printf("PHASE_WINDOW_EXCLUSIONS=reset_resolve_done_checks_ack_publish_printf_between_iterations_compile_startup_other_threads\n");
  return ok ? 0 : 1;
}
