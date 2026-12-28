#!/usr/bin/env python3
"""Step 55 evidence round-1 verifier: re-parses the two preservation run
logs (before/inline) and pins candidate/harness identities. Writes
evidence-round1/logs/verify-round1-step55.log. Exit 0 iff all pass."""
import hashlib
import os
import re
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step55"
EV = STEP + "/evidence-round1"
LOGS = EV + "/logs"
checks = []
lines = []


def sha(p):
    if not os.path.isfile(p):
        return "MISSING"
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def check(name, cond, detail=""):
    checks.append((name, bool(cond)))
    lines.append(f"{'PASS' if cond else 'FAIL'} {name} {detail}".rstrip())
    return cond


def pin(path, want, label):
    got = sha(path)
    return check(f"pin-{label}", got == want, f"sha256={got[:16]}… expected={want[:16]}…")


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def result_line(out):
    for ln in out.splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


def line_of(out, prefix):
    return next((ln for ln in out.splitlines() if ln.startswith(prefix)), "")


pin(STEP + "/build/libasyncoutcome.so", "c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a", "candidate-lib")
pin(STEP + "/compiler/kolt_async_outcome.py", "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf", "candidate-compiler")
pin(STEP + "/host/Program.cs", "fce6d23cd07a1dff8809d6bc1be60cd0b4ba4cacfd4ce2825fefa0feb074d7e4", "candidate-host")
pin(STEP + "/observation-step55.md", "5a40eea03cbc9b39ed5c148b10e7953b209ab718128e16c64928a55b8802be9d", "candidate-observation")
pin(STEP + "/check-report-step55-r1.md", "9ad69f435a631b869abba0b16faea4acdebea9bbe5e5fc396c77fe8b5cd1c6fc", "check-r1")
pin(STEP + "/n1-snapshots/status-n1-frozen.md", "87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e", "n1-status-snapshot")
pin(STEP + "/n1-snapshots/do-report-step55-n1.md", "b4ce1fd36a57b5bf4be080a36dfb8076875c923dd42bb61f83facf3339db789a", "n1-do-report-snapshot")
pin(EV + "/host-handoff/Program.cs", "bd6249c48fc800cf126f31c1a07fe01b81ea65ff86ce576546a780c7c3558caa", "harness-host")
pin(EV + "/transform_round1_55.py", "e175831dd51709654d04f58c332280aac5e6d51e7d796d8c83d0c1fd3863845e", "harness-transform")
pin(EV + "/run_round1_55.py", "7200011876763b14c4cce2bc7b9bc2e129cee2e6f390c88e534998dbffd078b4", "round1-runner")
pin(EV + "/fixture-inline/Reader.cs", "f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27", "fixture-inline")
pin(EV + "/fixture-pending/Reader.cs", "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91", "fixture-pending")

check("harness-no-sentinel-names", "DeferredSentinel" not in open(EV + "/host-handoff/Program.cs", encoding="utf-8").read())
check("candidate-binding-match", "match=True" in open(LOGS + "/candidate-binding.log", encoding="utf-8").read()
      and "match=True" in open(LOGS + "/candidate-binding-after.log", encoding="utf-8").read())
check("first-failed-preserved", os.path.isfile(LOGS + "/first-failed/build-host-before.log")
      and os.path.isfile(LOGS + "/first-failed2/build-host-before.log"))


