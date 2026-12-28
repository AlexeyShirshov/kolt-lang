#!/usr/bin/env python3
"""Exploratory stability probe (not a formal scenario run): repeat the
late-cancel host run 5 times against the step5 fixture and record the
cancel rc / callback result / exit for each. Log: logs/probe-late-repeat.log
"""
import hashlib
import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
HOST = os.path.join(ROOT, "build", "host")
FIXTURE = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step5/build/input.txt"
LOG = os.path.join(ROOT, "logs", "probe-late-repeat.log")
lines = []
src_sha = hashlib.sha256(open(os.path.join(ROOT, "src", "host.cpp"), "rb").read()).hexdigest()
lines.append(f"probe_late_repeat host={HOST} source_sha256={src_sha} fixture={FIXTURE}")
ok = 0
for i in range(1, 6):
    p = subprocess.run([HOST, FIXTURE, "--late-cancel-read"], capture_output=True, text=True, timeout=60)
    kv = {}
    for line in p.stdout.splitlines():
        if "=" in line and not line.startswith("EVENT"):
            k, _, v = line.partition("=")
            kv.setdefault(k.strip(), v.strip())
    good = (p.returncode == 0 and kv.get("CANCEL_RC") == "-16" and kv.get("CANCEL_ACCEPTED") == "0"
            and kv.get("READ_CALLBACK_COUNT") == "1" and kv.get("READ_CALLBACK_RESULT") == "20"
            and kv.get("RESULT") == "OK" and kv.get("ORDER_OK") == "1")
    ok += 1 if good else 0
    lines.append(f"repeat={i} exit={p.returncode} CANCEL_RC={kv.get('CANCEL_RC')} CANCEL_ACCEPTED={kv.get('CANCEL_ACCEPTED')} READ_CALLBACK_RESULT={kv.get('READ_CALLBACK_RESULT')} RESULT={kv.get('RESULT')} ORDER_OK={kv.get('ORDER_OK')} good={1 if good else 0}")
lines.append(f"repeats_good={ok}/5 overall_exit={0 if ok == 5 else 1}")
os.makedirs(os.path.dirname(LOG), exist_ok=True)
with open(LOG, "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
print(f"log={LOG}")
