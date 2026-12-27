#!/usr/bin/env python3
"""Step 39 corrective n=2 bridge patch (recorded, deterministic).
Generation-aware supported opaque-token boundary:
- host-presented token identity becomes an opaque handle
  (generation<<3 | slot) instead of the raw pool pointer;
  token_create still returns the raw pool struct pointer for the
  generated internal frame protocol, and last_token/register
  forwarding present the encoded handle to managed code;
- new exports kolt_clr_token_resolve_handle / _stale_trace used by
  the generated resume/ack entries (submit with handle, resolve to
  struct only on live generation match, stage-13 refusal before
  ownership/frame access on mismatch);
- every host-presented bridge entry (getters, release, retired
  queries, ownership close/wait/state, generation) validates the
  presented generation against the slot record before any
  dereference/state change; generated-internal pointer-form calls
  keep working unchanged (dual-mode helpers);
- ownership try/release-resume (generated-internal, pointer form)
  normalize handle form too and refuse generation mismatch.
Decision order/return codes for legitimate current identities are
unchanged; retired-probe resume/ack now refuse at resolve (stage
13, INT_MIN) which is the same refusal outcome."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/bridge/bridge.c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    n=t.count(old); assert n>=cnt,(n,old[:200]); t=t.replace(old,new,cnt)

# header corrective paragraph
rep(""" * Retained service storage bounds, independent of cycle count:
 * pool 8*88 B, live records 8, retired ring 8 records, ownership
 * records 8 -- all static, no per-operation heap growth.
 */""",
""" * Retained service storage bounds, independent of cycle count:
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
 */""")

# generation_of: normalize handle to slot pointer for record search
rep("""static long long kolt_token_generation_of(void *token)
{
    int i;
    long long gen = -1;
    if (!token) {
        return -1;
    }""",
"""static long long kolt_token_generation_of(void *token);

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
    printf("RESUME_TRACE stage=13 token=%p stale_generation=1 slot=%d presented_generation=%lld osTid=%d\\n",
           presented, slot, gen, kolt_os_tid());
    fflush(stdout);
}

static long long kolt_token_generation_of(void *token)
{
    int i;
    long long gen = -1;
    if (!token) {
        return -1;
    }
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            token = (void *)&g_token_pool[dslot];
        }
    }""")

# is_retired / retired_claim dual-mode
rep("""int kolt_clr_token_is_retired(void *token)
{
    if (!token || kolt_token_is_live_ptr(token)) {
        return 0;
    }
    return kolt_token_retired_index(token) >= 0 ? 1 : 0;
}""",
"""int kolt_clr_token_is_retired(void *token)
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
        return found;
    }
    if (kolt_token_is_live_ptr(token)) {
        return 0;
    }
    return kolt_token_retired_index(token) >= 0 ? 1 : 0;
}""")
rep("""int kolt_clr_token_retired_claim(void *token)
{
    int idx = token ? kolt_token_retired_index(token) : -1;
    return (idx >= 0 && !kolt_token_is_live_ptr(token))
               ? g_retired_ring[idx].claim_count
               : -1;
}""",
"""int kolt_clr_token_retired_claim(void *token)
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
}""")

# register continuation: present handle to managed callback
rep("""    printf("BRIDGE_ENTER op=register_continuation handle=%lld token=%p calls=%lld register_set=%d\\n",
           handle, token, g_register_calls, g_register_cb != 0);""",
"""    void *presented_token = kolt_token_encode_handle(token);
    printf("BRIDGE_ENTER op=register_continuation handle=%lld token=%p presented_handle=%p calls=%lld register_set=%d\\n",
           handle, token, presented_token, g_register_calls, g_register_cb != 0);""")
rep("    int ret = g_register_cb(handle, token);",
    "    int ret = g_register_cb(handle, presented_token);")

# token_create print handle
rep("""    printf("TOKEN_CREATE token=%p generation=%lld slot=%d calls=%lld live=%d retired=%d ownership_active=%d ownership_retained=%d\\n",
           token, generation, slot, g_token_create_calls, live_n, retired_n,
           kolt_bridge_ownership_active_count(), retained_n);""",
"""    printf("TOKEN_CREATE token=%p handle=%p generation=%lld slot=%d calls=%lld live=%d retired=%d ownership_active=%d ownership_retained=%d\\n",
           token, (void *)(uintptr_t)(((unsigned long long)generation << 3) | (unsigned long long)slot),
           generation, slot, g_token_create_calls, live_n, retired_n,
           kolt_bridge_ownership_active_count(), retained_n);""")

# ownership segment rewrite (try_resume .. ownership_state before last_token)
own_start = t.index("int kolt_clr_token_ownership_try_resume(void *token)")
own_end = t.index("void *kolt_clr_last_token(void)", own_start)
norm_helper = """static int kolt_token_presented_ownership_gen_matches(void *slotptr, long long gen)
{
    int idx = kolt_ownership_index_locked(slotptr);
    return idx >= 0 && g_ownership[idx].generation == gen;
}