def check_run(logname, mode):
    out = open(LOGS + "/" + logname, encoding="utf-8").read()
    rl = result_line(out)
    tag = mode
    check(f"{tag}-result-ok-42", rl.startswith("RESULT=OK ") and f"mode={mode}" in rl
          and fld(rl, "result") == "42" and fld(rl, "seed") == "7")
    check(f"{tag}-ack-outcome0-payload42", fld(rl, "ack_outcome") == "0" and fld(rl, "ack_payload") == "42")
    check(f"{tag}-cont-deferred-outcome1-dummy0", fld(rl, "cont_outcome") == "1" and fld(rl, "cont_payload") == "0")
    check(f"{tag}-claim-resume-once-origin2", fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2")
    check(f"{tag}-cleanup-once", fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0")
    check(f"{tag}-retired-outcome2", fld(rl, "retiredResumeOutcome") == "2" and fld(rl, "retiredResume") == "0"
          and fld(rl, "retiredAck") == "2" and fld(rl, "retiredAckPayload") == "0")
    check(f"{tag}-stage4-deferred-present", "RESUME_TRACE stage=4 " in out and "RESUME_TRACE stage=5 " not in out)
    check(f"{tag}-stage2-result42", fld(line_of(out, "RESUME_TRACE stage=2 "), "result") == "42")
    check(f"{tag}-stage13-retired-x2", out.count("RESUME_TRACE stage=13 ") == 2, str(out.count("RESUME_TRACE stage=13 ")))
    ex = line_of(out, "TASK_RESULT_EXTRACT ")
    check(f"{tag}-extract-once-35", fld(ex, "result") == "35" and out.count("TASK_RESULT_EXTRACT ") == 1)
    check(f"{tag}-continuation-once", out.count("CLR_CONTINUATION_ENTER ") == 1)
    cont = line_of(out, "CLR_CONTINUATION_AFTER_TRAMPOLINE ")
    check(f"{tag}-trampoline-deferred", fld(cont, "trampoline_result") == "0" and fld(cont, "trampoline_outcome") == "1")
    # claim (stage=6) precedes extract (resume segment) in both retained orderings
    i6, ie = out.find("RESUME_TRACE stage=6 "), out.find("TASK_RESULT_EXTRACT ")
    check(f"{tag}-stage6-before-extract", 0 <= i6 < ie, f"{i6}/{ie}")
    # no resume before ack: stage=4 deferred line has resume_count=0 and claim=0
    s4 = line_of(out, "RESUME_TRACE stage=4 ")
    check(f"{tag}-stage4-no-resume", fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0" and fld(s4, "acked") == "0")
    y = line_of(out, "HOST_YIELD_OBSERVED ")
    check(f"{tag}-probe-after-seq1", "probeAfterSeq=1" in rl and "probeBeforeSeq=1" in rl)
    check(f"{tag}-no-check-fail", "CHECK_FAIL" not in out and "Unhandled exception" not in out)
    if mode == "before":
        check("before-yield-pending", fld(y, "taskState") == "Pending" and fld(y, "acked") == "0" and fld(y, "claim") == "0")
        ig = out.find("HOST_GATE_COMPLETED_BEFORE_ACK ")
        ia = out.find("HOST_ACK_RETURN ")
        check("before-gate-before-ack", 0 <= ig < ia, f"{ig}/{ia}")
        check("before-deferred-observed", "HOST_DEFERRED_OBSERVED " in out)
        # continuation ran on a thread distinct from A (pool), ack-path resume on A
        check("before-after-on-A", fld(rl, "afterTid") == fld(rl, "beforeTid") and fld(rl, "aTid") == fld(rl, "afterTid"))
    if mode == "inline":
        check("inline-yield-completed-outcome1", fld(y, "taskState") == "Completed" and fld(y, "outcome") == "1" and fld(y, "acked") == "0")
        ib = out.find("REGISTER_INLINE_GATE_BEFORE ")
        ic = out.find("CLR_CONTINUATION_ENTER ")
        ir = out.find("CONTINUATION_REGISTERED ")
        check("inline-gate-inside-registration", 0 <= ib < ic < ir, f"{ib}/{ic}/{ir}")
        check("inline-deferred-already", "inlineAlready=True" in out)


check_run("run-step55-handoff-before-preservation.log", "before")
check_run("run-step55-handoff-inline-preservation.log", "inline")

npass = sum(1 for _, ok in checks if ok)
lines.insert(0, f"# verify step55 evidence round1 recorded checks={len(checks)}")
with open(LOGS + "/verify-round1-step55.log", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines) + f"\nRESULT {'PASS' if npass == len(checks) else 'FAIL'} {npass}/{len(checks)}\n")
print(f"verify_round1_55 {npass}/{len(checks)} PASS" if npass == len(checks) else f"verify_round1_55 {npass}/{len(checks)} FAIL")
sys.exit(0 if npass == len(checks) else 1)
