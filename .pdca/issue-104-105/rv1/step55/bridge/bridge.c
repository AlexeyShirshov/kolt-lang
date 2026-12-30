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
 *       from the fixed step-39 pool of 8 slots, handed out round-robin;
 *       records pointer+generation in the live registry and (re)opens
 *       the slot's ownership record. No per-operation heap token.
 *   kolt_clr_token_release(token)      -> decided by live-record lookup
 *       by pointer value (a non-live token is never dereferenced):
 *       removes the live record, snapshots claim/result/generation
 *       into the bounded retired ring. Exactly once per live token.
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
 * Step 36 ownership gate (isolated prototype, retained): a bridge-side
 * control registry keyed by token pointer VALUE (never dereferencing
 * the token to decide) with states OPEN=0 / RESUME_HELD=1 /
 * TEARDOWN_CLOSED=2 / RESUME_DONE=3, guarded by one recursive mutex +
 * condition variable. The generated completion entry first calls
 * kolt_clr_token_ownership_try_resume: OPEN->HELD (1, acquired),
 * CLOSED (0, refused before any token dereference), DONE/held
 * re-entry (2, fall through to the existing claim guard), unknown or
 * retired-without-close (-1, existing stage-10 retired refusal).
 * Teardown calls kolt_clr_token_ownership_close_for_teardown:
 * OPEN->CLOSED (1, teardown won), HELD (2, resume won; teardown then
 * waits in kolt_clr_token_ownership_wait_resume_done), DONE (3),
 * already CLOSED (0), unknown (-1). The generated claimed path calls
 * kolt_clr_token_ownership_release_resume (HELD->DONE, broadcast)
 * before returning the result. Decision order and return codes are
 * unchanged in step 39; general registry thread safety beyond the
 * tested paths is not claimed, and ABA safety is not claimed (see
 * the step-39 lifecycle paragraph below).
 *
 * Step 39 token lifecycle (isolated prototype): token storage is a
 * fixed pool of KOLT_TOKEN_POOL_SLOTS=8 slots of 88 bytes (704 bytes
 * of static service storage), handed out round-robin on
 * kolt_clr_token_create and zeroed per creation with a fresh
 * generation (struct field +84; the generated layout stays 88
 * bytes). Live records (pointer+generation) are removed at release.
 * Retired snapshots (pointer, claim, result, generation) live in a
 * bounded FIFO ring of 8 entries: releasing a ninth distinct slot
 * evicts the oldest entry, and re-creating a slot removes its
 * retired entry. Ownership records are bounded by the 8 pool slots
 * (one record per slot pointer value ever issued), reset to OPEN
 * with the new generation on slot reuse, and retained after release
 * only as that slot's scalar state+generation -- ACTIVE ownership
 * (OPEN/HELD) is counted separately and is 0 at sequential cycle
 * boundaries. Creating a token while all 8 slots are live fails
 * with NULL (outside the sequential scope). Successive tokens
 * therefore always have distinct pointer values and generations;
 * a pointer value reused 8 creations later is a new live token by
 * pointer-value identity, which is exactly why no concurrent ABA
 * claim is made: the step-39 probe presents the immediately
 * preceding completed token (distinct slot, in the retired ring)
 * during the next live operation. Release of a non-live pointer
 * (including a second release or a former token presented during
 * the next operation) is a no-op decided by pointer value before
 * any dereference; there is no singleton released-pointer guard.
 * Retained service storage bounds, independent of cycle count:
 * pool 8*88 B, live records 8, retired ring 8 records, ownership
 * records 8 -- all static, no per-operation heap growth.
 *
 * Step 39 corrective (n=2): the host-presented opaque identity is a
 * generation-aware handle, (generation << 3) | slot, not the raw
 * pool pointer. token_create still returns the raw struct pointer
 * for the generated internal frame protocol; last_token and the
 * register-continuation forwarding present the encoded handle to
 * managed code. The generated resume/ack entries first resolve the
 * handle through kolt_clr_token_resolve_handle: only a live record
 * whose generation equals the presented generation yields the
 * struct pointer; any mismatch (former token after natural slot
 * reuse, retired token, unknown handle) traces stage 13 and
 * returns INT_MIN before ownership/frame access. Every
 * host-presented bridge entry (token getters, release, retired
 * queries, ownership close/wait/state) validates the presented
 * generation against the slot record before any dereference or
 * state change. Generated-internal pointer-form calls (ownership
 * try/release-resume, traces/coroutine probes after a successful
 * resolve) keep their existing pointer-keyed behavior.
 *
 * Step 39 corrective fix 2 (n=3, same defect key; recurrence after
 * fix 1): read/query paths are generation-aware too. The
 * generation query returns a generation only when it exactly
 * matches a record for the presented slot (otherwise -1, never
 * the current generation of a reused slot), token_is_retired
 * returns -1 for a stale handle, and stale-refusal traces no
 * longer print the current record generation. A stale saved
 * handle therefore discloses no generation or state of the new
 * operation through any supported entry point.
 */
