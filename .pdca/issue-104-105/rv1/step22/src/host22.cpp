// Step 22 (#104) -- native host for the LLVM-generated synchronous kernel.
//
// Modes:
//   verify    link with #62 kernel.o (batch + stamp from kernel.c);
//             compare sync_kernel_batch vs batch on identical inputs.
//   timing    link WITHOUT kernel.o; this translation unit provides
//             stamp() (STEP22_PROVIDE_STAMP) with a body identical to
//             kernel.c stamp(). Times only the native call boundary:
//             t0=stamp(); x=sync_kernel_batch(...); t1=stamp();
//             Compilation/startup/allocation/initialisation/warmup and
//             final verification are outside the timed interval.
//             Warmup batches run, then the buffer is RESET (as in #62
//             Program.cs after its warmup) and x=1, then measured
//             batches chain state (returned x feeds the next batch).
//   refchain <n> <batches>
//             link with kernel.o; reset, then chain <batches> calls of
//             #62 batch() with the same seeding/chaining as timing, and
//             print the final state. Used by the verifier to confirm
//             every timed chain against the #62 C reference execution.
//
// Buffer hash is Program.cs's whole-buffer checksum:
//   ulong hash=0; for j in 0..4095: hash = unchecked(hash*31 + a[j]);
// (uint64_t wrap in C++ is defined modulo 2^64.)
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <string>
#include <vector>

extern "C" uint32_t sync_kernel_batch(uint32_t *a, uint32_t x, int32_t n,
                                      int64_t *p);
#ifndef STEP22_PROVIDE_STAMP
extern "C" uint32_t batch(uint32_t *a, uint32_t x, int n, int64_t *p);
#endif
extern "C" int64_t stamp(void);

#ifdef STEP22_PROVIDE_STAMP
// Identical body to .pdca/issue-62/rv1/gc/kernel.c stamp().
extern "C" int64_t stamp(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return (int64_t)ts.tv_sec * 1000000000 + ts.tv_nsec;
}
#endif

static const int64_t SENTINEL = INT64_MIN;
static void reset_buf(uint32_t *a) {
  for (int j = 0; j < 4096; ++j) a[j] = (uint32_t)j + 17u;
}
static uint64_t buf_hash(const uint32_t *a) {
  uint64_t h = 0;
  for (int j = 0; j < 4096; ++j) h = h * 31u + (uint64_t)a[j];
  return h;
}
static long long stamp_slots(int32_t n) {
  long long c = 1; // final stamp always
  for (int32_t i = 0; i < n; ++i)
    if ((i & 255) == 255) ++c;
  return c;
}
static long long touched_and_mono(const int64_t *p, long long cap,
                                  bool &mono) {
  long long c = 0;
  mono = true;
  int64_t prev = 0;
  bool first = true;
  for (long long i = 0; i < cap; ++i) {
    if (p[i] == SENTINEL) continue;
    ++c;
    if (!first && p[i] < prev) mono = false;
    prev = p[i];
    first = false;
  }
  return c;
}

