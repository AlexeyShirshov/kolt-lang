/* Step 27 boundary glue (native side).
 *
 * ABI boundary between the LLVM-generated Kolt functions and the managed
 * adapter. Contains NO Kolt body logic: the generated functions decide
 * whether and in what order to call these entry points (source-sensitivity
 * controls in the runner prove the nocall / obtain-only bodies). The
 * bridge only forwards to managed callbacks registered by the host at
 * startup. Operations:
 *   kolt_clr_reader_read_async(handle out)
 *   kolt_clr_task_is_completed(handle) -> 1 completed / 0 not completed
 *   kolt_clr_task_result_i32(handle)   -> extracted i32 result
 *   kolt_clr_task_release(handle)      -> 1 released / 0 no-op
 *   kolt_clr_pending_unsupported(handle)
 *       Explicit trap for the not-completed await branch: prints a
 *       PENDING_UNSUPPORTED_BRIDGE line and exits the process with
 *       status 87 immediately. It never waits, never polls and never
 *       registers continuation work; pending lowering is unsupported
 *       in this step's scope.
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

typedef long long (*kolt_read_callback_fn)(void);
typedef int (*kolt_handle_int_callback_fn)(long long);

static kolt_read_callback_fn g_read_cb = 0;
static kolt_handle_int_callback_fn g_is_completed_cb = 0;
static kolt_handle_int_callback_fn g_result_cb = 0;
static kolt_handle_int_callback_fn g_release_cb = 0;

static long long g_read_calls = 0;
static long long g_is_completed_calls = 0;
static long long g_result_calls = 0;
static long long g_release_calls = 0;
static long long g_pending_calls = 0;

long long kolt_clr_reader_read_async(void)
{
    g_read_calls++;
    printf("BRIDGE_ENTER op=read_async calls=%lld read_set=%d\n",
           g_read_calls, g_read_cb != 0);
    fflush(stdout);
    if (!g_read_cb) {
        printf("BRIDGE_ERROR op=read_async no_callback\n");
        fflush(stdout);
        return 0;
    }
    long long h = g_read_cb();
    printf("BRIDGE_EXIT op=read_async handle=%lld calls=%lld\n", h, g_read_calls);
    fflush(stdout);
    return h;
}

int kolt_clr_task_is_completed(long long handle)
{
    g_is_completed_calls++;
    printf("BRIDGE_ENTER op=is_completed handle=%lld calls=%lld\n",
           handle, g_is_completed_calls);
    fflush(stdout);
    if (!g_is_completed_cb) {
        printf("BRIDGE_ERROR op=is_completed no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 0;
    }
    int done = g_is_completed_cb(handle);
    printf("BRIDGE_EXIT op=is_completed handle=%lld completed=%d calls=%lld\n",
           handle, done, g_is_completed_calls);
    fflush(stdout);
    return done;
}

int kolt_clr_task_result_i32(long long handle)
{
    g_result_calls++;
    printf("BRIDGE_ENTER op=result_i32 handle=%lld calls=%lld\n",
           handle, g_result_calls);
    fflush(stdout);
    if (!g_result_cb) {
        printf("BRIDGE_ERROR op=result_i32 no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 0;
    }
    int value = g_result_cb(handle);
    printf("BRIDGE_EXIT op=result_i32 handle=%lld value=%d calls=%lld\n",
           handle, value, g_result_calls);
    fflush(stdout);
    return value;
}

int kolt_clr_task_release(long long handle)
{
    g_release_calls++;
    printf("BRIDGE_ENTER op=release handle=%lld calls=%lld\n",
           handle, g_release_calls);
    fflush(stdout);
    if (!g_release_cb) {
        printf("BRIDGE_ERROR op=release no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 0;
    }
    int ret = g_release_cb(handle);
    printf("BRIDGE_EXIT op=release handle=%lld ret=%d calls=%lld\n",
           handle, ret, g_release_calls);
    fflush(stdout);
    return ret;
}

void kolt_clr_pending_unsupported(long long handle)
{
    g_pending_calls++;
    printf("PENDING_UNSUPPORTED_BRIDGE handle=%lld pending_calls=%lld "
           "exit_code=87 note=pending_await_lowering_unsupported_no_wait\n",
           handle, g_pending_calls);
    fflush(stdout);
    _Exit(87);
}

void kolt_clr_set_callbacks(kolt_read_callback_fn read_cb,
                            kolt_handle_int_callback_fn is_completed_cb,
                            kolt_handle_int_callback_fn result_cb,
                            kolt_handle_int_callback_fn release_cb)
{
    g_read_cb = read_cb;
    g_is_completed_cb = is_completed_cb;
    g_result_cb = result_cb;
    g_release_cb = release_cb;
    printf("BRIDGE_CALLBACKS_REGISTERED\n");
    fflush(stdout);
}

long long kolt_clr_bridge_read_calls(void) { return g_read_calls; }
long long kolt_clr_bridge_is_completed_calls(void) { return g_is_completed_calls; }
long long kolt_clr_bridge_result_calls(void) { return g_result_calls; }
long long kolt_clr_bridge_release_calls(void) { return g_release_calls; }
long long kolt_clr_bridge_pending_calls(void) { return g_pending_calls; }