#define _GNU_SOURCE 1
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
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
    int generation; /* step 39: +84, the former padding field; the
                       generated offsets (+0..+80) are unchanged and
                       sizeof stays 88 (asserted below) */
};

/* Step 39 lifecycle registries (bridge-side identity only; see the
 * header paragraph). All storage is static and bounded independent
 * of the number of completed operations: 8 pool slots, <=8 live
 * records, an 8-entry FIFO retired ring, <=8 ownership records (one
 * per pool slot pointer value). The retired check compares pointer
 * values and never dereferences a retired token. */
#define KOLT_TOKEN_POOL_SLOTS 8
#define KOLT_RETIRED_RING_MAX 8
#define KOLT_LIVE_MAX 8
#define KOLT_OWNERSHIP_MAX 8
_Static_assert(sizeof(struct KoltOpToken) == 88,
               "token layout must stay 88 bytes (+84 generation)");
struct KoltLiveRecord {
    void *token;
    long long generation;
};
struct KoltRetiredRecord {
    void *token;
    int claim_count;
    int result;
    long long generation;
};
static struct KoltOpToken g_token_pool[KOLT_TOKEN_POOL_SLOTS];
static struct KoltLiveRecord g_live_records[KOLT_LIVE_MAX];
static int g_live_count = 0;
static struct KoltRetiredRecord g_retired_ring[KOLT_RETIRED_RING_MAX];
static int g_retired_count = 0;
static long long g_token_generation_seq = 0;
static int g_next_pool_slot = 0;

/* One recursive mutex guards the live/retired registries, the token
 * pool allocation and the ownership control registry below; the
 * condition variable wakes a teardown waiter when a held resume is
 * released. Recursive locking lets the helpers compose (public
 * wrappers lock, internal loops run under the outermost lock). */
static pthread_mutex_t g_ownership_mutex = PTHREAD_RECURSIVE_MUTEX_INITIALIZER_NP;
static pthread_cond_t g_ownership_cond = PTHREAD_COND_INITIALIZER;

#define KOLT_OWNERSHIP_OPEN 0
#define KOLT_OWNERSHIP_RESUME_HELD 1
#define KOLT_OWNERSHIP_TEARDOWN_CLOSED 2
#define KOLT_OWNERSHIP_RESUME_DONE 3

struct KoltOwnershipRecord {
    void *token;
    int state;
    long long generation;
};
static struct KoltOwnershipRecord g_ownership[KOLT_OWNERSHIP_MAX];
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
    for (i = 0; i < g_live_count; i++) {
        if (g_live_records[i].token == token) {
            found = 1;
            break;
        }
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return found;
}

