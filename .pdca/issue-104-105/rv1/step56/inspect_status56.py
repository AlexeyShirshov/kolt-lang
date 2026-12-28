#!/usr/bin/env python3
import pathlib
t = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md").read_text(encoding="utf-8")
for needle in [
    "шаг 56 authorized NOT opened;",
    "56 → basis:",
    "105-EARLY-PAYLOAD-1..3 по plan-step56-boundary.md",
    "Phase: DO   Cycle: 55",
    "Current step: 56 (authorized, NOT opened by outgoing Step 55 writer",
    "planned successor locator .pdca/issue-104-105/rv1/step56/",
    "step56/ (planned successor locator",
]:
    print(f"NEEDLE {needle!r} count={t.count(needle)}")
    i = t.find(needle)
    if i >= 0:
        print(t[max(0,i-200):i+700].replace("\n", "\\n"))
        print("---")
