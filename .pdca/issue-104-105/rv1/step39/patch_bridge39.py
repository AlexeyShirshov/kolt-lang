#!/usr/bin/env python3
"""Step 39 bridge lifecycle patch (recorded, deterministic).
Replaces the Step 38 bridge token lifecycle (128-record registries,
per-operation calloc token, single g_released_token guard) with:
 - a fixed pool of 8 token slots (8*88 B static service storage),
   handed out round-robin and zeroed per create;
 - a per-token generation counter (struct field +84, layout stays
   88 bytes) recorded in the live/retired/ownership records;
 - live records removed at release, a bounded 8-entry retired ring
   (FIFO eviction) retaining claim snapshots for pointer-value
   retired probes, ownership records bounded by the 8 pool slots
   and reset on slot reuse (ACTIVE = OPEN/HELD counted separately);
 - token_release decided by live-record lookup by pointer VALUE
   (never dereferences a non-live token; no singleton guard);
 - bridge count/generation getters for host observability.
Generated IR/compiler, callback protocol and ownership gate return
codes are unchanged."""
import hashlib, os, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/bridge/bridge.c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n>=cnt, (n, old[:200])
    t=t.replace(old,new,cnt)
def seg(start,end,new):
    global t
    i=t.index(start); j=t.index(end,i)+len(end)
    t=t[:i]+new+t[j:]

rep("#include <stdlib.h>\n", "#include <stdlib.h>\n#include <string.h>\n")
rep(""" *   kolt_clr_token_create()            -> zeroed opaque token (88 bytes)
 *       Also records the pointer in the bridge live registry.
 *   kolt_clr_token_release(token)      -> removes the pointer from the
 *       live registry, snapshots its claim count into the retired
 *       registry, then frees it. Exactly once.""",
""" *   kolt_clr_token_create()            -> zeroed opaque token (88 bytes)
 *       from the fixed step-39 pool of 8 slots, handed out round-robin;
 *       records pointer+generation in the live registry and (re)opens
 *       the slot's ownership record. No per-operation heap token.
 *   kolt_clr_token_release(token)      -> decided by live-record lookup
 *       by pointer value (a non-live token is never dereferenced):
 *       removes the live record, snapshots claim/result/generation
 *       into the bounded retired ring. Exactly once per live token.""")

header_new = """ * Step 36 ownership gate (isolated prototype, retained): a bridge-side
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
 */"""
seg(" * Step 36 ownership gate", " * tested callback/teardown paths is not claimed.\n */", header_new)

rep("""    int cancel_flag;
};""",
"""    int cancel_flag;
    int generation; /* step 39: +84, the former padding field; the
                       generated offsets (+0..+80) are unchanged and
                       sizeof stays 88 (asserted below) */
};""")

registry_new = """/* Step 39 lifecycle registries (bridge-side identity only; see the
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
"""
i=t.index("/* Live/retired pointer registries"); j=t.index("static long long g_ownership_seq = 0;\n", i)+len("static long long g_ownership_seq = 0;\n")
t=t[:i]+registry_new+t[j:]

helpers_new = """static int kolt_ownership_index_locked(void *token)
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
static long long kolt_token_generation_of(void *token)
{
    int i;
    long long gen = -1;
    if (!token) {
        return -1;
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
        printf("TOKEN_REGISTRY_ERROR ownership_full token=%p generation=%lld\\n",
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

"""
i=t.index("static int kolt_ownership_index_locked"); j=t.index("static int g_a_tid = 0;", i)
t=t[:i]+helpers_new+t[j:]

rep("static void *g_released_token = 0;\n", "")

create_new = """void *kolt_clr_token_create(void)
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
        printf("TOKEN_CREATE_ERROR pool_exhausted live=%d pool_slots=%d\\n",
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
    printf("TOKEN_CREATE token=%p generation=%lld slot=%d calls=%lld live=%d retired=%d ownership_active=%d ownership_retained=%d\\n",
           token, generation, slot, g_token_create_calls, live_n, retired_n,
           kolt_bridge_ownership_active_count(), retained_n);
    fflush(stdout);
    return token;
}
"""
i=t.index("void *kolt_clr_token_create(void)"); j=t.index("\nint kolt_clr_token_is_retired", i)
t=t[:i]+create_new+t[j:]

rep("g_retired_tokens[idx].claim_count", "g_retired_ring[idx].claim_count")

release_new = """int kolt_clr_token_release(void *token)
{
    int claim_count = 0;
    int result = 0;
    long long generation = -1;
    int released = 0;
    int live_n = 0;
    int retired_n = 0;
    int retained_n = 0;
    if (token) {
        pthread_mutex_lock(&g_ownership_mutex);
        if (kolt_token_live_index(token) >= 0) {
            struct KoltOpToken *live = (struct KoltOpToken *)token;
            int idx = kolt_token_live_index(token);
            claim_count = live->claim_count;
            result = live->result;
            generation = g_live_records[idx].generation;
            kolt_token_registry_retire(token, claim_count, result, generation);
            if ((void *)g_last_token == token) {
                g_last_token = 0;
            }
            g_token_release_calls++;
            released = 1;
        }
        live_n = g_live_count;
        retired_n = g_retired_count;
        retained_n = g_ownership_count;
        pthread_mutex_unlock(&g_ownership_mutex);
    }
    if (!released) {
        /* Pointer-value decision only: a non-live (already
         * released, former, or unknown) token is never
         * dereferenced and never affects any live token. */
        printf("TOKEN_RELEASE token=%p generation=%lld ret=0 calls=%lld note=not_live_no_deref live=%d retired=%d ownership_active=%d ownership_retained=%d\\n",
               token, kolt_token_generation_of(token), g_token_release_calls,
               live_n, retired_n, kolt_bridge_ownership_active_count(), retained_n);
        fflush(stdout);
        return 0;
    }
    printf("TOKEN_RELEASE token=%p generation=%lld ret=1 calls=%lld claim=%d result=%d live=%d retired=%d ownership_active=%d ownership_retained=%d\\n",
           token, generation, g_token_release_calls, claim_count, result,
           live_n, retired_n, kolt_bridge_ownership_active_count(), retained_n);
    fflush(stdout);
    return 1;
}
"""
i=t.index("int kolt_clr_token_release(void *token)"); j=t.index("\nvoid kolt_clr_resume_trace", i)
t=t[:i]+release_new+t[j:]

rep("""long long kolt_clr_bridge_cancel_code_calls(void) { return g_cancel_code_calls; }""",
"""long long kolt_clr_bridge_cancel_code_calls(void) { return g_cancel_code_calls; }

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
}""")

# structural assertions
for banned in ["KOLT_TOKEN_REGISTRY_MAX", "g_released_token", "g_live_tokens[", "g_retired_tokens["]:
    assert banned not in t, banned
assert "calloc(1, sizeof(*t))" not in t
assert t.count("KOLT_TOKEN_POOL_SLOTS 8") == 1
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_bridge39 OK pre_sha={pre} post_sha={sha(P)} size={os.path.getsize(P)}")
