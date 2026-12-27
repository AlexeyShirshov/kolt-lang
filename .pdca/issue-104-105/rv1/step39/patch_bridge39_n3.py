#!/usr/bin/env python3
"""Step 39 corrective fix 2 (n=3) bridge patch (recorded).
Completes the generation-aware boundary on read/query paths:
- kolt_token_generation_of for handle form returns the generation
  only on an exact record match (live/retired/ownership); a stale
  handle after natural slot reuse returns -1 instead of the
  current generation (pointer/internal form unchanged);
- kolt_clr_token_is_retired handle form returns -1 on generation
  mismatch (live 0 / retired-with-this-generation 1 / stale -1);
- ownership stale-refusal traces no longer print the record
  generation (no current-generation disclosure in logs from a
  stale presentation); the now-unused record-gen helper is removed.
State-changing protections from fix 1 are unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/bridge/bridge.c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    n=t.count(old); assert n==cnt,(n,old[:200]); t=t.replace(old,new,cnt)

rep(""" * try/release-resume, traces/coroutine probes after a successful
 * resolve) keep their existing pointer-keyed behavior.
 */""",
""" * try/release-resume, traces/coroutine probes after a successful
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
 */""")

rep("""static long long kolt_token_generation_of(void *token)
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
    }""",
"""static long long kolt_token_generation_of(void *token)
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
    }""")
rep("""    if (gen < 0) {
        i = kolt_ownership_index_locked(token);
        if (i >= 0) {
            gen = g_ownership[i].generation;
        }
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return gen;""",
"""    if (gen < 0) {
        i = kolt_ownership_index_locked(token);
        if (i >= 0) {
            gen = g_ownership[i].generation;
        }
    }
    if (is_handle_gen && gen != presented_gen) {
        gen = -1;
    }
    pthread_mutex_unlock(&g_ownership_mutex);
    return gen;""")

rep("""        pthread_mutex_unlock(&g_ownership_mutex);
        return found;
    }
    if (kolt_token_is_live_ptr(token)) {""",
"""        pthread_mutex_unlock(&g_ownership_mutex);
        return found ? 1 : -1;
    }
    if (kolt_token_is_live_ptr(token)) {""")

for funcname in ("OWNERSHIP_RESUME_STALE_REFUSED", "OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED",
                 "OWNERSHIP_TEARDOWN_WAIT_STALE_REFUSED", "OWNERSHIP_RESUME_RELEASE_STALE_REFUSED"):
    # each print: format ends with record_generation=%lld and arg kolt_token_presented_record_gen(slotptr)
    old_frag = 'record_generation=%lld\\n",\n                       seq, token, dslot, dgen, kolt_token_presented_record_gen(slotptr))'
    assert funcname in t, funcname
# remove record_generation from the four stale-refused prints (identical arg tails)
old_tail = 'record_generation=%lld\\n",\n                       seq, token, dslot, dgen, kolt_token_presented_record_gen(slotptr))'
assert t.count(old_tail)==4, t.count(old_tail)
t=t.replace(old_tail, '\\n",\n                       seq, token, dslot, dgen)')
# formats still contain the label text only in the removed tail; ensure no record_generation remains
assert "record_generation=%lld" not in t
rep("""static long long kolt_token_presented_record_gen(void *slotptr)
{
    int idx = kolt_ownership_index_locked(slotptr);
    return idx >= 0 ? g_ownership[idx].generation : -1;
}

""", "")

open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_bridge39_n3 OK pre_sha={pre} post_sha={sha(P)} size={os.path.getsize(P)}")