static int kolt_token_live_index(void *token)
{
    int i;
    int found = -1;
    pthread_mutex_lock(&g_ownership_mutex);
    for (i = 0; i < g_live_count; i++) {
        if (g_live_records[i].token == token) {
            found = i;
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
    for (i = 0; i < g_retired_count; i++) {
        if (g_retired_ring[i].token == token) {
            found = i;
            break;
        }
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return found;
}

static int kolt_bridge_live_count(void)
{
    int n;
    pthread_mutex_lock(&g_ownership_mutex);
    n = g_live_count;
    pthread_mutex_unlock(&g_ownership_mutex);
    return n;
}

static int kolt_bridge_retired_count(void)
{
    int n;
    pthread_mutex_lock(&g_ownership_mutex);
    n = g_retired_count;
    pthread_mutex_unlock(&g_ownership_mutex);
    return n;
}

static int kolt_bridge_ownership_retained_count(void)
{
    int n;
    pthread_mutex_lock(&g_ownership_mutex);
    n = g_ownership_count;
    pthread_mutex_unlock(&g_ownership_mutex);
    return n;
}

static int kolt_bridge_ownership_active_count(void)
{
    int i;
    int n = 0;
    pthread_mutex_lock(&g_ownership_mutex);
    for (i = 0; i < g_ownership_count; i++) {
        if (g_ownership[i].state == KOLT_OWNERSHIP_OPEN ||
            g_ownership[i].state == KOLT_OWNERSHIP_RESUME_HELD) {
            n++;
        }
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return n;
}

/* Pointer-value generation lookup (live, then retired ring, then
 * retained ownership record); never dereferences the token. */
static long long kolt_token_generation_of(void *token);

static int kolt_token_pool_slot_of(void *token)
{
    uintptr_t v = (uintptr_t)token;
    uintptr_t base = (uintptr_t)&g_token_pool[0];
    uintptr_t end = base + sizeof(g_token_pool);
    if (v >= base && v < end && ((v - base) % sizeof(struct KoltOpToken)) == 0) {
        return (int)((v - base) / sizeof(struct KoltOpToken));
    }
    return -1;
}

static int kolt_token_decode_handle(void *presented, int *slot_out, long long *gen_out)
{
    uintptr_t v = (uintptr_t)presented;
    long long gen;
    if (!presented) {
        return 0;
    }
    gen = (long long)(v >> 3);
    if (gen <= 0 || gen >= (1LL << 40)) {
        return 0;
    }
    *slot_out = (int)(v & 7ULL);
    *gen_out = gen;
    return 1;
}

static void *kolt_token_encode_handle(void *token)
{
    int slot = kolt_token_pool_slot_of(token);
    long long gen = kolt_token_generation_of(token);
    if (slot < 0 || gen < 0) {
        return token;
    }
    return (void *)(uintptr_t)(((unsigned long long)gen << 3) | (unsigned long long)slot);
}

static struct KoltOpToken *kolt_token_live_for_presented(void *presented, long long *gen_out)
{
    int slot;
    long long gen;
    if (kolt_token_decode_handle(presented, &slot, &gen)) {
        void *slotptr = (void *)&g_token_pool[slot];
        int idx = kolt_token_live_index(slotptr);
        if (idx >= 0 && g_live_records[idx].generation == gen) {
            if (gen_out) {
                *gen_out = gen;
            }
            return (struct KoltOpToken *)slotptr;
        }
        return 0;
    }
    if (kolt_token_pool_slot_of(presented) >= 0) {
        if (gen_out) {
            *gen_out = kolt_token_generation_of(presented);
        }
        return (struct KoltOpToken *)presented;
    }
    return 0;
}

void *kolt_clr_token_resolve_handle(void *presented)
{
    return (void *)kolt_token_live_for_presented(presented, 0);
}

void kolt_clr_token_stale_trace(void *presented)
{
    int slot = -1;
    long long gen = -1;
    kolt_token_decode_handle(presented, &slot, &gen);
    printf("RESUME_TRACE stage=13 token=%p stale_generation=1 slot=%d presented_generation=%lld osTid=%d\n",
           presented, slot, gen, kolt_os_tid());
    fflush(stdout);
}

static long long kolt_token_generation_of(void *token)
{
    int i;
    long long gen = -1;
    long long presented_gen = -1;
    int is_handle_gen = 0;
    if (!token) {
        return -1;
    }
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            token = (void *)&g_token_pool[dslot];
            presented_gen = dgen;
            is_handle_gen = 1;
        }
    }
    pthread_mutex_lock(&g_ownership_mutex);
    for (i = 0; i < g_live_count; i++) {
        if (g_live_records[i].token == token) {
            gen = g_live_records[i].generation;
            break;
        }
    }
    if (gen < 0) {
        for (i = 0; i < g_retired_count; i++) {
            if (g_retired_ring[i].token == token) {
                gen = g_retired_ring[i].generation;
                break;
            }
        }
    }
    if (gen < 0) {
        i = kolt_ownership_index_locked(token);
        if (i >= 0) {
            gen = g_ownership[i].generation;
        }
    }
    if (is_handle_gen && gen != presented_gen) {
        gen = -1;
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return gen;
}

static void kolt_token_registry_add_live(void *token, long long generation)
{
    int idx;
    int oidx;
    pthread_mutex_lock(&g_ownership_mutex);
    /* A reused pool slot leaves the retired ring (its former
     * identity is gone; the new generation is a new token). */
    idx = kolt_token_retired_index(token);
    if (idx >= 0) {
        if (idx < g_retired_count - 1) {
            memmove(&g_retired_ring[idx], &g_retired_ring[idx + 1],
                    (size_t)(g_retired_count - idx - 1) * sizeof(g_retired_ring[0]));
        }
        g_retired_count--;
    }
    if (kolt_token_live_index(token) >= 0) {
        /* Already live (unreachable for a fresh pool hand-out). */
        g_live_records[kolt_token_live_index(token)].generation = generation;
    } else if (g_live_count < KOLT_LIVE_MAX) {
        g_live_records[g_live_count].token = token;
        g_live_records[g_live_count].generation = generation;
        g_live_count++;
    }
    /* (Re)open this slot's ownership record with the new
     * generation: a reused pointer value starts a fresh control
     * record (ABA reuse is outside the claimed scope). */
    oidx = kolt_ownership_index_locked(token);
    if (oidx >= 0) {
        g_ownership[oidx].state = KOLT_OWNERSHIP_OPEN;
        g_ownership[oidx].generation = generation;
    } else if (g_ownership_count < KOLT_OWNERSHIP_MAX) {
        g_ownership[g_ownership_count].token = token;
        g_ownership[g_ownership_count].state = KOLT_OWNERSHIP_OPEN;
        g_ownership[g_ownership_count].generation = generation;
        g_ownership_count++;
    } else {
        printf("TOKEN_REGISTRY_ERROR ownership_full token=%p generation=%lld\n",
               token, generation);
        fflush(stdout);
    }
    pthread_mutex_unlock(&g_ownership_mutex);
}

static void kolt_token_registry_retire(void *token, int claim_count, int result,
                                       long long generation)
{
    int live_idx = -1;
    int ridx;
    int i;
    pthread_mutex_lock(&g_ownership_mutex);
    for (i = 0; i < g_live_count; i++) {
        if (g_live_records[i].token == token) {
            live_idx = i;
            break;
        }
    }
    if (live_idx >= 0) {
        g_live_records[live_idx] = g_live_records[g_live_count - 1];
        g_live_count--;
    }
    ridx = kolt_token_retired_index(token);
    if (ridx >= 0) {
        g_retired_ring[ridx].claim_count = claim_count;
        g_retired_ring[ridx].result = result;
        g_retired_ring[ridx].generation = generation;
    } else {
        if (g_retired_count >= KOLT_RETIRED_RING_MAX) {
            /* Bounded FIFO ring: evict the oldest retired snapshot. */
            memmove(&g_retired_ring[0], &g_retired_ring[1],
                    (size_t)(KOLT_RETIRED_RING_MAX - 1) * sizeof(g_retired_ring[0]));
            g_retired_count = KOLT_RETIRED_RING_MAX - 1;
        }
        g_retired_ring[g_retired_count].token = token;
        g_retired_ring[g_retired_count].claim_count = claim_count;
        g_retired_ring[g_retired_count].result = result;
        g_retired_ring[g_retired_count].generation = generation;
        g_retired_count++;
    }
    /* The ownership record for this slot is retained as scalar
     * state+generation (bounded by the pool slots); it becomes
     * inactive here because the token is no longer live, and it is
     * reset to OPEN only when the slot is handed out again. */
    pthread_mutex_unlock(&g_ownership_mutex);
}

static int g_a_tid = 0;

static struct KoltOpToken *g_last_token = 0;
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
    void *presented_token = kolt_token_encode_handle(token);
    printf("BRIDGE_ENTER op=register_continuation handle=%lld token=%p presented_handle=%p calls=%lld register_set=%d\n",
           handle, token, presented_token, g_register_calls, g_register_cb != 0);
    fflush(stdout);
    if (!g_register_cb) {
        printf("BRIDGE_ERROR op=register_continuation no_callback handle=%lld\n", handle);
        fflush(stdout);
        return 0;
    }
    int ret = g_register_cb(handle, presented_token);
    printf("BRIDGE_EXIT op=register_continuation handle=%lld ret=%d calls=%lld\n",
           handle, ret, g_register_calls);
    fflush(stdout);
    return ret;
}

void *kolt_clr_token_create(void)
{
    void *token = 0;
    long long generation = 0;
    int slot = -1;
    int probe;
    int live_n = 0;
    int retired_n = 0;
    int retained_n = 0;
    pthread_mutex_lock(&g_ownership_mutex);
    for (probe = 0; probe < KOLT_TOKEN_POOL_SLOTS; probe++) {
        int idx = (g_next_pool_slot + probe) % KOLT_TOKEN_POOL_SLOTS;
        void *cand = (void *)&g_token_pool[idx];
        if (kolt_token_live_index(cand) < 0) {
            slot = idx;
            token = cand;
            break;
        }
    }
    if (slot < 0) {
        pthread_mutex_unlock(&g_ownership_mutex);
        printf("TOKEN_CREATE_ERROR pool_exhausted live=%d pool_slots=%d\n",
               kolt_bridge_live_count(), KOLT_TOKEN_POOL_SLOTS);
        fflush(stdout);
        return 0;
    }
    generation = ++g_token_generation_seq;
    g_next_pool_slot = (slot + 1) % KOLT_TOKEN_POOL_SLOTS;
    memset(token, 0, sizeof(struct KoltOpToken));
    ((struct KoltOpToken *)token)->generation = (int)generation;
    g_token_create_calls++;
    g_last_token = (struct KoltOpToken *)token;
    kolt_token_registry_add_live(token, generation);
    live_n = g_live_count;
    retired_n = g_retired_count;
    retained_n = g_ownership_count;
    pthread_mutex_unlock(&g_ownership_mutex);
    printf("TOKEN_CREATE token=%p handle=%p generation=%lld slot=%d calls=%lld live=%d retired=%d ownership_active=%d ownership_retained=%d\n",
           token, (void *)(uintptr_t)(((unsigned long long)generation << 3) | (unsigned long long)slot),
           generation, slot, g_token_create_calls, live_n, retired_n,
           kolt_bridge_ownership_active_count(), retained_n);
    fflush(stdout);
    return token;
}

int kolt_clr_token_is_retired(void *token)
{
    int slot;
    long long gen;
    if (!token) {
        return 0;
    }
    if (kolt_token_decode_handle(token, &slot, &gen)) {
        void *slotptr = (void *)&g_token_pool[slot];
        int live_idx = kolt_token_live_index(slotptr);
        int i;
        int found = 0;
        if (live_idx >= 0 && g_live_records[live_idx].generation == gen) {
            return 0;
        }
        pthread_mutex_lock(&g_ownership_mutex);
        for (i = 0; i < g_retired_count; i++) {
            if (g_retired_ring[i].token == slotptr && g_retired_ring[i].generation == gen) {
                found = 1;
                break;
            }
        }
        pthread_mutex_unlock(&g_ownership_mutex);
        return found ? 1 : -1;
    }
    if (kolt_token_is_live_ptr(token)) {
        return 0;
    }
    return kolt_token_retired_index(token) >= 0 ? 1 : 0;
}

int kolt_clr_token_retired_claim(void *token)
{
    int slot;
    long long gen;
    int idx;
    if (token && kolt_token_decode_handle(token, &slot, &gen)) {
        void *slotptr = (void *)&g_token_pool[slot];
        int i;
        int found = -1;
        pthread_mutex_lock(&g_ownership_mutex);
        for (i = 0; i < g_retired_count; i++) {
            if (g_retired_ring[i].token == slotptr && g_retired_ring[i].generation == gen) {
                found = g_retired_ring[i].claim_count;
                break;
            }
        }
        pthread_mutex_unlock(&g_ownership_mutex);
        return found;
    }
    idx = token ? kolt_token_retired_index(token) : -1;
    return (idx >= 0 && !kolt_token_is_live_ptr(token))
               ? g_retired_ring[idx].claim_count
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
static int kolt_token_presented_ownership_gen_matches(void *slotptr, long long gen)
{
    int idx = kolt_ownership_index_locked(slotptr);
    return idx >= 0 && g_ownership[idx].generation == gen;
}

int kolt_clr_token_ownership_try_resume(void *token)
{
    int idx;
    int ret;
    long long seq;
    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_RESUME_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld \n",
                       seq, token, dslot, dgen);
                fflush(stdout);
                pthread_mutex_unlock(&g_ownership_mutex);
                return -1;
            }
            token = slotptr;
        }
    }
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
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld \n",
                       seq, token, dslot, dgen);
                fflush(stdout);
                pthread_mutex_unlock(&g_ownership_mutex);
                return -1;
            }
            token = slotptr;
        }
    }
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
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_TEARDOWN_WAIT_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld \n",
                       seq, token, dslot, dgen);
                fflush(stdout);
                pthread_mutex_unlock(&g_ownership_mutex);
                return -1;
            }
            token = slotptr;
        }
    }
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
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_RESUME_RELEASE_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld \n",
                       seq, token, dslot, dgen);
                fflush(stdout);
                pthread_mutex_unlock(&g_ownership_mutex);
                return 0;
            }
            token = slotptr;
        }
    }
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
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                pthread_mutex_unlock(&g_ownership_mutex);
                return -1;
            }
            token = slotptr;
        }
    }
    idx = token ? kolt_ownership_index_locked(token) : -1;
    state = idx >= 0 ? g_ownership[idx].state : -1;
    pthread_mutex_unlock(&g_ownership_mutex);
    return state;
}