static long long kolt_token_presented_record_gen(void *slotptr)
{
    int idx = kolt_ownership_index_locked(slotptr);
    return idx >= 0 ? g_ownership[idx].generation : -1;
}

"""
own_segment = t[own_start:own_end]
# Insert normalization into each ownership function by targeted replaces inside segment.
def orep(old,new):
    global own_segment
    assert own_segment.count(old)==1, (own_segment.count(old), old[:160])
    own_segment = own_segment.replace(old,new,1)
orep("""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        printf("OWNERSHIP_RESUME_UNKNOWN seq=%lld token=%p osTid=%d note=no_control_record\\n",""",
"""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_RESUME_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld record_generation=%lld\\n",
                       seq, token, dslot, dgen, kolt_token_presented_record_gen(slotptr));
                fflush(stdout);
                pthread_mutex_unlock(&g_ownership_mutex);
                return -1;
            }
            token = slotptr;
        }
    }
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        printf("OWNERSHIP_RESUME_UNKNOWN seq=%lld token=%p osTid=%d note=no_control_record\\n",""")
orep("""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        printf("OWNERSHIP_TEARDOWN_CLOSE seq=%lld token=%p osTid=%d result=unknown\\n",""",
"""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld record_generation=%lld\\n",
                       seq, token, dslot, dgen, kolt_token_presented_record_gen(slotptr));
                fflush(stdout);
                pthread_mutex_unlock(&g_ownership_mutex);
                return -1;
            }
            token = slotptr;
        }
    }
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        printf("OWNERSHIP_TEARDOWN_CLOSE seq=%lld token=%p osTid=%d result=unknown\\n",""")
orep("""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx < 0) {
        pthread_mutex_unlock(&g_ownership_mutex);
        return -1;
    }""",
"""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_TEARDOWN_WAIT_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld record_generation=%lld\\n",
                       seq, token, dslot, dgen, kolt_token_presented_record_gen(slotptr));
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
    }""")
orep("""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx >= 0 && g_ownership[idx].state == KOLT_OWNERSHIP_RESUME_HELD) {""",
"""    pthread_mutex_lock(&g_ownership_mutex);
    seq = ++g_ownership_seq;
    {
        int dslot;
        long long dgen;
        if (kolt_token_decode_handle(token, &dslot, &dgen)) {
            void *slotptr = (void *)&g_token_pool[dslot];
            if (!kolt_token_presented_ownership_gen_matches(slotptr, dgen)) {
                printf("OWNERSHIP_RESUME_RELEASE_STALE_REFUSED seq=%lld token=%p slot=%d presented_generation=%lld record_generation=%lld\\n",
                       seq, token, dslot, dgen, kolt_token_presented_record_gen(slotptr));
                fflush(stdout);
                pthread_mutex_unlock(&g_ownership_mutex);
                return 0;
            }
            token = slotptr;
        }
    }
    idx = token ? kolt_ownership_index_locked(token) : -1;
    if (idx >= 0 && g_ownership[idx].state == KOLT_OWNERSHIP_RESUME_HELD) {""")
orep("""    pthread_mutex_lock(&g_ownership_mutex);
    idx = token ? kolt_ownership_index_locked(token) : -1;
    state = idx >= 0 ? g_ownership[idx].state : -1;""",
"""    pthread_mutex_lock(&g_ownership_mutex);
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
    state = idx >= 0 ? g_ownership[idx].state : -1;""")
t = t[:own_start] + norm_helper + own_segment + t[own_end:]

# Segment rewrite: last_token .. set_callbacks (getters, release, traces, probes)
seg_start = t.index("void *kolt_clr_last_token(void)")
seg_end = t.index("void kolt_clr_set_callbacks", seg_start)
new_segment = r"""void *kolt_clr_last_token(void)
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

"""
t = t[:seg_start] + new_segment + t[seg_end:]

for banned in ["g_released_token", "KOLT_TOKEN_REGISTRY_MAX"]:
    assert banned not in t, banned
assert "kolt_clr_token_resolve_handle" in t and "stage=13" in t
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_bridge39_n2 OK pre_sha={pre} post_sha={sha(P)} size={os.path.getsize(P)}")
