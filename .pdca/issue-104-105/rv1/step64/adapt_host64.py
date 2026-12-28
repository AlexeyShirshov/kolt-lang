#!/usr/bin/env python3
"""Adapt step63 host (byte-identical in step64) to step64: add mode
faultmig only. faultmig takes the accepted plain-fault ack-first path
(faultMode: ack stage5 deferred -> 3 loop dispatches while Pending ->
HOST_FAULTING_GATE FaultPending() 31031 -> CLR continuation on a
distinct thread-pool thread B via the native C ABI trampoline ->
same frame resumes on B, probe_after TID B != probe_before TID A,
A alive, fault extraction on B) and credits it as fault-path
migration: new _faultExtractOsTid field recorded in the fault-code
callback (invoked from the resumed segment on B), an explicit
faultmig probe_after Expect (distinct continuation thread + fault
extraction thread == probe_after TID), and faultMig/faultExtractOsTid
RESULT fields. All other modes unchanged."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step64/host/Program.cs"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# 1 header comment (before the after paragraph)
rep("""//   after : same ack-first ordering with CompletePending(35) -- the""",
"""//   faultmig : fault-path migration (step 64) -- the plain-fault
//           ack-first ordering credited for A->B transfer: the
//           generated coroutine suspends on loop-owner A (probe_before
//           TID A), yield is acknowledged (stage5 deferred, loop
//           progress while Pending), only then the SAME task is
//           faulted (FaultPending, code 31031); its CLR continuation
//           runs on a distinct thread-pool thread B (fixture TCS with
//           RunContinuationsAsynchronously), calls the native C ABI
//           trampoline (stage1/stage6 origin=1), and the SAME frame
//           resumes on B -- probe_after, the first resume-segment
//           instruction inside the generated coroutine, records
//           TID B != A with A still alive -- where the fault branch
//           extracts the terminal fault exactly once (recorded
//           faultExtractOsTid == probe_after TID) and the native
//           caller receives exactly one fault (kind=2, code=31031).
//   after : same ack-first ordering with CompletePending(35) -- the""")
# 2 fault extract osTid field + assignment
rep("""    private static long _faultExtractCount;""",
"""    private static long _faultExtractCount;
    private static int _faultExtractOsTid = -1;""")
rep("""            _lastFaultCode = code;""",
"""            _lastFaultCode = code;
            _faultExtractOsTid = OsTid();""")
# 3 mode + usage
rep("""        return m == "fault" || m == "faultdiag" || m == "faultbefore" || m == "faultinline" || m == "after";""",
"""        return m == "fault" || m == "faultdiag" || m == "faultbefore" || m == "faultinline" || m == "faultmig" || m == "after";""")
rep("""            Console.Error.WriteLine("usage: FaultHost <fault|faultdiag|faultbefore|faultinline|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""",
"""            Console.Error.WriteLine("usage: FaultHost <fault|faultdiag|faultbefore|faultinline|faultmig|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""")
# 4 continuationEnter_before_completion expectation includes faultmig
rep("""            if (mode == "fault" || mode == "faultdiag" || mode == "faultbefore" || mode == "after")""",
"""            if (mode == "fault" || mode == "faultdiag" || mode == "faultbefore" || mode == "faultmig" || mode == "after")""")
# 5 faultMig bool; faultMode includes it (gate FaultPending, fault checks, bridges, reprobe)
rep("""            bool faultMode = mode == "fault";""",
"""            bool faultMig = mode == "faultmig";
            bool faultMode = mode == "fault" || faultMig;""")
# 6 probe_after branch: explicit faultmig distinctness + extraction-thread binding
rep("""            else if (inlineFault)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid == _continuationOsTid,
                    $"faultinline probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} expected registration/ack thread A (inline publication and ack-claim resume on the same thread, same frame)");
            }
            else
            {""",
"""            else if (inlineFault)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid == _continuationOsTid,
                    $"faultinline probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} expected registration/ack thread A (inline publication and ack-claim resume on the same thread, same frame)");
            }
            else if (faultMig)
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid && probeAfterTid == _faultExtractOsTid && _faultExtractOsTid != callingOsTid,
                    $"faultmig probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} faultExtractOsTid={_faultExtractOsTid} expected distinct continuation thread B (fault-path migration: in-coroutine probe_after on B and fault extraction on B, thread A distinct)");
            }
            else
            {""")
# 7 RESULT fields
rep("""inlineGateRet={_inlineGateRet} continuationResult={_lastContinuationResult}");""",
"""inlineGateRet={_inlineGateRet} faultMig={(faultMig ? 1 : 0)} faultExtractOsTid={_faultExtractOsTid} continuationResult={_lastContinuationResult}");""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted host faultmig; size",os.path.getsize(P))
