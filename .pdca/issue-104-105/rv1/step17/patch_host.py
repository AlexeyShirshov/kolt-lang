#!/usr/bin/env python3
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/src/host.cpp"
t=open(p).read()
def rep(old,new):
    global t
    assert old in t, old[:100]
    t=t.replace(old,new,1)
# header
i=t.index("// Usage:")
j=t.index("#include <uv.h>")
hdr='''// Step 17 (#104) -- successor measurement host for the 8-cell matrix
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
'''
t=t[:i]+hdr+t[j:]
rep('''// Defined in the generated coroutine object (Step 16 O0/O2 variants).
extern "C" void *suspend_read(int32_t seed, void *op, void *buf);''',
'''// Defined in the generated coroutine object (Step 17 O0/O2 variants).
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
}''')
rep("  long long iteration = 0;  // current/next iteration index (0-based)",
    "  long long iteration = 0;  // current/next iteration index (0-based)\n  int mode_code = 0;        // 0 direct, 1 runtime-indirect\n  int target_code = 0;      // 0 small, 1 large")
rep("  int iter_resume_count = 0;",
    "  int iter_live_word_calls = 0;\n  int iter_live_checksum_calls = 0;\n  int iter_resume_count = 0;")
rep("  long long resume_total = 0;",
    "  long long live_word_total = 0;\n  long long live_checksum_total = 0;\n  long long resume_total = 0;")
# reset per iteration
rep("  op->iter_resume_count = 0;",
    "  op->iter_live_word_calls = 0;\n  op->iter_live_checksum_calls = 0;\n  op->iter_resume_count = 0;")
# iteration events: add mode/target tokens
rep('''std::printf("EVENT seq=%ld name=iteration_begin tid=%ld iteration=%lld phase=%s seed=%d op_ptr=%p buf_ptr=%p file=%d\\n",
                s, os_tid(), op->iteration,
                is_measured ? "measured" : "warmup", static_cast<int>(op->seed),
                static_cast<void *>(op), static_cast<void *>(op->buffer),
                op->file);''',
'''std::printf("EVENT seq=%ld name=iteration_begin tid=%ld iteration=%lld phase=%s seed=%d op_ptr=%p buf_ptr=%p file=%d entry_mode=%s selected_target=%s\\n",
                s, os_tid(), op->iteration,
                is_measured ? "measured" : "warmup", static_cast<int>(op->seed),
                static_cast<void *>(op), static_cast<void *>(op->buffer),
                op->file, op->mode_code == 1 ? "indirect" : "direct",
                op->target_code == 1 ? "large" : "small");''')
# entry call block
old_entry='''  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=suspend_read_call_begin tid=%ld iteration=%lld seed=%d op_ptr=%p buf_ptr=%p file=%d\\n",
                s, os_tid(), op->iteration, static_cast<int>(op->seed),
                static_cast<void *>(op), static_cast<void *>(op->buffer),
                op->file);
  }
  t_in_ramp = true;
  t_ramp_n = 0;
  void *h = suspend_read(op->seed, static_cast<void *>(op),
                         static_cast<void *>(op->buffer));
  t_in_ramp = false;'''
new_entry='''  TargetFn selected_fn = resolve_target(op->target_code);
  {
    const long s = ev(op);
    std::printf("EVENT seq=%ld name=suspend_read_call_begin tid=%ld iteration=%lld seed=%d op_ptr=%p buf_ptr=%p file=%d entry_mode=%s selected_target=%s selected_fn_ptr=%p direct_call=%d indirect_call=%d\\n",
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
  t_in_ramp = false;'''
