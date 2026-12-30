#!/usr/bin/env python3
"""Remove the step-7 closure sentence mistakenly appended by a replaceAll to
historical ACT-open segments in Checkpoint lines, then re-append it only at
the ends of the two step-7 Checkpoint lines (30 and 56, 1-based)."""
import sys

PATH = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
SENT = (" Ретроспектива затем припинована дословно (ses_d48e2b761ffeuL4fh9sww5Fi03; "
        "сигнал «Ретроспектива шага 7 завершена»), ACT ЗАКРЫТ принятым этой записью "
        "(completed + Lessons learned + closure одной записью), локальный автокоммит "
        "шага 7 сразу после closure-записи, planner boundary выбирает следующий шаг; "
        "шаг 8 не открыт и не выбран, N не продвигается этим диспетчем.")

lines = open(PATH, encoding="utf-8").read().splitlines()
removed = 0
for i, ln in enumerate(lines):
    c = ln.count(SENT)
    if c:
        removed += c
        lines[i] = ln.replace(SENT, "")
for idx in (29, 55):  # lines 30 and 56 (1-based)
    assert lines[idx].startswith(("Checkpoint:", "Disposition:")), lines[idx][:80]
    lines[idx] = lines[idx] + SENT
open(PATH, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"removed={removed} reappended_at_lines=30,56 total_now={sum(ln.count('Ретроспектива шага 7 завершена') for ln in lines)}")
sys.exit(0 if removed >= 2 else 1)