void *kolt_clr_last_token(void)
{
    if (!g_last_token) {
        return 0;
    }
    return kolt_token_encode_handle((void *)g_last_token);
}

int kolt_clr_token_result(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->result : 0;
}

int kolt_clr_token_done(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->done : 0;
}

int kolt_clr_token_claim_count(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->claim_count : 0;
}

int kolt_clr_token_child_done(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->child_done : 0;
}

void *kolt_clr_token_child(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->child : NULL;
}

void *kolt_clr_token_parent(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->parent : NULL;
}

int kolt_clr_token_outcome_ready(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->outcome_ready : -1;
}

int kolt_clr_token_yield_acked(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->yield_acked : -1;
}

int kolt_clr_token_claim_origin(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->claim_origin : -1;
}

int kolt_clr_token_resume_count(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->resume_count : -1;
}

int kolt_clr_token_release(void *token)
{
    int claim_count = 0;
    int result = 0;
    long long generation = -1;
    int released = 0;
    int live_n = 0;
    int retired_n = 0;
    int retained_n = 0;
    void *slotptr = token;
    int dslot;
    long long dgen = -1;
    int is_handle = kolt_token_decode_handle(token, &dslot, &dgen);
    if (is_handle) {
        slotptr = (void *)&g_token_pool[dslot];
        generation = dgen;
    }
    if (token) {
        pthread_mutex_lock(&g_ownership_mutex);
        {
            int idx2 = kolt_token_live_index(slotptr);
            if (idx2 >= 0 && (!is_handle || g_live_records[idx2].generation == dgen)) {
                struct KoltOpToken *live = (struct KoltOpToken *)slotptr;
                claim_count = live->claim_count;
                result = live->result;
                generation = g_live_records[idx2].generation;
                kolt_token_registry_retire(slotptr, claim_count, result, generation);
                if ((void *)g_last_token == slotptr) {
                    g_last_token = 0;
                }
                g_token_release_calls++;
                released = 1;
            }
        }
        live_n = g_live_count;
        retired_n = g_retired_count;
        retained_n = g_ownership_count;
        pthread_mutex_unlock(&g_ownership_mutex);
    }
    if (!released) {
        printf("TOKEN_RELEASE token=%p generation=%lld ret=0 calls=%lld note=not_live_no_deref live=%d retired=%d ownership_active=%d ownership_retained=%d\n",
               token, generation, g_token_release_calls,
               live_n, retired_n, kolt_bridge_ownership_active_count(), retained_n);
        fflush(stdout);
        return 0;
    }
    printf("TOKEN_RELEASE token=%p generation=%lld ret=1 calls=%lld claim=%d result=%d live=%d retired=%d ownership_active=%d ownership_retained=%d\n",
           token, generation, g_token_release_calls, claim_count, result,
           live_n, retired_n, kolt_bridge_ownership_active_count(), retained_n);
    fflush(stdout);
    return 1;
}

