#!/usr/bin/env python3
"""Verifier instrumentation fix (step35): the pristine step34 check
host-late-no-destroy-or-deref-after-completion scoped its segment from
HOST_LATE_GATE_COMPLETED to 'bool signaled;'. Step35 inserts the gcMode
block between the late block and that point, and the gc block legitimately
reads live token fields while live -- so the segment must end at the
late block's end ('else if (gcMode)'). Candidate host/compiler/bridge/IR
unchanged; only this verifier scope changes. Applied to verify_step35.py
after the preserved first pass (logs/first-failed/)."""
import hashlib, pathlib
P = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step35/verify_step35.py")
t = P.read_text(encoding="utf-8")
old = '_seg_after = host[_i_gd:host.find("bool signaled;", _i_gd)] if _i_gd >= 0 else ""'
new = ('_seg_end = host.find("else if (gcMode)", _i_gd)\n'
       'if _seg_end < 0:\n'
       '    _seg_end = host.find("bool signaled;", _i_gd)\n'
       '_seg_after = host[_i_gd:_seg_end] if _i_gd >= 0 and _seg_end > _i_gd else ""')
if old not in t:
    assert new.splitlines()[0] in t, "neither old nor fixed segment found"
    print("already fixed sha256=" + hashlib.sha256(P.read_bytes()).hexdigest())
    raise SystemExit(0)
P.write_text(t.replace(old, new), encoding="utf-8")
print("fixed sha256=" + hashlib.sha256(P.read_bytes()).hexdigest())
