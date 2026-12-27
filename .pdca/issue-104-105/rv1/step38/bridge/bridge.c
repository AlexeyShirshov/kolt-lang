/* Step 32 boundary glue (native side).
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
 *   kolt_clr_task_is_faulted(handle)   -> 1 iff the task status is Faulted
 *       (step 31: the generated resume segment branches on this BEFORE
 *       any result extraction, so a faulted task never reaches .Result)
 *   kolt_clr_task_fault_code(handle)   -> deterministic i32 code mapped
 *       by the managed host from the task's stored exception; the host
 *       callback never throws, so no managed exception unwinds through
 *       this C ABI boundary
 *   kolt_clr_task_is_canceled(handle)   -> 1 iff the task status is
 *       Canceled (step 32: the generated resume segment branches on
 *       this BEFORE the faulted query and before any result
 *       extraction, so a canceled task never reaches .Result)
 *   kolt_clr_task_cancel_code(handle)  -> deterministic i32 code mapped
 *       by the managed host from the task's terminal Canceled state
 *       (reads Status/IsCanceled only); the host callback never
 *       throws, so no managed exception unwinds through this C ABI
 *   kolt_clr_task_release(handle)      -> 1 released / 0 no-op
 *   kolt_clr_task_register_continuation(handle, token)
 *       Registers the CLR Task continuation for the opaque operation
 *       token (managed side owns the ContinueWith); called from the
 *       generated pending branch immediately before coro.suspend.
 *   kolt_clr_token_create()            -> zeroed opaque token (88 bytes)
 *       Also records the pointer in the bridge live registry.
 *   kolt_clr_token_release(token)      -> removes the pointer from the
 *       live registry, snapshots its claim count into the retired
 *       registry, then frees it. Exactly once.
 *   kolt_clr_token_is_retired(token)   -> 1 iff the pointer value is in
 *       the retired registry and not live. Compares pointer values
 *       only; never dereferences the token, so a retired token cannot
 *       be used to reach the operation state / frame.
 *   kolt_clr_token_retired_trace(token, entry) -> stage=10 print that
 *       likewise never dereferences the token.
 *   kolt_clr_token_retired_claim(token) -> claim snapshot taken at
 *       release time, or -1 when the pointer is not retired.
 *   kolt_clr_resume_trace(stage, token) -> snapshot print called from
 *       the generated claim protocol at: enter (1), after-child (2),
 *       exit (3), deferred (4=completion path, 5=ack path), claimed
 *       (6), ack enter (11), refused-already-claimed (9).
 * The token layout is compiler-internal (see compiler docstring):
 * +0 child frame, +8 parent frame, +16 result, +20 done, +24 claim
 * count, +28 child-done, +32 outcome-ready, +36 yield-acked, +40 claim
 * origin (1=completion path, 2=ack path), +44 resume count, +48
 * before-tid, +52 after-tid, +56 a-tid, +60 before-seq, +64 after-seq,
 * +68 a-alive-at-after, +72 outcome-kind (0=none/success, 2=faulted,
 * 3=canceled; named fault-kind in the trace/getters for the retained
 * success/fault fields; step 31 replaces the step-30 reserved
 * fields), +76 outcome-code (31031 for the controlled fixture
 * exception, 32031 for the controlled fixture cancellation), +80
 * cancel-flag (step 32: 1 exactly on the canceled branch, else 0).
 * The bridge reads it only for trace/getters.
 * The single synchronized claim point itself lives in the generated
 * IR (one cmpxchg on +24 after seq_cst stores/loads of +32/+36).
 *
 * Step 36 ownership gate (isolated prototype): a bridge-side control
 * registry keyed by token pointer VALUE (never dereferencing the token
 * to decide) with states OPEN=0 / RESUME_HELD=1 / TEARDOWN_CLOSED=2 /
 * RESUME_DONE=3, guarded by one recursive mutex + condition variable.
 * The generated completion entry first calls
 * kolt_clr_token_ownership_try_resume: OPEN->HELD (1, acquired),
 * CLOSED (0, refused before any token dereference), DONE/held
 * re-entry (2, fall through to the existing claim guard), unknown or
 * retired-without-close (-1, existing stage-10 retired refusal).
 * Teardown calls kolt_clr_token_ownership_close_for_teardown:
 * OPEN->CLOSED (1, teardown won), HELD (2, resume won; teardown then
 * waits in kolt_clr_token_ownership_wait_resume_done), DONE (3),
 * already CLOSED (0), unknown (-1). The generated claimed path calls
 * kolt_clr_token_ownership_release_resume (HELD->DONE, broadcast)
 * before returning the result. Control entries persist for the
 * process lifetime (separate from the freed token allocation); a
 * pointer reused by a later token_create resets its entry (ABA is
 * outside the claimed scope and no token is created after release in
 * the step-36 scenarios). General registry thread safety beyond the
 * tested callback/teardown paths is not claimed.
 */
