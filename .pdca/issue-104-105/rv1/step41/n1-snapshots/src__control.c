#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* Native-only control for Step 41: same kernel object (kernel.o from LLVM IR
   via llc), same workload, no managed runtime, no transition. Separate TU:
   batch() is not inlined into this harness. */
extern uint32_t batch(uint32_t *a, uint32_t x, int n);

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

int main(int argc, char **argv) {
    static uint32_t buf[4096];
    uint32_t x;
    if (argc >= 2 && strcmp(argv[1], "verify") == 0) {
        reset(buf, &x);
        static const int batches[4] = {0, 16, 256, 4096};
        for (int b = 0; b < 4; ++b)
            for (int c = 0; c < 17; ++c) x = batch(buf, x, batches[b]);
        printf("verify,x=%u,a0=%u,amid=%u,alast=%u,fnv=%llu\n", x, buf[0],
               buf[2048], buf[4095], (unsigned long long)fnv(buf));
        return 0;
    }
    if (argc < 2 || strcmp(argv[1], "timing") != 0) {
        fprintf(stderr, "usage: control timing|verify\n");
        return 2;
    }
    /* timing: mirrors host/Program.cs parameters exactly */
    static const int batches[4] = {0, 16, 256, 4096};
    static const int iters[4] = {200000, 50000, 8000, 300};
    static const int warm[4] = {20000, 10000, 2000, 200};
    const int reps = 31;
    printf("path,batch,rep,t0sec,t0nsec,t1sec,t1nsec,iters,x,a0,amid,alast\n");
    for (int b = 0; b < 4; ++b) {
        reset(buf, &x);
        for (int c = 0; c < warm[b]; ++c) x = batch(buf, x, batches[b]);
        reset(buf, &x); /* warmup state discarded; setup outside intervals */
        for (int r = 0; r < reps; ++r) {
            struct timespec t0, t1;
            clock_gettime(CLOCK_MONOTONIC, &t0);
            for (int c = 0; c < iters[b]; ++c) x = batch(buf, x, batches[b]);
            clock_gettime(CLOCK_MONOTONIC, &t1);
            printf("nativeonly,%d,%d,%lld,%ld,%lld,%ld,%d,%u,%u,%u,%u\n",
                   batches[b], r, (long long)t0.tv_sec, t0.tv_nsec,
                   (long long)t1.tv_sec, t1.tv_nsec, iters[b], x, buf[0],
                   buf[2048], buf[4095]);
            fflush(stdout);
        }
    }
    return 0;
}
