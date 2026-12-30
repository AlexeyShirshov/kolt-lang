/* Step 52 bridge (successor of the Step 49 bridge, same stages/logic):
 * logging/correlation adapter ONLY.
 *
 * This handwritten C file provides the execution-environment services
 * the generated IR calls: kolt_mixed_trace (stage/value events),
 * kolt_mixed_begin_call / kolt_mixed_end_call (the correlation id the
 * host sets for the single synchronous call) and their counters.
 * It does NOT implement the Kolt kernel arithmetic, the generated
 * transition stub (@kolt_mixed_adjust_transition and
 * @kolt_mixed_set_adjust_callback live in the generated LLVM IR), or
 * the managed callback itself.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <sys/types.h>

static int g_call_id;
static long g_trace_calls;
static long g_begin_calls;
static long g_end_calls;

static const char *stage_name(int stage)
{
    switch (stage) {
    case 1: return "kernel-enter";
    case 2: return "kernel-continuation-after-adjust";
    case 3: return "kernel-result";
    case 4: return "caller-enter";
    case 5: return "caller-result";
    case 10: return "transition-enter";
    case 11: return "transition-return-ok";
    case 12: return "transition-fault-detected";
    case 13: return "kernel-fault-return";
    case 14: return "transition-missing-callback-detected";
    case 15: return "kernel-missing-callback-return";
    default: return "unknown";
    }
}

void kolt_mixed_begin_call(int call_id)
{
    g_call_id = call_id;
    g_begin_calls++;
    printf("BRIDGE_BEGIN_CALL callId=%d pid=%ld osTid=%ld beginCalls=%ld\n",
           g_call_id, (long)getpid(), (long)syscall(SYS_gettid), g_begin_calls);
    fflush(stdout);
}

void kolt_mixed_end_call(int call_id)
{
    g_end_calls++;
    printf("BRIDGE_END_CALL callId=%d expectedCallId=%d pid=%ld osTid=%ld endCalls=%ld traceCalls=%ld\n",
           call_id, g_call_id, (long)getpid(), (long)syscall(SYS_gettid),
           g_end_calls, g_trace_calls);
    fflush(stdout);
}

void kolt_mixed_trace(int stage, int value)
{
    g_trace_calls++;
    printf("NATIVE_TRACE callId=%d stage=%d stageName=%s value=%d pid=%ld osTid=%ld traceSeq=%ld\n",
           g_call_id, stage, stage_name(stage), value,
           (long)getpid(), (long)syscall(SYS_gettid), g_trace_calls);
    fflush(stdout);
}

long kolt_mixed_bridge_trace_calls(void) { return g_trace_calls; }
long kolt_mixed_bridge_begin_calls(void) { return g_begin_calls; }
long kolt_mixed_bridge_end_calls(void) { return g_end_calls; }
int kolt_mixed_bridge_call_id(void) { return g_call_id; }
