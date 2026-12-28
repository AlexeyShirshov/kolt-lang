#!/usr/bin/env python3
"""Executable regression predicate for defect step28-pending-loop-dispatch-absent.

One identical predicate for every case (no mode flag): applied to a single
preserved runner trace log, it requires the owner-loop dispatch that
105-PENDING-1 mandates after yield acknowledgement and before the gate
opens on the same still-pending Task. Input trace is the case.

Checks (all must pass):
  1. trace process exit == 0 and RESULT=OK mode=pending present;
  2. HOST_YIELD_ACK present (handle/token/thread/osTid extracted);
  3. HOST_COMPLETING_GATE present after ACK with the same token;
  4. exactly 3 LOOP_DISPATCH_EXECUTED events, items 1/2/3 in order with
     labels lib-bytes/lib-text/payload-checksum, each on the ACK thread/osTid,
     each taskState=Pending, each positioned between ACK and GATE;
  5. dispatch results bound to the frozen artifact named in the trace argv:
     lib-bytes length/checksum and lib-text line count recomputed from that
     file; payload-checksum weighted value recomputed from the host payload.

Exit 0 = PASS, 1 = FAIL (diagnostics name the failed checks; absence of
dispatch is reported as the specific reason), 2 = usage/parse error.
Evidence-only helper: reads traces/artifacts, builds nothing, runs no candidate.
"""
import ast, hashlib, os, re, sys

PAYLOAD = "kolt-step28-unrelated-work"

def main(argv):
    if len(argv) != 2:
        print("usage: regression_loop_dispatch28.py <trace.log>")
        return 2
    path = argv[1]
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError as e:
        print(f"REGRESSION_PREDICATE=ERROR trace={path} error={e}")
        return 2
    trace_sha = hashlib.sha256(text.encode()).hexdigest()
    failures = []
    def check(label, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'} {label} {detail}".rstrip())
        if not cond:
            failures.append(label)
    m_exit = re.search(r"^exit=(\d+)$", text, re.M)
    check("trace-exit-0", bool(m_exit) and m_exit.group(1) == "0",
          f"exit={m_exit.group(1) if m_exit else 'missing'}")
    check("trace-result-ok", "RESULT=OK mode=pending" in text)
    ack = re.search(r"HOST_YIELD_ACK handle=(\d+) token=(0x[0-9a-f]+) yieldConfirmed=True thread=(\d+) osTid=(\d+)", text)
    check("yield-ack-present", ack is not None)
    gate = re.search(r"HOST_COMPLETING_GATE handle=(\d+) token=(0x[0-9a-f]+)", text)
    check("gate-after-ack-same-token",
          bool(ack and gate) and gate.start() > ack.start() and gate.group(2) == ack.group(2),
          f"ack_token={ack.group(2) if ack else '?'} gate_token={gate.group(2) if gate else '?'}")
    disp = [ln for ln in text.splitlines() if ln.startswith("LOOP_DISPATCH_EXECUTED")]
    if len(disp) != 3:
        check("owner-loop-dispatch-present", False,
              f"missing required owner-loop dispatch: count={len(disp)} expected=3 "
              f"(LOOP_DISPATCH_EXECUTED absent/insufficient between yield ACK and gate)")
    else:
        check("owner-loop-dispatch-present", True, "count=3")
        items = []
        for ln in disp:
            m = re.search(r"item=(\d+) label=(\S+)", ln)
            items.append((m.group(1), m.group(2)) if m else ("?", "?"))
        check("dispatch-items-ordered",
              items == [("1", "lib-bytes"), ("2", "lib-text"), ("3", "payload-checksum")],
              f"items={items}")
        idx_ack = ack.start() if ack else -1
        idx_gate = gate.start() if gate else len(text) + 1
        pos_ok = all(idx_ack < text.find(ln) < idx_gate for ln in disp)
        thr_ok = bool(ack) and all(
            re.search(r"\bthread=" + ack.group(3) + r"\b", ln)
            and re.search(r"\bosTid=" + ack.group(4) + r"\b", ln) for ln in disp)
        pend_ok = all("taskState=Pending" in ln for ln in disp)
        check("dispatch-between-ack-and-gate-on-owner-pending",
              pos_ok and thr_ok and pend_ok and bool(ack),
              f"between={pos_ok} owner_thread={thr_ok} pending={pend_ok}")
        # artifact binding: lib path from trace argv
        lib_path = None
        m_argv = re.search(r"^argv=(.*)$", text, re.M)
        if m_argv:
            try:
                args = ast.literal_eval(m_argv.group(1))
                lib_path = next((a for a in args if isinstance(a, str) and a.endswith("libpendingawait.so")), None)
            except Exception:
                lib_path = None
        bound = False
        detail = "lib_path_from_argv=missing"
        if lib_path and os.path.isfile(lib_path):
            data = open(lib_path, "rb").read()
            weighted = sum((i + 1) * ord(c) for i, c in enumerate(PAYLOAD))
            bound = (f"label=lib-bytes length={len(data)} checksum={sum(data)}" in disp[0]
                     and f"lines={data.count(bytes([10])) + 1}" in disp[1]
                     and f"label=payload-checksum length={len(PAYLOAD)} weighted={weighted}" in disp[2])
            detail = (f"lib={lib_path} sha256={hashlib.sha256(data).hexdigest()} "
                      f"length={len(data)} checksum={sum(data)} lines={data.count(bytes([10])) + 1} weighted={weighted}")
        check("dispatch-results-bound-to-frozen-artifact", bound, detail)
    verdict = "PASS" if not failures else "FAIL"
    print(f"REGRESSION_PREDICATE={verdict} trace={path} sha256={trace_sha} failures={failures}")
    return 0 if not failures else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
