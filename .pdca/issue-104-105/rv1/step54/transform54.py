#!/usr/bin/env python3
"""Step 54 successor derivation: from copied Step 53 runner/collector into
run_step54.py / collect_compat54.py with Step 54 identities. Asserts counts."""
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S54 = WT + "/.pdca/issue-104-105/rv1/step54"

def load(p):
    return open(p, encoding="utf-8").read()

def save(p, t):
    open(p, "w", encoding="utf-8").write(t)
    print("wrote", p)

def rep(t, old, new, label):
    n = t.count(old)
    assert n >= 1, (label, n, old[:160])
    return t.replace(old, new)

# Runner was already transformed and saved by the first run of this script
# (asserted there); verify its Step 54 identities instead of re-transforming.
r = load(S54 + "/run_step54.py")
assert "S54" in r and "kolt_lend_guard.py" in r and "LendGuardHost" in r
assert "S53" not in r and "step53" not in r and "LendOutcome" not in r
print("runner already Step 54 (verified)")

k = load(S54 + "/collect_compat54.py")
k = rep(k, "step53", "step54", "compat paths")
k = rep(k, "Step 53 compatibility collector", "Step 54 compatibility collector", "compat title")
save(S54 + "/collect_compat54.py", k)
print("transform54 OK")
