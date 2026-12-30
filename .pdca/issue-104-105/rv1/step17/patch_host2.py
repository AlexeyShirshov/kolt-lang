#!/usr/bin/env python3
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/src/host.cpp"
t=open(p).read()
def rep(old,new):
    global t
    assert old in t, old[:120]
    t=t.replace(old,new,1)
rep('''  const char *path = argv[1];

  Op op;''',
'''  const char *path = argv[1];
  int mode_code;
  if (std::strcmp(argv[5], "direct") == 0) mode_code = 0;
  else if (std::strcmp(argv[5], "indirect") == 0) mode_code = 1;
  else { std::fprintf(stderr, "usage: mode must be direct|indirect\\n"); return 2; }
  int target_code;
  if (std::strcmp(argv[6], "small") == 0) target_code = 0;
  else if (std::strcmp(argv[6], "large") == 0) target_code = 1;
  else { std::fprintf(stderr, "usage: target must be small|large\\n"); return 2; }

  Op op;
  op.mode_code = mode_code;
  op.target_code = target_code;''')
rep('''  std::printf("HOST_START loop_owner_tid=%ld libuv_version=%s seed=%d warmup=%lld measured=%lld buffer_ptr=%p read_req_ptr=%p op_ptr=%p suspend_read_ptr=%p adapter_coro_done_ptr=%p adapter_resume_or_destroy_ptr=%p direct_call=1 wrap=gnu_ld_malloc_free candidate=generated_coroutine_object\\n",
              op.loop_owner_tid, uv_version_string(), static_cast<int>(op.seed),
              op.warmup, op.measured, static_cast<void *>(op.buffer),
              static_cast<void *>(&op.read_req), static_cast<void *>(&op),
              reinterpret_cast<void *>(&suspend_read),
              reinterpret_cast<void *>(&adapter_coro_done),
              reinterpret_cast<void *>(&adapter_resume_or_destroy));''',
'''  std::printf("HOST_START loop_owner_tid=%ld libuv_version=%s seed=%d warmup=%lld measured=%lld buffer_ptr=%p read_req_ptr=%p op_ptr=%p suspend_read_small_ptr=%p suspend_read_large_ptr=%p call_entry_direct_small_ptr=%p call_entry_direct_large_ptr=%p call_entry_indirect_ptr=%p adapter_coro_done_ptr=%p adapter_resume_or_destroy_ptr=%p entry_mode=%s selected_target=%s wrap=gnu_ld_malloc_free candidate=generated_coroutine_object\\n",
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
              op.target_code == 1 ? "large" : "small");''')
rep('std::printf("MODE=direct_generated_coroutine_repeated_reads\\n");',
    'std::printf("MODE=matrix_generated_coroutine_repeated_reads\\n");\n  std::printf("ENTRY_MODE=%s\\n", op.mode_code == 1 ? "indirect" : "direct");\n  std::printf("SELECTED_TARGET=%s\\n", op.target_code == 1 ? "large" : "small");\n  std::printf("LIVE_WORD_CALLS_TOTAL=%lld\\n", op.live_word_total);\n  std::printf("LIVE_CHECKSUM_CALLS_TOTAL=%lld\\n", op.live_checksum_total);')
open(p,"w").write(t)
print("patched stage2")