#define _GNU_SOURCE 1
#include <pthread.h>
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
static kolt_handle_int_callback_fn g_is_faulted_cb = 0;
static kolt_handle_int_callback_fn g_fault_code_cb = 0;
static kolt_handle_int_callback_fn g_is_canceled_cb = 0;
static kolt_handle_int_callback_fn g_cancel_code_cb = 0;

static long long g_read_calls = 0;
static long long g_is_completed_calls = 0;
static long long g_result_calls = 0;
static long long g_release_calls = 0;
static long long g_register_calls = 0;
static long long g_is_faulted_calls = 0;
static long long g_fault_code_calls = 0;
static long long g_is_canceled_calls = 0;
static long long g_cancel_code_calls = 0;

struct KoltOpToken {
    void *child;
    void *parent;
    int result;
    int done;
    int claim_count;
    int child_done;
    int outcome_ready;
    int yield_acked;
    int claim_origin;
    int resume_count;
    int before_tid;
    int after_tid;
    int a_tid;
    int before_seq;
    int after_seq;
    int a_alive_at_after;
    int fault_kind;
    int fault_code;
    int cancel_flag;
};

/* Live/retired pointer registries (bridge-side identity only). The
 * retired check compares pointer values and never dereferences a
 * retired token. A newly created token whose address reuses a retired
 * pointer is removed from the retired registry when it becomes live;
 * the controlled step-30 path allocates no token between release and
 * the retired probes, so the stale pointer stays retired there. */
#define KOLT_TOKEN_REGISTRY_MAX 128
struct KoltRetiredRecord {
    void *token;
    int claim_count;
    int result;
};
static void *g_live_tokens[KOLT_TOKEN_REGISTRY_MAX];
static int g_live_token_count = 0;
static struct KoltRetiredRecord g_retired_tokens[KOLT_TOKEN_REGISTRY_MAX];
static int g_retired_token_count = 0;

/* Step 36: one recursive mutex guards the live/retired registries and
 * the ownership control registry below; the condition variable wakes a
 * teardown waiter when a held resume is released. Recursive locking
 * lets the helpers compose (public wrappers lock, internal loops run
 * under the outermost lock). */
static pthread_mutex_t g_ownership_mutex = PTHREAD_RECURSIVE_MUTEX_INITIALIZER_NP;
static pthread_cond_t g_ownership_cond = PTHREAD_COND_INITIALIZER;

#define KOLT_OWNERSHIP_OPEN 0
#define KOLT_OWNERSHIP_RESUME_HELD 1
#define KOLT_OWNERSHIP_TEARDOWN_CLOSED 2
#define KOLT_OWNERSHIP_RESUME_DONE 3

struct KoltOwnershipRecord {
    void *token;
    int state;
};
static struct KoltOwnershipRecord g_ownership[KOLT_TOKEN_REGISTRY_MAX];
static int g_ownership_count = 0;
static long long g_ownership_seq = 0;

static int kolt_ownership_index_locked(void *token)
{
    int i;
    for (i = 0; i < g_ownership_count; i++) {
        if (g_ownership[i].token == token) {
            return i;
        }
    }
    return -1;
}

