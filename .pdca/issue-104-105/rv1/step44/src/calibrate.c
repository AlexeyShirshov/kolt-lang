#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

/* Step 44 native glue calibration (separate program; timed control binary
   unchanged). clock_gettime(CLOCK_MONOTONIC) back-to-back pair deltas are
   stored in a preallocated array and printed only after the loop. */
static long long deltas[201000];

int main(void) {
    struct timespec prev, now;
    clock_gettime(CLOCK_MONOTONIC, &prev);
    for (int i = 0; i < 201000; ++i) {
        clock_gettime(CLOCK_MONOTONIC, &now);
        deltas[i] = (long long)(now.tv_sec - prev.tv_sec) * 1000000000LL
                  + (now.tv_nsec - prev.tv_nsec);
        prev = now;
    }
    printf("pair_ns\n");
    for (int i = 1000; i < 201000; ++i) printf("%lld\n", deltas[i]);
    return 0;
}
