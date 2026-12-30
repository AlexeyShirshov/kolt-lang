#!/usr/bin/env python3
"""Step 30 handoff predicate (evidence helper only).

Usage: handoff_predicate30.py <mode:after|before|inline> <runner-log-file>
Parses the --- stdout --- section of a runner log and applies the
step-30 invariants for the claimed ordering: genuine suspension with
in-coroutine probes on A, exactly one claimed resume (stage 6) with
the mode's claim origin, exactly one deferred attempt on the other
path (stage 5 in after mode, stage 4 in before/inline modes), resume
only after HOST_YIELD_ACK, one live reprobe refusal (stage 9), token
release followed by two retired refusals (stage 10, INT_MIN), and the
correct seed+35 result. The inline mode additionally requires the
continuation to enter strictly between the bridge register enter/exit
markers, on the registration thread, after a completed=False query.
Exit 0 = trace accepted for the mode; exit 1 = rejected (reason).
Applied unchanged to control traces (fastcompleted/obtain/nocall
with mode=after) they are rejected for missing probes/claim traces.
"""
import re
import sys

DEFERRED = "-2147483647"
RETIRED = "-2147483648"


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def stdout_of(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
    return m.group(1) if m else text


def idx(out, marker):
    return out.find(marker)


def evaluate(mode, out):
    reasons = []
    lines = out.splitlines()
    rl = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not rl.startswith("RESULT=OK "):
        reasons.append("result line is not RESULT=OK")
    before = [ln for ln in lines if ln.startswith("CORO_PROBE_BEFORE ")]
    after = [ln for ln in lines if ln.startswith("CORO_PROBE_AFTER ")]
    if len(before) != 1 or len(after) != 1:
        reasons.append(f"probes before/after={len(before)}/{len(after)} expected=1/1")
        b = before[0] if before else ""
        a = after[0] if after else ""
    else:
        b, a = before[0], after[0]
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    cont = next((ln for ln in lines if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    if fld(b, "token") != fld(a, "token") or fld(b, "token") in (None, "0x0"):
        reasons.append("probe token mismatch")
    if fld(b, "childframe") in (None, "0x0") or fld(b, "childframe") != fld(a, "childframe"):
        reasons.append("probe childframe mismatch")
    if fld(b, "seq") != "1" or fld(a, "seq") != "1":
        reasons.append("probe seqs not 1/1")
    if fld(b, "tid") != fld(a_enter, "osTid"):
        reasons.append("beforeTid is not thread A osTid")
    if fld(a, "a_alive") != "1":
        reasons.append("A not alive at probe_after")
    if fld(rl, "aAliveAtContinuationEnter") != "1":
        reasons.append("A not alive at continuation enter")
    if fld(rl, "beforeTid") != fld(b, "tid") or fld(rl, "afterTid") != fld(a, "tid"):
        reasons.append("RESULT probe tids inconsistent")
    if fld(rl, "probeBeforeSeq") != "1" or fld(rl, "probeAfterSeq") != "1":
        reasons.append("RESULT probe seqs not 1/1")

    def count(marker):
        return out.count(marker)

    if count("RESUME_TRACE stage=6 ") != 1:
        reasons.append(f"claimed stage6 count={count('RESUME_TRACE stage=6 ')} expected=1")
    if count("RESUME_TRACE stage=9 ") != 1:
        reasons.append(f"refused stage9 count={count('RESUME_TRACE stage=9 ')} expected=1 (live reprobe)")
    if count("RESUME_TRACE stage=10 ") != 2:
        reasons.append(f"retired stage10 count={count('RESUME_TRACE stage=10 ')} expected=2 (resume+ack entries)")
    expected_origin = "1" if mode == "after" else "2"
    if fld(rl, "origin") != expected_origin:
        reasons.append(f"RESULT origin={fld(rl, 'origin')} expected={expected_origin} for mode={mode}")
    if fld(rl, "claim") != "1" or fld(rl, "resume_count") != "1":
        reasons.append("RESULT claim/resume_count not 1/1")
    if fld(rl, "retiredResume") != RETIRED or fld(rl, "retiredAck") != RETIRED or fld(rl, "retiredClaim") != "1":
        reasons.append("RESULT retired fields inconsistent")
    if fld(rl, "bridgeRead") != "1" or fld(rl, "bridgeIsCompleted") != "1" or fld(rl, "bridgeResult") != "1" \
            or fld(rl, "bridgeRelease") != "1" or fld(rl, "bridgeRegister") != "1":
        reasons.append("bridge counts not 1/1/1/1/1")
    try:
        seed = int(fld(rl, "seed"))
        if fld(rl, "result") != str(seed + 35):
            reasons.append(f"RESULT result={fld(rl, 'result')} expected seed+35={seed + 35}")
    except (TypeError, ValueError):
        reasons.append("RESULT seed missing/unparseable")
    if count("TASK_RESULT_EXTRACT ") != 1 or "result=35" not in out:
        reasons.append("result extraction not exactly once with 35")
    if count("TASK_QUERY_COMPLETED") != 1:
        reasons.append("is_completed query count != 1")

    ack_i = idx(out, "HOST_YIELD_ACK ")
    claim_i = idx(out, "RESUME_TRACE stage=6 ")
    after_i = idx(out, "CORO_PROBE_AFTER ")
    if ack_i < 0 or claim_i < ack_i or after_i < ack_i:
        reasons.append("claim/probe_after not strictly after HOST_YIELD_ACK")

    if mode == "after":
        if count("RESUME_TRACE stage=5 ") != 1 or count("RESUME_TRACE stage=4 ") != 0:
            reasons.append("after mode deferred traces: expected exactly one stage=5 (ack deferred) and no stage=4")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ", "HOST_GATE_COMPLETED ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"after order violated indices={idxs} markers={order}")
        if fld(next((ln for ln in lines if ln.startswith("HOST_ACK_RETURN")), ""), "ack_result") != DEFERRED:
            reasons.append("after ack_result is not the DEFERRED sentinel")
        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("after probe_after tid is not continuation osTid")
    elif mode == "before":
        if count("RESUME_TRACE stage=4 ") != 1 or count("RESUME_TRACE stage=5 ") != 0:
            reasons.append("before mode deferred traces: expected exactly one stage=4 (completion deferred) and no stage=5")
        order = ["HOST_COMPLETING_GATE_BEFORE_ACK", "HOST_GATE_COMPLETED_BEFORE_ACK",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=4 ", "HOST_DEFERRED_OBSERVED",
                 "HOST_YIELD_ACK ", "RESUME_TRACE stage=6 "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"before order violated indices={idxs} markers={order}")
        if fld(next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED")), ""), "continuationResult") != DEFERRED:
            reasons.append("before continuationResult at deferred observation is not DEFERRED sentinel")
    elif mode == "inline":
        if count("RESUME_TRACE stage=4 ") != 1 or count("RESUME_TRACE stage=5 ") != 0:
            reasons.append("inline mode deferred traces: expected exactly one stage=4 (completion deferred) and no stage=5")
        reg_enter = next((ln for ln in lines if ln.startswith("REGISTER_INLINE_GATE_BEFORE")), "")
        order = ["TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
                 "BRIDGE_ENTER op=register_continuation",
                 "REGISTER_INLINE_GATE_DONE",
                 "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=4 ",
                 "BRIDGE_EXIT op=register_continuation",
                 "CORO_PROBE_BEFORE token=",
                 "HOST_AFTER_YIELD_RETURN",
                 "HOST_YIELD_ACK ",
                 "RESUME_TRACE stage=6 "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"inline order violated indices={idxs} markers={order}")
        if fld(cont, "osTid") != fld(reg_enter, "osTid") or fld(cont, "osTid") in (None, "-1"):
            reasons.append("inline continuation osTid differs from registration thread osTid")
        if idx(out, "BRIDGE_EXIT op=register_continuation") < idx(out, "CLR_CONTINUATION_AFTER_TRAMPOLINE"):
            reasons.append("inline continuation did not complete before registration returned")
    else:
        reasons.append(f"unknown mode {mode!r}")
    return reasons


def main(argv):
    if len(argv) != 3:
        print("usage: handoff_predicate30.py <after|before|inline> <runner-log-file>", file=sys.stderr)
        return 2
    mode, path = argv[1], argv[2]
    reasons = evaluate(mode, stdout_of(path))
    if reasons:
        print(f"FAIL mode={mode} trace={path} reasons={reasons}")
        return 1
    print(f"PASS mode={mode} trace={path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