static int kolt_token_is_live_ptr(void *token)
{
    int i;
    int found = 0;
    pthread_mutex_lock(&g_ownership_mutex);
    for (i = 0; i < g_live_token_count; i++) {
        if (g_live_tokens[i] == token) {
            found = 1;
            break;
        }
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return found;
}

static int kolt_token_retired_index(void *token)
{
    int i;
    int found = -1;
    pthread_mutex_lock(&g_ownership_mutex);
    for (i = 0; i < g_retired_token_count; i++) {
        if (g_retired_tokens[i].token == token) {
            found = i;
            break;
        }
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return found;
}

static void kolt_token_registry_add_live(void *token)
{
    int idx;
    int oidx;
    pthread_mutex_lock(&g_ownership_mutex);
    idx = kolt_token_retired_index(token);
    if (idx >= 0) {
        g_retired_tokens[idx] = g_retired_tokens[g_retired_token_count - 1];
        g_retired_token_count--;
    }
    if (!kolt_token_is_live_ptr(token) &&
        g_live_token_count < KOLT_TOKEN_REGISTRY_MAX) {
        g_live_tokens[g_live_token_count++] = token;
    }
    /* (Re)register ownership as OPEN: a reused pointer value starts a
     * fresh control record (ABA reuse is outside the claimed scope). */
    oidx = kolt_ownership_index_locked(token);
    if (oidx >= 0) {
        g_ownership[oidx].state = KOLT_OWNERSHIP_OPEN;
    } else if (g_ownership_count < KOLT_TOKEN_REGISTRY_MAX) {
        g_ownership[g_ownership_count].token = token;
        g_ownership[g_ownership_count].state = KOLT_OWNERSHIP_OPEN;
        g_ownership_count++;
    }
    pthread_mutex_unlock(&g_ownership_mutex);
}

static void kolt_token_registry_retire(void *token, int claim_count, int result)
{
    int live_idx = -1;
    int i;
    pthread_mutex_lock(&g_ownership_mutex);
    for (i = 0; i < g_live_token_count; i++) {
        if (g_live_tokens[i] == token) {
            live_idx = i;
            break;
        }
    }
    if (live_idx >= 0) {
        g_live_tokens[live_idx] = g_live_tokens[g_live_token_count - 1];
        g_live_token_count--;
    }
    if (kolt_token_retired_index(token) < 0 &&
        g_retired_token_count < KOLT_TOKEN_REGISTRY_MAX) {
        g_retired_tokens[g_retired_token_count].token = token;
        g_retired_tokens[g_retired_token_count].claim_count = claim_count;
        g_retired_tokens[g_retired_token_count].result = result;
        g_retired_token_count++;
    }
    pthread_mutex_unlock(&g_ownership_mutex);
}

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

int kolt_clr_task_is_faulted(long long handle)
{
    g_is_faulted_calls++;
    printf("BRIDGE_ENTER op=is_faulted handle=%lld calls=%lld\n",
           handle, g_is_faulted_calls);
    fflush(stdout);
    if (!g_is_faulted_cb) {
        printf("BRIDGE_ERROR op=is_faulted no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 0;
    }
    int faulted = g_is_faulted_cb(handle);
    printf("BRIDGE_EXIT op=is_faulted handle=%lld faulted=%d calls=%lld\n",
           handle, faulted, g_is_faulted_calls);
    fflush(stdout);
    return faulted;
}

int kolt_clr_task_fault_code(long long handle)
{
    g_fault_code_calls++;
    printf("BRIDGE_ENTER op=fault_code handle=%lld calls=%lld\n",
           handle, g_fault_code_calls);
    fflush(stdout);
    if (!g_fault_code_cb) {
        printf("BRIDGE_ERROR op=fault_code no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 31039;
    }
    int code = g_fault_code_cb(handle);
    printf("BRIDGE_EXIT op=fault_code handle=%lld code=%d calls=%lld\n",
           handle, code, g_fault_code_calls);
    fflush(stdout);
    return code;
}

int kolt_clr_task_is_canceled(long long handle)
{
    g_is_canceled_calls++;
    printf("BRIDGE_ENTER op=is_canceled handle=%lld calls=%lld\n",
           handle, g_is_canceled_calls);
    fflush(stdout);
    if (!g_is_canceled_cb) {
        printf("BRIDGE_ERROR op=is_canceled no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 0;
    }
    int canceled = g_is_canceled_cb(handle);
    printf("BRIDGE_EXIT op=is_canceled handle=%lld canceled=%d calls=%lld\n",
           handle, canceled, g_is_canceled_calls);
    fflush(stdout);
    return canceled;
}

int kolt_clr_task_cancel_code(long long handle)
{
    g_cancel_code_calls++;
    printf("BRIDGE_ENTER op=cancel_code handle=%lld calls=%lld\n",
           handle, g_cancel_code_calls);
    fflush(stdout);
    if (!g_cancel_code_cb) {
        printf("BRIDGE_ERROR op=cancel_code no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 32039;
    }
    int code = g_cancel_code_cb(handle);
    printf("BRIDGE_EXIT op=cancel_code handle=%lld code=%d calls=%lld\n",
           handle, code, g_cancel_code_calls);
    fflush(stdout);
    return code;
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
    kolt_token_registry_add_live((void *)t);
    printf("TOKEN_CREATE token=%p calls=%lld\n", (void *)t, g_token_create_calls);
    fflush(stdout);
    return (void *)t;
}

int kolt_clr_token_is_retired(void *token)
{
    if (!token || kolt_token_is_live_ptr(token)) {
        return 0;
    }
    return kolt_token_retired_index(token) >= 0 ? 1 : 0;
}

int kolt_clr_token_retired_claim(void *token)
{
    int idx = token ? kolt_token_retired_index(token) : -1;
    return (idx >= 0 && !kolt_token_is_live_ptr(token))
               ? g_retired_tokens[idx].claim_count
               : -1;
}

void kolt_clr_token_retired_trace(void *token, int entry_kind)
{
    /* Pointer value only: this print never dereferences the token. */
    printf("RESUME_TRACE stage=10 token=%p retired=1 entry=%s osTid=%d\n",
           token, entry_kind == 2 ? "ack_yield" : "resume_token",
           kolt_os_tid());
    fflush(stdout);
}

/* Step 36 ownership gate. Every function below decides from the token
 * pointer VALUE via the separate control/retired registries only; none
 * of them dereferences the token. The token allocation may already be
 * freed (teardown-won path) without affecting the decision. */
int kolt_clr_token_ownership_try_resume(void *token)
{
    int idx;
    int ret;
    long long seq;
    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        printf("OWNERSHIP_RESUME_UNKNOWN seq=%lld token=%p osTid=%d note=no_control_record\n",
               seq, token, kolt_os_tid());
        fflush(stdout);
        pthread_mutex_unlock(&g_ownership_mutex);
        return -1;
    }
    if (g_ownership[idx].state == KOLT_OWNERSHIP_TEARDOWN_CLOSED) {
        printf("OWNERSHIP_RESUME_REFUSED_CLOSED seq=%lld token=%p osTid=%d state=TEARDOWN_CLOSED result=refused_closed\n",
               seq, token, kolt_os_tid());
        fflush(stdout);
        pthread_mutex_unlock(&g_ownership_mutex);
        return 0;
    }
    if (kolt_token_retired_index(token) >= 0) {
        printf("OWNERSHIP_RESUME_UNKNOWN seq=%lld token=%p osTid=%d note=retired_without_close\n",
               seq, token, kolt_os_tid());
        fflush(stdout);
        pthread_mutex_unlock(&g_ownership_mutex);
        return -1;
    }
    if (g_ownership[idx].state == KOLT_OWNERSHIP_OPEN) {
        g_ownership[idx].state = KOLT_OWNERSHIP_RESUME_HELD;
        printf("OWNERSHIP_RESUME_ACQUIRED seq=%lld token=%p osTid=%d state_before=OPEN state_after=RESUME_HELD\n",
               seq, token, kolt_os_tid());
        fflush(stdout);
        pthread_mutex_unlock(&g_ownership_mutex);
        return 1;
    }
    /* HELD (concurrent re-entry) or DONE: fall through to the existing
     * generated claim guard, which refuses a second resume (stage 9). */
    printf("OWNERSHIP_RESUME_PASS_TO_CLAIM_GUARD seq=%lld token=%p osTid=%d state=%s\n",
           seq, token, kolt_os_tid(),
           g_ownership[idx].state == KOLT_OWNERSHIP_RESUME_HELD ? "RESUME_HELD" : "RESUME_DONE");
    fflush(stdout);
    ret = 2;
    pthread_mutex_unlock(&g_ownership_mutex);
    return ret;
}

void kolt_clr_token_ownership_refused_trace(void *token)
{
    /* Pointer value only: this print never dereferences the token. */
    printf("RESUME_TRACE stage=12 token=%p retired=0 entry=resume_token ownership=teardown_closed osTid=%d\n",
           token, kolt_os_tid());
    fflush(stdout);
}

int kolt_clr_token_ownership_close_for_teardown(void *token)
{
    int idx;
    int ret;
    long long seq;
    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        printf("OWNERSHIP_TEARDOWN_CLOSE seq=%lld token=%p osTid=%d result=unknown\n",
               seq, token, kolt_os_tid());
        fflush(stdout);
        pthread_mutex_unlock(&g_ownership_mutex);
        return -1;
    }
    if (g_ownership[idx].state == KOLT_OWNERSHIP_OPEN) {
        g_ownership[idx].state = KOLT_OWNERSHIP_TEARDOWN_CLOSED;
        ret = 1;
        printf("OWNERSHIP_TEARDOWN_WON seq=%lld token=%p osTid=%d state_before=OPEN state_after=TEARDOWN_CLOSED ret=1\n",
               seq, token, kolt_os_tid());
    } else if (g_ownership[idx].state == KOLT_OWNERSHIP_RESUME_HELD) {
        ret = 2;
        printf("OWNERSHIP_TEARDOWN_HELD seq=%lld token=%p osTid=%d state=RESUME_HELD ret=2 note=resume_won_teardown_must_wait\n",
               seq, token, kolt_os_tid());
    } else if (g_ownership[idx].state == KOLT_OWNERSHIP_RESUME_DONE) {
        ret = 3;
        printf("OWNERSHIP_TEARDOWN_CLOSE seq=%lld token=%p osTid=%d state=RESUME_DONE ret=3 note=already_resumed\n",
               seq, token, kolt_os_tid());
    } else {
        ret = 0;
        printf("OWNERSHIP_TEARDOWN_CLOSE seq=%lld token=%p osTid=%d state=TEARDOWN_CLOSED ret=0 note=already_closed\n",
               seq, token, kolt_os_tid());
    }
    fflush(stdout);
    pthread_mutex_unlock(&g_ownership_mutex);
    return ret;
}

int kolt_clr_token_ownership_wait_resume_done(void *token)
{
    int idx;
    long long seq;
    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        pthread_mutex_unlock(&g_ownership_mutex);
        return -1;
    }
    if (g_ownership[idx].state != KOLT_OWNERSHIP_RESUME_HELD) {
        printf("OWNERSHIP_TEARDOWN_WAIT_RETURNED seq=%lld token=%p osTid=%d state=%d waited=0\n",
               seq, token, kolt_os_tid(), g_ownership[idx].state);
        fflush(stdout);
        pthread_mutex_unlock(&g_ownership_mutex);
        return 0;
    }
    printf("OWNERSHIP_TEARDOWN_WAIT_ENTER seq=%lld token=%p osTid=%d state=RESUME_HELD\n",
           seq, token, kolt_os_tid());
    fflush(stdout);
    while (g_ownership[idx].state == KOLT_OWNERSHIP_RESUME_HELD) {
        pthread_cond_wait(&g_ownership_cond, &g_ownership_mutex);
    }
    printf("OWNERSHIP_TEARDOWN_WAIT_RETURNED seq=%lld token=%p osTid=%d state=RESUME_DONE waited=1\n",
           seq, token, kolt_os_tid());
    fflush(stdout);
    pthread_mutex_unlock(&g_ownership_mutex);
    return 1;
}

int kolt_clr_token_ownership_release_resume(void *token)
{
    int idx;
    long long seq;
    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx >= 0 && g_ownership[idx].state == KOLT_OWNERSHIP_RESUME_HELD) {
        g_ownership[idx].state = KOLT_OWNERSHIP_RESUME_DONE;
        printf("OWNERSHIP_RESUME_RELEASED seq=%lld token=%p osTid=%d state_before=RESUME_HELD state_after=RESUME_DONE ret=1\n",
               seq, token, kolt_os_tid());
        fflush(stdout);
        pthread_cond_broadcast(&g_ownership_cond);
        pthread_mutex_unlock(&g_ownership_mutex);
        return 1;
    }
    printf("OWNERSHIP_RESUME_RELEASE_NOOP seq=%lld token=%p osTid=%d state=%d ret=0\n",
           seq, token, kolt_os_tid(), idx >= 0 ? g_ownership[idx].state : -1);
    fflush(stdout);
    pthread_mutex_unlock(&g_ownership_mutex);
    return 0;
}

int kolt_clr_token_ownership_state(void *token)
{
    int idx;
    int state;
    pthread_mutex_lock(&g_ownership_mutex);
    idx = token ? kolt_ownership_index_locked(token) : -1;
    state = idx >= 0 ? g_ownership[idx].state : -1;
    pthread_mutex_unlock(&g_ownership_mutex);
    return state;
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

int kolt_clr_token_outcome_ready(void *token)
{
    return token ? ((struct KoltOpToken *)token)->outcome_ready : -1;
}

int kolt_clr_token_yield_acked(void *token)
{
    return token ? ((struct KoltOpToken *)token)->yield_acked : -1;
}

int kolt_clr_token_claim_origin(void *token)
{
    return token ? ((struct KoltOpToken *)token)->claim_origin : -1;
}

int kolt_clr_token_resume_count(void *token)
{
    return token ? ((struct KoltOpToken *)token)->resume_count : -1;
}

int kolt_clr_token_release(void *token)
{
    if (!token || token == g_released_token ||
        kolt_token_retired_index(token) >= 0) {
        printf("TOKEN_RELEASE token=%p ret=0 calls=%lld note=no_op_or_already_released\n",
               token, g_token_release_calls);
        fflush(stdout);
        return 0;
    }
    {
        struct KoltOpToken *t = (struct KoltOpToken *)token;
        kolt_token_registry_retire(token, t->claim_count, t->result);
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
    printf("RESUME_TRACE stage=%d token=%p child=%p parent=%p result=%d done=%d claim=%d child_done=%d outcome=%d acked=%d origin=%d resume_count=%d fault_kind=%d fault_code=%d outcome_kind=%d outcome_code=%d cancel_flag=%d osTid=%d\n",
           stage, token, t->child, t->parent, t->result, t->done,
           t->claim_count, t->child_done, t->outcome_ready, t->yield_acked,
           t->claim_origin, t->resume_count, t->fault_kind, t->fault_code,
           t->fault_kind, t->fault_code, t->cancel_flag,
           kolt_os_tid());
    fflush(stdout);
}

void kolt_clr_set_a_tid(int tid)
{
    g_a_tid = tid;
    printf("BRIDGE_SET_A_TID a_tid=%d caller_osTid=%d\n", tid, kolt_os_tid());
    fflush(stdout);
}

/* Step 29 migration probes (retained in step 30): called from inside the generated coroutine.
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

int kolt_clr_token_fault_kind(void *token)
{
    return token ? ((struct KoltOpToken *)token)->fault_kind : -1;
}

int kolt_clr_token_fault_code(void *token)
{
    return token ? ((struct KoltOpToken *)token)->fault_code : -1;
}

int kolt_clr_token_outcome_kind(void *token)
{
    return token ? ((struct KoltOpToken *)token)->fault_kind : -1;
}

int kolt_clr_token_outcome_code(void *token)
{
    return token ? ((struct KoltOpToken *)token)->fault_code : -1;
}

int kolt_clr_token_cancel_flag(void *token)
{
    return token ? ((struct KoltOpToken *)token)->cancel_flag : -1;
}

int kolt_clr_token_cancel_code(void *token)
{
    struct KoltOpToken *t = (struct KoltOpToken *)token;
    return (t && t->cancel_flag) ? t->fault_code : 0;
}

void kolt_clr_set_callbacks(kolt_read_callback_fn read_cb,
                            kolt_handle_int_callback_fn is_completed_cb,
                            kolt_handle_int_callback_fn result_cb,
                            kolt_handle_int_callback_fn release_cb,
                            kolt_register_callback_fn register_cb,
                            kolt_handle_int_callback_fn is_faulted_cb,
                            kolt_handle_int_callback_fn fault_code_cb,
                            kolt_handle_int_callback_fn is_canceled_cb,
                            kolt_handle_int_callback_fn cancel_code_cb)
{
    g_read_cb = read_cb;
    g_is_completed_cb = is_completed_cb;
    g_result_cb = result_cb;
    g_release_cb = release_cb;
    g_register_cb = register_cb;
    g_is_faulted_cb = is_faulted_cb;
    g_fault_code_cb = fault_code_cb;
    g_is_canceled_cb = is_canceled_cb;
    g_cancel_code_cb = cancel_code_cb;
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
long long kolt_clr_bridge_is_faulted_calls(void) { return g_is_faulted_calls; }
long long kolt_clr_bridge_fault_code_calls(void) { return g_fault_code_calls; }
long long kolt_clr_bridge_is_canceled_calls(void) { return g_is_canceled_calls; }
long long kolt_clr_bridge_cancel_code_calls(void) { return g_cancel_code_calls; }
