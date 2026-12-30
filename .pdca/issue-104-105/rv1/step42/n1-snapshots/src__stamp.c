/* Step 42 native progress stamp: CLOCK_MONOTONIC nanoseconds, same clock
   family as Stopwatch.GetTimestamp on Linux (frequency 1e9 checked at run).
   Calibration brackets between managed and native timestamps are recorded
   by the host (clocks.csv) rather than assumed identical. */
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <time.h>

int64_t stamp(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (int64_t)ts.tv_sec * 1000000000 + ts.tv_nsec;
}
