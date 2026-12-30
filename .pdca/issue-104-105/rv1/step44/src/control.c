#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* Native-only control for Step 44: same kernel object (kernel.o from LLVM IR
   via llc) and same workload as the managed host, no managed runtime and no
   managed/native transition. Two paths in one process, alternating order:
   nativebatch (kernel) and nativeempty (empty_batch, direct call, no kernel
   work). Separate TUs: neither batch() nor empty_batch() is inlined here. */
extern uint32_t batch(uint32_t *a, uint32_t x, int n);
extern uint32_t empty_batch(uint32_t *a, uint32_t x, int n);

static uint64_t fnv(const uint32_t *a) {
    uint64_t h = 1469598103934665603ULL;
    for (int i = 0; i < 4096; ++i) { h ^= a[i]; h *= 1099511628211ULL; }
    return h;
}
static void fill(uint32_t *a) {
    for (uint32_t i = 0; i < 4096; ++i)
        a[i] = (uint32_t)((i + 1u) * 2654435761u) ^ 0x9E3779B9u;
}
static void reset(uint32_t *a, uint32_t *x) { fill(a); *x = 0x12345678u; }

static int verify(void) {
    static uint32_t buf[4096];
    uint32_t x;
    reset(buf, &x);
    static const int batches[3] = {0, 16, 256};
    for (int b = 0; b < 3; ++b)
        for (int c = 0; c < 17; ++c) x = batch(buf, x, batches[b]);
    printf("verify,x=%u,a0=%u,amid=%u,alast=%u,fnv=%llu\n", x, buf[0],
           buf[2048], buf[4095], (unsigned long long)fnv(buf));
    /* empty path: x must be unchanged after 1000 calls on the reset seed */
    uint32_t xe = 0x12345678u;
    for (int c = 0; c < 1000; ++c) xe = empty_batch(buf, xe, 256);
    printf("verify-empty,x=%u\n", xe);
    return (xe == 0x12345678u) ? 0 : 3;
}

static int calibration(void) {
    /* clock_gettime pair cost: rows of (t1-t0) ns for back-to-back pairs. */
    printf("pair_ns\n");
    struct timespec prev, now;
    clock_gettime(CLOCK_MONOTONIC, &prev);
    for (int i = 0; i < 200000; ++i) {
        clock_gettime(CLOCK_MONOTONIC, &now);
        long long d = (long long)(now.tv_sec - prev.tv_sec) * 1000000000LL
                    + (now.tv_nsec - prev.tv_nsec);
        if (i >= 1000) printf("%lld\n", d);
        prev = now;
    }
    return 0;
}

int main(int argc, char **argv) {
    static uint32_t bufB[4096], bufE[4096];
    uint32_t xB, xE;
    if (argc >= 2 && strcmp(argv[1], "verify") == 0) return verify();
    if (argc >= 2 && strcmp(argv[1], "calibration") == 0) return calibration();
    if (argc < 2 || strcmp(argv[1], "timing") != 0) {
        fprintf(stderr, "usage: control timing|verify|calibration\n");
        return 2;
    }
    /* timing: batches/iters/warm/reps mirror host/Program.cs exactly */
    static const int batches[3] = {0, 16, 256};
    static const int iters[3] = {200000, 50000, 8000};
    static const int warm[3] = {20000, 10000, 2000};
    const int reps = 61;
    printf("path,batch,rep,t0sec,t0nsec,t1sec,t1nsec,iters,x,a0,amid,alast\n");
    for (int b = 0; b < 3; ++b) {
        reset(bufB, &xB);
        reset(bufE, &xE);
        for (int c = 0; c < warm[b]; ++c) xB = batch(bufB, xB, batches[b]);
        for (int c = 0; c < warm[b]; ++c) xE = empty_batch(bufE, xE, batches[b]);
        reset(bufB, &xB); /* warmup state discarded; setup outside intervals */
        reset(bufE, &xE);
        for (int r = 0; r < reps; ++r) {
            for (int ord = 0; ord < 2; ++ord) {
                int doBatch = ((r % 2 == 0) == (ord == 0));
                struct timespec t0, t1;
                clock_gettime(CLOCK_MONOTONIC, &t0);
                if (doBatch) {
                    for (int c = 0; c < iters[b]; ++c) xB = batch(bufB, xB, batches[b]);
                } else {
                    for (int c = 0; c < iters[b]; ++c) xE = empty_batch(bufE, xE, batches[b]);
                }
                clock_gettime(CLOCK_MONOTONIC, &t1);
                if (doBatch) {
                    printf("nativebatch,%d,%d,%lld,%ld,%lld,%ld,%d,%u,%u,%u,%u\n",
                           batches[b], r, (long long)t0.tv_sec, t0.tv_nsec,
                           (long long)t1.tv_sec, t1.tv_nsec, iters[b], xB, bufB[0],
                           bufB[2048], bufB[4095]);
                } else {
                    printf("nativeempty,%d,%d,%lld,%ld,%lld,%ld,%d,%u,%u,%u,%u\n",
                           batches[b], r, (long long)t0.tv_sec, t0.tv_nsec,
                           (long long)t1.tv_sec, t1.tv_nsec, iters[b], xE, bufE[0],
                           bufE[2048], bufE[4095]);
                }
                fflush(stdout);
            }
        }
    }
    return 0;
}
