/* Step 43 bridge: quiet measurement adapter ONLY.
 *
 * Copy of the accepted Step 40 logging-bridge role with IO removed:
 * kolt_mixed_trace appends (stage,value) to a preallocated static
 * array instead of printf/fflush, begin/end-call are counters, and
 * stamp() provides the CLOCK_MONOTONIC nanosecond clock the generated
 * transition stub calls immediately before the reverse callback.
 * This file does NOT implement the Kolt kernel arithmetic, the
 * generated transition stub (@kolt_mixed_adjust_transition,
 * @kolt_mixed_set_adjust_callback, @kolt_cb_attempt_stamp/seq in the
 * generated LLVM IR), or the managed callback itself.
 */
#define _GNU_SOURCE
#include <stdint.h>
#include <pthread.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static int g_call_id;
static long g_trace_calls;
static long g_begin_calls;
static long g_end_calls;

#define CB_TRACE_MAX 1048576
static int g_trace_stage[CB_TRACE_MAX];
static int g_trace_value[CB_TRACE_MAX];

int64_t stamp(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (int64_t)ts.tv_sec * 1000000000 + ts.tv_nsec;
}

void kolt_mixed_begin_call(int call_id)
{
    g_call_id = call_id;
    g_begin_calls++;
}

void kolt_mixed_end_call(int call_id)
{
    (void)call_id;
    g_end_calls++;
}

void kolt_mixed_trace(int stage, int value)
{
    if (g_trace_calls < CB_TRACE_MAX) {
        g_trace_stage[g_trace_calls] = stage;
        g_trace_value[g_trace_calls] = value;
    }
    g_trace_calls++;
}

long kolt_mixed_bridge_trace_calls(void) { return g_trace_calls; }
long kolt_mixed_bridge_begin_calls(void) { return g_begin_calls; }
long kolt_mixed_bridge_end_calls(void) { return g_end_calls; }
int kolt_mixed_bridge_call_id(void) { return g_call_id; }
/* Per-OS-thread slot assignment for per-thread attempt stamps
 * (generated stub stores attempt/seq into slot-indexed arrays).
 * Lock-free after first assignment: TLS slot + atomic counter.
 * (v3 mutex-per-transition design is preserved in
 * logs/first-failed-v3/: it serialized the measured interval.) */
static __thread int tls_slot = -1;
static int g_slot_next;

int kolt_cb_slot(void)
{
    if (tls_slot < 0) {
        int s = __sync_fetch_and_add(&g_slot_next, 1);
        tls_slot = s < 64 ? s : 63;
    }
    return tls_slot;
}

long kolt_cb_trace_count(void) { return g_trace_calls; }
int kolt_cb_trace_stage(long idx) { return (idx >= 0 && idx < CB_TRACE_MAX) ? g_trace_stage[idx] : -1; }
int kolt_cb_trace_value(long idx) { return (idx >= 0 && idx < CB_TRACE_MAX) ? g_trace_value[idx] : -1; }
