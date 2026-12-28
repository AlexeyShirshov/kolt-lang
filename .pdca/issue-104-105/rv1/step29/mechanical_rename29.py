#!/usr/bin/env python3
import pathlib
base = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step29")
repls = [
    ("step28", "step29"),
    ("Step 28", "Step 29"),
    ("STEP28", "STEP29"),
    ("kolt_pending_native.py", "kolt_migration_native.py"),
    ("pendingawait", "migrationawait"),
    ("libpendingawait.so", "libmigrationawait.so"),
    ("PendingPendingHost", "MigrationPendingHost"),
    ("PendingCompletedHost", "MigrationCompletedHost"),
    ("Step28Inspector", "Step29Inspector"),
    ("plan-step28-boundary.md", "plan-step29-boundary.md"),
    ("step28-pending-loop-dispatch-absent", "step29-migration-absent"),
    ('"pending"', '"migration"'),
    ("canonical pending", "canonical migration"),
    ("pending-summary.log", "migration-summary.log"),
]
for name in ("run_step29.py", "verify_step29.py", "collect_compat29.py"):
    p = base / name
    t = p.read_text(encoding="utf-8")
    orig = t
    for a, b in repls:
        t = t.replace(a, b)
    p.write_text(t, encoding="utf-8")
    print(name, "changed", t != orig, "len", len(orig), "->", len(t))
print("done")