rep(old_entry,new_entry)
rep('''std::printf("EVENT seq=%ld name=suspend_read_returned tid=%ld iteration=%lld handle_ptr=%p done=%d op_ptr=%p direct_call=1\\n",
                s, os_tid(), op->iteration, h, op->iter_done_before_resume,
                static_cast<void *>(op));''',
'''std::printf("EVENT seq=%ld name=suspend_read_returned tid=%ld iteration=%lld handle_ptr=%p done=%d op_ptr=%p direct_call=%d indirect_call=%d entry_mode=%s selected_target=%s\\n",
                s, os_tid(), op->iteration, h, op->iter_done_before_resume,
                static_cast<void *>(op), op->mode_code == 0 ? 1 : 0,
                op->mode_code == 1 ? 1 : 0,
                op->mode_code == 1 ? "indirect" : "direct",
                op->target_code == 1 ? "large" : "small");''')
# success condition: live checksum expectation depends on target
rep('''                  op->iter_read_cleanup_count == 1 &&''',
'''                  op->iter_read_cleanup_count == 1 &&
                  ((op->target_code == 1 && op->iter_live_checksum_calls == 1 &&
                    op->iter_live_word_calls == 8) ||
                   (op->target_code == 0 && op->iter_live_checksum_calls == 0 &&
                    op->iter_live_word_calls == 0)) &&''')
# iteration_complete event: add live tokens
rep('''std::printf("EVENT seq=%ld name=iteration_complete tid=%ld iteration=%lld phase=%s ok=%d successful=%d read_n=%lld copied_count=%d result_valid=%d resume_count=%d destroy_count=%d read_cleanup_count=%d frame_alloc_matched=%lld frame_alloc_size=%lld frame_free_matched=%lld tag_calls=%d count_calls=%d first_calls=%d store_calls=%d libuv_rc=%d\\n",''',
'''std::printf("EVENT seq=%ld name=iteration_complete tid=%ld iteration=%lld phase=%s ok=%d successful=%d read_n=%lld copied_count=%d result_valid=%d resume_count=%d destroy_count=%d read_cleanup_count=%d frame_alloc_matched=%lld frame_alloc_size=%lld frame_free_matched=%lld tag_calls=%d count_calls=%d first_calls=%d store_calls=%d libuv_rc=%d live_word_calls=%d live_checksum_calls=%d entry_mode=%s selected_target=%s\\n",''')
rep('''                op->iter_tag_calls, op->iter_count_calls, op->iter_first_calls,
                op->iter_store_calls, op->libuv_rc);''',
'''                op->iter_tag_calls, op->iter_count_calls, op->iter_first_calls,
                op->iter_store_calls, op->libuv_rc, op->iter_live_word_calls,
                op->iter_live_checksum_calls,
                op->mode_code == 1 ? "indirect" : "direct",
                op->target_code == 1 ? "large" : "small");''')
# adapter live word/checksum implementations before adapter_store_result_valid
rep('''extern "C" void adapter_store_result_valid(void *opv, bool valid) {''',
'''uint32_t live_word_value(int32_t seed, int32_t idx) {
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
  std::printf("EVENT seq=%ld name=adapter_live_word_call tid=%ld iteration=%lld idx=%d value=%d call_count=%d op_ptr=%p\\n",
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
  std::printf("EVENT seq=%ld name=adapter_live_checksum_call tid=%ld iteration=%lld value=%d call_count=%d op_ptr=%p\\n",
              s, os_tid(), op->iteration, static_cast<int32_t>(sum),
              op->iter_live_checksum_calls, static_cast<void *>(op));
  return static_cast<int32_t>(sum);
}

extern "C" void adapter_store_result_valid(void *opv, bool valid) {''')
# main argc and parsing
rep('''  if (argc != 5 || argv[1][0] == '\\0' || std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr,
                 "usage: host <known-input-path> <seed-decimal> <warmup> "
                 "<measured>\\n");
    return 2;
  }''',
'''  if (argc != 7 || argv[1][0] == '\\0' || std::strlen(argv[1]) > 4096) {
    std::fprintf(stderr,
                 "usage: host <known-input-path> <seed-decimal> <warmup> "
                 "<measured> <direct|indirect> <small|large>\\n");
    return 2;
  }''')
print("main argc ok")
open(p,"w").write(t)
print("patched stage1")