#ifndef STEP22_PROVIDE_STAMP
static int do_verify() {
  struct Case { int32_t n; uint32_t x0; };
  std::vector<Case> singles = {
      {0, 1u}, {0, 0u}, {-1, 5u}, {-100, 5u}, {1, 1u}, {255, 1u},
      {256, 1u}, {257, 42u}, {4095, 999u}, {4096, 1u},
      {4096, 4294967295u}, {4097, 7u}, {65536, 12345u}, {1048576, 1u}};
  int idx = 0;
  for (auto cs : singles) {
    std::vector<uint32_t> aref(4096), agen(4096);
    reset_buf(aref.data()); reset_buf(agen.data());
    long long slots = stamp_slots(cs.n);
    long long cap = slots + 4;
    std::vector<int64_t> pref(cap, SENTINEL), pgen(cap, SENTINEL);
    uint32_t xref = batch(aref.data(), cs.x0, cs.n, pref.data());
    uint32_t xgen = sync_kernel_batch(agen.data(), cs.x0, cs.n, pgen.data());
    bool mref = false, mgen = false;
    long long tref = touched_and_mono(pref.data(), cap, mref);
    long long tgen = touched_and_mono(pgen.data(), cap, mgen);
    printf("CASE %d kind=single n=%d x0=%u ref_x=%u gen_x=%u ref_hash=%llu gen_hash=%llu buf_eq=%d pslots_ref=%lld pslots_gen=%lld pexp=%lld sentinel_tail_ref=%d sentinel_tail_gen=%d mono_ref=%d mono_gen=%d\n",
           idx++, cs.n, cs.x0, xref, xgen,
           (unsigned long long)buf_hash(aref.data()),
           (unsigned long long)buf_hash(agen.data()),
           (int)(aref == agen), tref, tgen, slots,
           (int)(pref[slots] == SENTINEL && pref[cap - 1] == SENTINEL),
           (int)(pgen[slots] == SENTINEL && pgen[cap - 1] == SENTINEL),
           (int)mref, (int)mgen);
  }
  struct Chain { std::vector<int32_t> seq; uint32_t x0; };
  std::vector<Chain> chains = {
      {{256, 4096, 0, 65536, 257, 4097}, 1u},
      {{4096, 4096, 4096}, 3735928559u}};
  for (auto ch : chains) {
    std::vector<uint32_t> aref(4096), agen(4096);
    reset_buf(aref.data()); reset_buf(agen.data());
    long long total_slots = 0;
    for (auto n : ch.seq) total_slots += stamp_slots(n);
    long long cap = total_slots + 4;
    std::vector<int64_t> pref(cap, SENTINEL), pgen(cap, SENTINEL);
    uint32_t xref = ch.x0, xgen = ch.x0;
    long long off = 0;
    for (auto n : ch.seq) {
      xref = batch(aref.data(), xref, n, pref.data() + off);
      xgen = sync_kernel_batch(agen.data(), xgen, n, pgen.data() + off);
      off += stamp_slots(n);
    }
    bool mref = false, mgen = false;
    long long tref = touched_and_mono(pref.data(), cap, mref);
    long long tgen = touched_and_mono(pgen.data(), cap, mgen);
    std::string seq;
    for (size_t i = 0; i < ch.seq.size(); ++i) {
      if (i) seq += ",";
      seq += std::to_string(ch.seq[i]);
    }
    printf("CASE %d kind=chain seq=%s x0=%u ref_x=%u gen_x=%u ref_hash=%llu gen_hash=%llu buf_eq=%d pslots_ref=%lld pslots_gen=%lld pexp=%lld sentinel_tail_ref=%d sentinel_tail_gen=%d mono_ref=%d mono_gen=%d\n",
           idx++, seq.c_str(), ch.x0, xref, xgen,
           (unsigned long long)buf_hash(aref.data()),
           (unsigned long long)buf_hash(agen.data()),
           (int)(aref == agen), tref, tgen, total_slots,
           (int)(pref[total_slots] == SENTINEL && pref[cap - 1] == SENTINEL),
           (int)(pgen[total_slots] == SENTINEL && pgen[cap - 1] == SENTINEL),
           (int)mref, (int)mgen);
  }
  printf("VERIFY_DONE cases=%d\n", idx);
  return 0;
}

static int do_refchain(int32_t n, long long batches) {
  std::vector<uint32_t> a(4096);
  reset_buf(a.data());
  long long slots = stamp_slots(n);
  std::vector<int64_t> p(slots > 0 ? slots : 1);
  uint32_t x = 1;
  for (long long b = 0; b < batches; ++b) x = batch(a.data(), x, n, p.data());
  printf("REFCHAIN n=%d batches=%lld final_x=%u buffer_hash=%llu stamp_slots_per_batch=%lld\n",
         n, batches, x, (unsigned long long)buf_hash(a.data()), slots);
  return 0;
}

#endif // STEP22_PROVIDE_STAMP (do_verify/do_refchain only)

static int do_timing(int32_t n, long long warmup, long long measured) {
  std::vector<uint32_t> a(4096);
  long long slots = stamp_slots(n);
  std::vector<int64_t> p((size_t)(slots > 0 ? slots : 1));
  printf("TIMING_META n=%d warmup=%lld measured_requested=%lld stamp_slots_per_batch=%lld\n",
         n, warmup, measured, slots);
  // Warmup: chained batches from reset, x=1. Discarded (then reset).
  reset_buf(a.data());
  uint32_t xw = 1;
  for (long long b = 0; b < warmup; ++b)
    xw = sync_kernel_batch(a.data(), xw, n, p.data());
  printf("WARMUP_DONE completed=%lld final_x=%u\n", warmup, xw);
  // Measured chain: reset again (mirrors #62), x=1, state carries.
  reset_buf(a.data());
  uint32_t x = 1;
  long long completed = 0;
  for (long long b = 0; b < measured; ++b) {
    int64_t t0 = stamp();
    x = sync_kernel_batch(a.data(), x, n, p.data());
    int64_t t1 = stamp();
    printf("BATCH idx=%lld ns=%lld\n", b, (long long)(t1 - t0));
    ++completed;
  }
  printf("RESULT_CHAIN n=%d warmup=%lld measured_completed=%lld final_x=%u buffer_hash=%llu stamp_slots_per_batch=%lld\n",
         n, warmup, completed, x,
         (unsigned long long)buf_hash(a.data()), slots);
  return 0;
}

int main(int argc, char **argv) {
#ifndef STEP22_PROVIDE_STAMP
  if (argc >= 2 && std::strcmp(argv[1], "verify") == 0) return do_verify();
  if (argc == 4 && std::strcmp(argv[1], "refchain") == 0)
    return do_refchain(std::atoi(argv[2]), std::atoll(argv[3]));
#endif
  if (argc == 5 && std::strcmp(argv[1], "timing") == 0)
    return do_timing(std::atoi(argv[2]), std::atoll(argv[3]),
                     std::atoll(argv[4]));
  std::fprintf(stderr,
               "usage: host22 verify | refchain <n> <batches> | "
               "timing <n> <warmup> <measured>\n");
  return 2;
}
