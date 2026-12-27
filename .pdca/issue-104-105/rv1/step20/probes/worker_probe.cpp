// Step 20 semantic probe (not a deliverable): positive control that
// the alloctrace interposer observes allocations made on a NON-loop
// thread while the global stage is INFLIGHT (the exact situation of
// libuv worker threads during uv_fs_read). The main thread marks
// ITER_BEGIN/YIELD, a spawned thread mallocs 1234 and 77 bytes, main
// joins and marks ITER_COMPLETE. A correct trace shows both worker
// allocations with tid != loop tid, stage=2 (INFLIGHT), iter=0.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <atomic>
#include <unistd.h>

extern "C" __attribute__((weak)) void alloc_trace_mark(uint32_t, uint64_t, uint64_t);
inline void TM(uint32_t c, uint64_t a1 = 0, uint64_t a2 = 0) {
  if (&alloc_trace_mark) alloc_trace_mark(c, a1, a2);
}
std::atomic<long> g_worker_tid{0};
std::atomic<void*> g_p1{nullptr};
std::atomic<void*> g_p2{nullptr};

int main() {
  TM(2, 0);   // ITER_BEGIN iter=0
  TM(6, 0);   // YIELD -> stage INFLIGHT
  std::thread t([] {
    g_worker_tid.store((long)gettid());
    void *p1 = std::malloc(1234);
    void *p2 = std::malloc(77);
    if (p1) static_cast<char *>(p1)[0] = 7;
    if (p2) static_cast<char *>(p2)[0] = 9;
    g_p1.store(p1); g_p2.store(p2);
    std::free(p1); std::free(p2);
  });
  t.join();
  TM(15, 0, 1);  // ITER_COMPLETE iter=0 ok=1 (probe-local encoding)
  std::printf("WORKER_TID=%ld\n", g_worker_tid.load());
  std::printf("P1_SET=%d\n", g_p1.load() != nullptr ? 1 : 0);
  std::printf("P2_SET=%d\n", g_p2.load() != nullptr ? 1 : 0);
  return 0;
}
