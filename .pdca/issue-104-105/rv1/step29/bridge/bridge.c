/* Step 29 boundary glue (native side).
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
 *   kolt_clr_task_register_continuation(handle, token)
 *       Registers the CLR Task continuation for the opaque operation
 *       token (managed side owns the ContinueWith); called from the
 *       generated pending branch immediately before coro.suspend.
 *   kolt_clr_token_create()            -> zeroed 64-byte opaque token
 *   kolt_clr_resume_trace(stage, token) -> snapshot print called from
 *       the generated @kolt_resume_token trampoline at enter (1),
 *       after the child resume (2), at exit (3), refused (9).
 * The token layout is compiler-internal (see compiler docstring):
 * +0 child frame, +8 parent frame, +16 result, +20 done, +24 claim
 * count, +28 child-done. The bridge reads it only for trace/getters.
 */
#define _GNU_SOURCE 1
#include <stdio.h>
#include <stdlib.h>
#include <sys/syscall.h>
#include <unistd.h>

static int kolt_os_tid(void) { return (int)syscall(SYS_gettid); }

typedef long long (*kolt_read_callback_fn)(void);
typedef int (*kolt_handle_int_callback_fn)(long long);
typedef int (*kolt_register_callback_fn)(long long, void *);

static kolt_read_callback_fn g_read_cb = 0;
static kolt_handle_int_callback_fn g_is_completed_cb = 0;
static kolt_handle_int_callback_fn g_result_cb = 0;
static kolt_handle_int_callback_fn g_release_cb = 0;
static kolt_register_callback_fn g_register_cb = 0;

static long long g_read_calls = 0;
static long long g_is_completed_calls = 0;
static long long g_result_calls = 0;
static long long g_release_calls = 0;
static long long g_register_calls = 0;

struct KoltOpToken {
    void *child;
    void *parent;
    int result;
    int done;
    int claim_count;
    int child_done;
    int before_tid;
    int after_tid;
    int a_tid;
    int before_seq;
    int after_seq;
    int a_alive_at_after;
    int reserved1;
    int reserved2;
};

static int g_a_tid = 0;

static struct KoltOpToken *g_last_token = 0;
static void *g_released_token = 0;
static long long g_token_create_calls = 0;
static long long g_token_release_calls = 0;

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