void kolt_clr_resume_trace(int stage, void *token)
{
    struct KoltOpToken *t;
    int dslot;
    long long dgen;
    if (kolt_token_decode_handle(token, &dslot, &dgen)) {
        printf("RESUME_TRACE stage=%d token=%p stale_generation_handle=1 presented_generation=%lld osTid=%d\n",
               stage, token, dgen, kolt_os_tid());
        fflush(stdout);
        return;
    }
    t = (struct KoltOpToken *)token;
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

void kolt_clr_coro_probe_before(void *token)
{
    struct KoltOpToken *t;
    int dslot;
    long long dgen;
    if (kolt_token_decode_handle(token, &dslot, &dgen)) {
        printf("CORO_PROBE_BEFORE stale_generation_handle=1 token=%p presented_generation=%lld tid=%d\n",
               token, dgen, kolt_os_tid());
        fflush(stdout);
        return;
    }
    t = (struct KoltOpToken *)token;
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
    struct KoltOpToken *t;
    int dslot;
    long long dgen;
    if (kolt_token_decode_handle(token, &dslot, &dgen)) {
        printf("CORO_PROBE_AFTER stale_generation_handle=1 token=%p presented_generation=%lld tid=%d\n",
               token, dgen, kolt_os_tid());
        fflush(stdout);
        return;
    }
    t = (struct KoltOpToken *)token;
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
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->before_tid : -1;
}

int kolt_clr_token_after_tid(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->after_tid : -1;
}

int kolt_clr_token_a_tid(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->a_tid : -1;
}

int kolt_clr_token_before_seq(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->before_seq : -1;
}

int kolt_clr_token_after_seq(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->after_seq : -1;
}

int kolt_clr_token_a_alive_at_after(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->a_alive_at_after : -1;
}

int kolt_clr_token_fault_kind(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->fault_kind : -1;
}

int kolt_clr_token_fault_code(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->fault_code : -1;
}

int kolt_clr_token_outcome_kind(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->fault_kind : -1;
}

int kolt_clr_token_outcome_code(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->fault_code : -1;
}

int kolt_clr_token_cancel_flag(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return live ? live->cancel_flag : -1;
}

int kolt_clr_token_cancel_code(void *token)
{
    struct KoltOpToken *live = kolt_token_live_for_presented(token, 0);
    return (live && live->cancel_flag) ? live->fault_code : 0;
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

/* Step 39 lifecycle observability (pointer-value only). */
long long kolt_clr_bridge_live_token_count(void) { return kolt_bridge_live_count(); }
long long kolt_clr_bridge_retired_token_count(void) { return kolt_bridge_retired_count(); }
long long kolt_clr_bridge_ownership_retained_count(void) { return kolt_bridge_ownership_retained_count(); }
long long kolt_clr_bridge_ownership_active_count(void) { return kolt_bridge_ownership_active_count(); }
long long kolt_clr_bridge_token_pool_slots(void) { return KOLT_TOKEN_POOL_SLOTS; }
long long kolt_clr_bridge_token_generation_seq(void)
{
    long long n;
    pthread_mutex_lock(&g_ownership_mutex);
    n = g_token_generation_seq;
    pthread_mutex_unlock(&g_ownership_mutex);
    return n;
}
int kolt_clr_token_generation(void *token)
{
    return (int)kolt_token_generation_of(token);
}
