#!/usr/bin/env python3
"""Adapt step32 host (byte-identical in step65) to step65: add mode
cancelmig only. cancelmig takes the accepted step32 cancel ack-first
path (cancelMode: ack stage5 deferred -> 3 loop dispatches while
Pending -> HOST_CANCEL_REQUESTING -> RequestCancelPending() only after
the ack -> same Task terminally Canceled -> CLR continuation on a
distinct thread-pool thread B via the native C ABI trampoline ->
same frame resumes on B, probe_after TID B != probe_before TID A,
A alive, cancel extraction on B) and credits it as cancellation-path
migration: new _cancelExtractOsTid field recorded in the cancel-code
callback (invoked from the resumed segment on B), an explicit
cancelmig probe_after Expect (distinct continuation thread + cancel
extraction thread == probe_after TID), and
cancelMig/cancelExtractOsTid RESULT fields. All other modes unchanged.
Context7 (/dotnet/runtime) consulted before this change: TCS with
RunContinuationsAsynchronously never runs continuations inline on the
completing thread (canInlineContinuations=false, scheduled
asynchronously); TrySetCanceled(token) transitions the Task to
Canceled. Codegraph consulted first for production C# (production
untouched; .pdca prototype outside the production index)."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step65/host/Program.cs"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# 1 header comment (before the fault paragraph)
rep("""//   fault : host acknowledges the yield first (kolt_token_ack_yield""",
"""//   cancelmig: cancellation-path migration (step 65) -- the step-32
//           cancel ack-first ordering credited for A->B transfer: the
//           generated coroutine suspends on loop-owner A (probe_before
//           TID A), yield is acknowledged (stage5 deferred, loop
//           progress while Pending), only then the SAME task is
//           canceled (RequestCancelPending, code 32031); its CLR
//           continuation runs on a distinct thread-pool thread B
//           (fixture TCS with RunContinuationsAsynchronously), calls
//           the native C ABI trampoline (stage1/stage6 origin=1), and
//           the SAME frame resumes on B -- probe_after, the first
//           resume-segment instruction inside the generated coroutine,
//           records TID B != A with A still alive -- where the cancel
//           branch extracts the terminal Canceled state exactly once
//           (recorded cancelExtractOsTid == probe_after TID) and the
//           native caller receives exactly one canceled outcome
//           (kind=3, code=32031), distinct from fault and success.
//   fault : host acknowledges the yield first (kolt_token_ack_yield""")
# 2 cancel extract osTid field + assignment
rep("""    private static long _cancelExtractCount;""",
"""    private static long _cancelExtractCount;
    private static int _cancelExtractOsTid = -1;""")
rep("""            _lastCancelCode = code;""",
"""            _lastCancelCode = code;
            _cancelExtractOsTid = OsTid();""")
# 3 mode + usage
rep("""        return m == "cancel" || m == "fault" || m == "after";""",
"""        return m == "cancel" || m == "cancelmig" || m == "fault" || m == "after";""")
rep("""            Console.Error.WriteLine("usage: CancelHost <cancel|fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""",
"""            Console.Error.WriteLine("usage: CancelHost <cancel|cancelmig|fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""")
# 4 continuationEnter_before_completion expectation includes cancelmig
rep("""            if (mode == "cancel" || mode == "fault" || mode == "after")""",
"""            if (mode == "cancel" || mode == "cancelmig" || mode == "fault" || mode == "after")""")
# 5 cancelMig bool; cancelMode includes it (gate RequestCancelPending, cancel checks, bridges, reprobe)
rep("""            bool cancelMode = mode == "cancel";""",
"""            bool cancelMig = mode == "cancelmig";
            bool cancelMode = mode == "cancel" || cancelMig;""")
# 6 probe_after branch: explicit cancelmig distinctness + extraction-thread binding
rep("""            Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,
                $"probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} continuationOsTid={_continuationOsTid} expected distinct continuation thread (completion-path claim)");""",
"""            if (cancelMig)
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid && probeAfterTid == _cancelExtractOsTid && _cancelExtractOsTid != callingOsTid,
                    $"cancelmig probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} cancelExtractOsTid={_cancelExtractOsTid} expected distinct continuation thread B (cancellation-path migration: in-coroutine probe_after on B and cancel extraction on B, thread A distinct)");
            }
            else
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,
                    $"probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} continuationOsTid={_continuationOsTid} expected distinct continuation thread (completion-path claim)");
            }""")
# 7 RESULT fields
rep("""cancelExtracts={_cancelExtractCount}");""",
"""cancelExtracts={_cancelExtractCount} cancelMig={(cancelMig ? 1 : 0)} cancelExtractOsTid={_cancelExtractOsTid}");""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted host cancelmig; size",os.path.getsize(P))
