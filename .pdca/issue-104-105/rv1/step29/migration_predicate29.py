#!/usr/bin/env python3
"""Step 29 same-executable migration predicate (evidence helper only).

Usage: migration_predicate29.py <runner-log-file>
Parses the --- stdout --- section of a runner log and applies ONE
predicate (no mode flag): exactly one CORO_PROBE_BEFORE inside the
coroutine on thread A and one CORO_PROBE_AFTER inside the same
coroutine frame/token on distinct thread B, A alive at probe_after,
afterTid == CLR continuation osTid, RESULT fields consistent.
Exit 0 = migration trace accepted; exit 1 = rejected (reason printed).
Applied unchanged to migration traces (expect 0) and to
fastcompleted/obtain control traces (expect 1: they print 42 / handle
without any in-coroutine TID probes).
"""
import re
import sys


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def stdout_of(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
    return m.group(1) if m else text


def migration_ok(out):
    lines = out.splitlines()
    before = [ln for ln in lines if ln.startswith("CORO_PROBE_BEFORE ")]
    after = [ln for ln in lines if ln.startswith("CORO_PROBE_AFTER ")]
    if len(before) != 1 or len(after) != 1:
        return False, f"missing required in-coroutine probes: before={len(before)} after={len(after)} expected=1/1"
    b, a = before[0], after[0]
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    cont = next((ln for ln in lines if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    rl = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    checks = [
        ("same token", fld(b, "token") == fld(a, "token") and fld(b, "token") not in (None, "0x0")),
        ("same child frame", fld(b, "childframe") not in (None, "0x0") and fld(b, "childframe") == fld(a, "childframe")),
        ("seqs 1/1", fld(b, "seq") == "1" and fld(a, "seq") == "1"),
        ("beforeTid is thread A", fld(b, "tid") == fld(a_enter, "osTid") and fld(b, "tid") == fld(b, "a_tid") == fld(a, "a_tid")),
        ("afterTid distinct B", fld(a, "tid") != fld(b, "tid") and fld(a, "distinct") == "1"),
        ("A alive at probe_after", fld(a, "a_alive") == "1"),
        ("afterTid is continuation thread", fld(a, "tid") == fld(cont, "osTid")),
        ("RESULT fields consistent", fld(rl, "beforeTid") == fld(b, "tid") and fld(rl, "afterTid") == fld(a, "tid")
         and fld(rl, "aTid") == fld(b, "tid") and fld(rl, "probeBeforeSeq") == "1"
         and fld(rl, "probeAfterSeq") == "1" and fld(rl, "aAliveAtAfter") == "1"
         and fld(rl, "aAliveAtContinuationEnter") == "1"),
    ]
    for label, ok in checks:
        if not ok:
            return False, f"failed check: {label}"
    return True, "beforeTid=%s afterTid=%s frame=%s token=%s" % (
        fld(b, "tid"), fld(a, "tid"), fld(b, "childframe"), fld(b, "token"))


def main(argv):
    if len(argv) != 2:
        print("usage: migration_predicate29.py <runner-log-file>", file=sys.stderr)
        return 2
    ok, detail = migration_ok(stdout_of(argv[1]))
    print(("PASS " if ok else "FAIL ") + detail + f" trace={argv[1]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
