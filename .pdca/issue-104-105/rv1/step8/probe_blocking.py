#!/usr/bin/env python3
"""Probe (not candidate evidence for criteria): which fd kinds block on pread?

Writes its log to logs/probe-blocking-step8.log. Each candidate source is
probed in a daemon thread with a bounded join so a blocking pread is
reported as blocked, never hung by the probe.
"""
import errno
import os
import pty
import threading
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, "logs", "probe-blocking-step8.log")
BUILD = os.path.join(ROOT, "build")
os.makedirs(os.path.dirname(LOG), exist_ok=True)
os.makedirs(BUILD, exist_ok=True)
lines = []


def note(s):
    lines.append(s)
    print(s)


def probe_pread(label, fd, timeout=1.5):
    result = {}

    def worker():
        try:
            result["data"] = os.pread(fd, 64, 0)
        except OSError as e:
            result["errno"] = e.errno
            result["error"] = str(e)

    t = threading.Thread(target=worker, daemon=True)
    t0 = time.monotonic()
    t.start()
    t.join(timeout)
    elapsed = time.monotonic() - t0
    if t.is_alive():
        note(f"PROBE {label} outcome=BLOCKED_AFTER_{timeout}s elapsed={elapsed:.3f}")
    else:
        if "data" in result:
            note(f"PROBE {label} outcome=RETURNED len={len(result['data'])} elapsed={elapsed:.3f}")
        else:
            note(f"PROBE {label} outcome=ERROR errno={result.get('errno')} elapsed={elapsed:.3f} error={result.get('error')}")
    return t.is_alive()


# 1. FIFO opened O_RDWR (writer present via same fd) - does pread block waiting data?
fifo = os.path.join(BUILD, "probe.fifo")
if os.path.exists(fifo):
    os.remove(fifo)
os.mkfifo(fifo)
fd = os.open(fifo, os.O_RDWR | os.O_NONBLOCK)
os.set_blocking(fd, True)
probe_pread("fifo_ordwr_pread64", fd)

# 2. PTY slave
try:
    master, slave = pty.openpty()
    probe_pread("pty_slave_pread64", slave)
    os.close(slave)
    os.close(master)
except OSError as e:
    note(f"PROBE pty_slave_pread64 setup_error errno={e.errno}")

# 3. Regular file (control: returns immediately)
reg = os.path.join(BUILD, "probe-input.txt")
with open(reg, "wb") as fh:
    fh.write(b"libuv-host-step2-ok\n")
fd2 = os.open(reg, os.O_RDONLY)
probe_pread("regular_file_pread64", fd2)
os.close(fd2)
os.close(fd)
note("PROBE_DONE")
with open(LOG, "w") as fh:
    fh.write("\n".join(lines) + "\n")
print(f"log={LOG}")
