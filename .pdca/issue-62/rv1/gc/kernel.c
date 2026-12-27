#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <time.h>

int64_t stamp(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (int64_t)ts.tv_sec * 1000000000 + ts.tv_nsec;
}

uint32_t batch(uint32_t *a, uint32_t x, int n, int64_t *p) {
    for (int i=0; i<n; ++i) {
        unsigned j=i&4095;
        x=(x^a[j])*1664525u+1013904223u;
        a[j]=x;
        if ((i&255)==255) *p++=stamp();
    }
    *p=stamp();
    return x;
}
