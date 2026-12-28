#!/usr/bin/env python3
import re
from pathlib import Path
text = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step46/runs/run1.log").read_text()
opens = re.findall(r"LEND_OPEN mode=(\w+) buf=0x([0-9A-Fa-f]+) token=(\d+) len=(\d+)", text)
closes = re.findall(r"LEND_CLOSE mode=(\w+) buf=0x([0-9A-Fa-f]+) token=(\d+)", text)
deny_w = re.findall(r"LEND_DENY_WRITE buf=0x([0-9A-Fa-f]+) token=(\d+) reason=([\w-]+)", text)
deny_r = re.findall(r"LEND_DENY_READ buf=0x([0-9A-Fa-f]+) token=(\d+) reason=([\w-]+)", text)
deny_a = re.findall(r"LEND_DENY_ACQUIRE mode=(\w+) buf=0x([0-9A-Fa-f]+) len=(\d+) reason=([\w-]+)", text)
print("opens", opens)
print("closes", closes)
print("deny_w", deny_w, [(int(t), r) for _, t, r in deny_w])
print("deny_r", deny_r, [(int(t), r) for _, t, r in deny_r])
print("deny_a", deny_a, [(m_, r) for m_, _, _, r in deny_a])
print("opens_ok", [(m_, int(t)) for m_, _, t, _ in opens])
print("closes_ok", [(m_, int(t)) for m_, _, t in closes])
print("len_check", all(int(o[3]) == 8 for o in opens))
print("len_check_verifier", all(int(ln) == 8 for _, ln in [(a, b) for a, b in [(o[3], o[3]) for o in opens]]))