int kolt_clr_task_register_continuation(long long handle, void *token)
{
    g_register_calls++;
    printf("BRIDGE_ENTER op=register_continuation handle=%lld token=%p calls=%lld register_set=%d\n",
           handle, token, g_register_calls, g_register_cb != 0);
    fflush(stdout);
    if (!g_register_cb) {
        printf("BRIDGE_ERROR op=register_continuation no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 0;
    }
    int ret = g_register_cb(handle, token);
    printf("BRIDGE_EXIT op=register_continuation handle=%lld ret=%d calls=%lld\n",
           handle, ret, g_register_calls);
    fflush(stdout);
    return ret;
}

void *kolt_clr_token_create(void)
{
    struct KoltOpToken *t = (struct KoltOpToken *)calloc(1, sizeof(*t));
    g_token_create_calls++;
    g_last_token = t;
    printf("TOKEN_CREATE token=%p calls=%lld\n", (void *)t, g_token_create_calls);
    fflush(stdout);
    return (void *)t;
}

void *kolt_clr_last_token(void) { return (void *)g_last_token; }

int kolt_clr_token_result(void *token)
{
    return token ? ((struct KoltOpToken *)token)->result : 0;
}

int kolt_clr_token_done(void *token)
{
    return token ? ((struct KoltOpToken *)token)->done : 0;
}

int kolt_clr_token_claim_count(void *token)
{
    return token ? ((struct KoltOpToken *)token)->claim_count : 0;
}

int kolt_clr_token_child_done(void *token)
{
    return token ? ((struct KoltOpToken *)token)->child_done : 0;
}

void *kolt_clr_token_child(void *token)
{
    return token ? ((struct KoltOpToken *)token)->child : NULL;
}

void *kolt_clr_token_parent(void *token)
{
    return token ? ((struct KoltOpToken *)token)->parent : NULL;
}

int kolt_clr_token_release(void *token)
{
    if (!token || token == g_released_token) {
        printf("TOKEN_RELEASE token=%p ret=0 calls=%lld note=no_op_or_already_released\n",
               token, g_token_release_calls);
        fflush(stdout);
        return 0;
    }
    free(token);
    g_released_token = token;
    if ((void *)g_last_token == token) {
        g_last_token = 0;
    }
    g_token_release_calls++;
    printf("TOKEN_RELEASE token=%p ret=1 calls=%lld\n", token, g_token_release_calls);
    fflush(stdout);
    return 1;
}

void kolt_clr_resume_trace(int stage, void *token)
{
    struct KoltOpToken *t = (struct KoltOpToken *)token;
    if (!t) {
        printf("RESUME_TRACE stage=%d token=null\n", stage);
        fflush(stdout);
        return;
    }
    printf("RESUME_TRACE stage=%d token=%p child=%p parent=%p result=%d done=%d claim=%d child_done=%d osTid=%d\n",
           stage, token, t->child, t->parent, t->result, t->done,
           t->claim_count, t->child_done, kolt_os_tid());
    fflush(stdout);
}

void kolt_clr_set_a_tid(int tid)
{
    g_a_tid = tid;
    printf("BRIDGE_SET_A_TID a_tid=%d caller_osTid=%d\n", tid, kolt_os_tid());
    fflush(stdout);
}

/* Step 29 migration probes: called from inside the generated coroutine.
 * The frame identity is the child frame pointer the coroutine itself
 * stored into the token at coro.begin (+0), read back here, so both
 * records are correlated by the same token and the same frame pointer. */
void kolt_clr_coro_probe_before(void *token)
{
    struct KoltOpToken *t = (struct KoltOpToken *)token;
    if (!t) {
        printf("CORO_PROBE_BEFORE token=null tid=%d\n", kolt_os_tid());
        fflush(stdout);
        return;
    }
    int tid = kolt_os_tid();
    t->before_tid = tid;
    t->a_tid = g_a_tid;
    t->before_seq++;
    printf("CORO_PROBE_BEFORE token=%p childframe=%p tid=%d seq=%d a_tid=%d match_a=%d\n",
           token, t->child, tid, t->before_seq, g_a_tid, tid == g_a_tid ? 1 : 0);
    fflush(stdout);
}

void kolt_clr_coro_probe_after(void *token)
{
    struct KoltOpToken *t = (struct KoltOpToken *)token;
    if (!t) {
        printf("CORO_PROBE_AFTER token=null tid=%d\n", kolt_os_tid());
        fflush(stdout);
        return;
    }
    int tid = kolt_os_tid();
    t->after_tid = tid;
    t->after_seq++;
    char path[64];
    snprintf(path, sizeof(path), "/proc/%d/task/%d", (int)getpid(), t->a_tid);
    int alive = (t->a_tid > 0 && access(path, F_OK) == 0) ? 1 : 0;
    t->a_alive_at_after = alive;
    printf("CORO_PROBE_AFTER token=%p childframe=%p tid=%d seq=%d a_tid=%d a_alive=%d distinct=%d procPath=%s\n",
           token, t->child, tid, t->after_seq, t->a_tid, alive,
           tid != t->a_tid ? 1 : 0, path);
    fflush(stdout);
}

int kolt_clr_token_before_tid(void *token)
{
    return token ? ((struct KoltOpToken *)token)->before_tid : -1;
}

int kolt_clr_token_after_tid(void *token)
{
    return token ? ((struct KoltOpToken *)token)->after_tid : -1;
}

int kolt_clr_token_a_tid(void *token)
{
    return token ? ((struct KoltOpToken *)token)->a_tid : -1;
}

int kolt_clr_token_before_seq(void *token)
{
    return token ? ((struct KoltOpToken *)token)->before_seq : -1;
}

int kolt_clr_token_after_seq(void *token)
{
    return token ? ((struct KoltOpToken *)token)->after_seq : -1;
}

int kolt_clr_token_a_alive_at_after(void *token)
{
    return token ? ((struct KoltOpToken *)token)->a_alive_at_after : -1;
}

void kolt_clr_set_callbacks(kolt_read_callback_fn read_cb,
                            kolt_handle_int_callback_fn is_completed_cb,
                            kolt_handle_int_callback_fn result_cb,
                            kolt_handle_int_callback_fn release_cb,
                            kolt_register_callback_fn register_cb)
{
    g_read_cb = read_cb;
    g_is_completed_cb = is_completed_cb;
    g_result_cb = result_cb;
    g_release_cb = release_cb;
    g_register_cb = register_cb;
    printf("BRIDGE_CALLBACKS_REGISTERED\n");
    fflush(stdout);
}

long long kolt_clr_bridge_read_calls(void) { return g_read_calls; }
long long kolt_clr_bridge_is_completed_calls(void) { return g_is_completed_calls; }
long long kolt_clr_bridge_result_calls(void) { return g_result_calls; }
long long kolt_clr_bridge_release_calls(void) { return g_release_calls; }
long long kolt_clr_bridge_register_calls(void) { return g_register_calls; }
long long kolt_clr_bridge_token_create_calls(void) { return g_token_create_calls; }
long long kolt_clr_bridge_token_release_calls(void) { return g_token_release_calls; }
