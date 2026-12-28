#!/usr/bin/env python3
"""Evidence-only Step 55 round 1 harness derivation: copy of the accepted
Step 30 host (before/inline orderings) adapted ONLY to run unchanged
against the Step 55 candidate library: (a) two-channel ack/resume ABI
(void delegate with out payload/outcome, classification by outcome),
(b) 9-argument kolt_clr_set_callbacks with fault/cancel query callbacks
returning 0 (the Step 55 resume segment queries is_canceled/is_faulted
before extraction; the Step 30 host registered only 5 callbacks).
Ordering logic (before: gate before ack; inline: gate inside the
registration callback) and all other Step 30 host behavior unchanged.
Asserts every replacement count."""
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
HP = WT + "/.pdca/issue-104-105/rv1/step55/evidence-round1/host-handoff/Program.cs"

h = open(HP, encoding="utf-8").read()

def rep(old, new, label, cnt=None):
    global h
    n = h.count(old)
    assert n >= 1, (label, n, old[:160])
    if cnt is not None:
        assert n == cnt, (label, n, cnt, old[:160])
    h = h.replace(old, new)

rep("""    private const int DeferredSentinel = int.MinValue + 1; // -2147483647
    private const int RetiredSentinel = int.MinValue;      // -2147483648""",
    """    private const int OutcomeSuccess = 0;
    private const int OutcomeDeferred = 1;
    private const int OutcomeRetired = 2;""", "consts", 1)
rep("    private delegate int ResumeTokenFn(IntPtr token);",
    "    private delegate void ResumeTokenFn(IntPtr token, out int payload, out int outcome);", "delegate", 1)
rep("    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb, IntPtr registerCb);",
    "    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb, IntPtr registerCb, IntPtr isFaultedCb, IntPtr faultCodeCb, IntPtr isCanceledCb, IntPtr cancelCodeCb);", "setcallbacks sig", 1)
rep("    private static int _lastContinuationResult;",
    "    private static int _lastContinuationResult;\n    private static int _lastContinuationOutcome;\n    private static long _faultQueryCount;\n    private static long _cancelQueryCount;", "fields", 1)
# fault/cancel query delegates (return 0: harness tasks are never faulted/canceled)
rep("    private static readonly RegisterCallbackFn RegisterDelegate = OnRegisterContinuationCallback;",
    """    private static readonly RegisterCallbackFn RegisterDelegate = OnRegisterContinuationCallback;
    private static readonly HandleIntCallbackFn IsFaultedDelegate = OnIsFaultedCallback;
    private static readonly HandleIntCallbackFn FaultCodeDelegate = OnFaultCodeCallback;
    private static readonly HandleIntCallbackFn IsCanceledDelegate = OnIsCanceledCallback;
    private static readonly HandleIntCallbackFn CancelCodeDelegate = OnCancelCodeCallback;

    // Step 55 bridge registers 9 callbacks; the Step 30 ordering harness
    // only exercises the success branch, so fault/cancel queries answer 0.
    private static int OnIsFaultedCallback(long id)
    {
        _faultQueryCount++;
        Console.WriteLine($"TASK_IS_FAULTED_QUERY handle={id} ret=0 queries={_faultQueryCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }

    private static int OnFaultCodeCallback(long id)
    {
        Console.WriteLine($"TASK_FAULT_CODE_QUERY handle={id} ret=0 thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }

    private static int OnIsCanceledCallback(long id)
    {
        _cancelQueryCount++;
        Console.WriteLine($"TASK_IS_CANCELED_QUERY handle={id} ret=0 queries={_cancelQueryCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }

    private static int OnCancelCodeCallback(long id)
    {
        Console.WriteLine($"TASK_CANCEL_CODE_QUERY handle={id} ret=0 thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }""", "fault delegates", 1)
rep("        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr, registerPtr);",
    "        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr, registerPtr, Marshal.GetFunctionPointerForDelegate(IsFaultedDelegate), Marshal.GetFunctionPointerForDelegate(FaultCodeDelegate), Marshal.GetFunctionPointerForDelegate(IsCanceledDelegate), Marshal.GetFunctionPointerForDelegate(CancelCodeDelegate));", "setcallbacks call", 1)
rep("        GC.KeepAlive(RegisterDelegate);",
    """        GC.KeepAlive(RegisterDelegate);
        GC.KeepAlive(IsFaultedDelegate);
        GC.KeepAlive(FaultCodeDelegate);
        GC.KeepAlive(IsCanceledDelegate);
        GC.KeepAlive(CancelCodeDelegate);""", "keepalive", 1)
# continuation trampoline
rep("""            int r = _resumeToken(token);
            _lastContinuationResult = r;""",
    """            _resumeToken(token, out int r, out int rOutcome);
            _lastContinuationResult = r;
            _lastContinuationOutcome = rOutcome;""", "cont call", 1)
rep('$"trampoline_result={r} thread={ThreadId} osTid={OsTid()}");',
    '$"trampoline_result={r} trampoline_outcome={rOutcome} thread={ThreadId} osTid={OsTid()}");', "cont log", 2)
rep("            if (r == DeferredSentinel)", "            if (rOutcome == OutcomeDeferred)", "cont deferred", 1)
rep("            else if (r == RetiredSentinel)", "            else if (rOutcome == OutcomeRetired)", "cont retired", 1)
rep('$"CLR_CONTINUATION_RETIRED handle={id} token={Ptr(token)} trampoline_result={r}"',
    '$"CLR_CONTINUATION_RETIRED handle={id} token={Ptr(token)} trampoline_result={r} trampoline_outcome={rOutcome}"', "cont retired log", 1)
# ack vars
rep("            int ackResult = int.MinValue;",
    "            int ackResult = int.MinValue;\n            int ackPayload = -999;\n            int ackOutcome = -999;", "ack vars", 1)
# three ack call sites: after (deferred), before (claims), inline (claims)
n = h.count("ackResult = _ackYield(token);")
assert n == 3, n
h = h.replace("ackResult = _ackYield(token);", "_ackYield(token, out ackPayload, out ackOutcome);\n                ackResult = ackOutcome;")
# adjust indentation-insensitive: before/inline sites had 16 spaces vs 16 too (same block depth) - fine.
rep('$"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} " +',
    '$"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} " +', "ack log", 3)
rep("Expect(ackResult == DeferredSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,",
    "Expect(ackOutcome == OutcomeDeferred && ackPayload == 0 && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,", "ack deferred expect", 1)
rep("expected={DeferredSentinel}/1/0/0 (ack recorded, claim deferred until outcome)",
    "expected={OutcomeDeferred}/payload0/1/0/0 (ack recorded, claim deferred until outcome)", "ack deferred expected", 1)
# deferred continuation expectations (before + inline)
rep("Expect(_lastContinuationResult == DeferredSentinel,",
    "Expect(_lastContinuationOutcome == OutcomeDeferred && _lastContinuationResult == 0,", "deferred cont expect", 2)
# ack-claims expectations (before + inline)
n = h.count("Expect(ackResult == seed + 35,")
assert n == 2, n
h = h.replace("Expect(ackResult == seed + 35,", "Expect(ackOutcome == OutcomeSuccess && ackPayload == seed + 35,")
h = h.replace("expected={seed + 35} (ack path claimed and resumed the suspended frame)",
              "expected={seed + 35} outcome={OutcomeSuccess} (ack path claimed and resumed the suspended frame on the two-channel ABI)")
# deferred-observed logs carry outcome
h = h.replace('$"continuationResult={_lastContinuationResult} thread={ThreadId} osTid={OsTid()}");',
              '$"continuationResult={_lastContinuationResult} continuationOutcome={_lastContinuationOutcome} thread={ThreadId} osTid={OsTid()}");')
# resume observed + expectations
rep('$"continuationResult={_lastContinuationResult} continuationThread={_continuationThread} continuationOsTid={_continuationOsTid} " +',
    '$"continuationResult={_lastContinuationResult} continuationOutcome={_lastContinuationOutcome} continuationThread={_continuationThread} continuationOsTid={_continuationOsTid} " +', "resume observed cont outcome", 1)
rep("Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == seed + 35 && ackResult == DeferredSentinel,",
    "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == seed + 35 && _lastContinuationOutcome == OutcomeSuccess && ackOutcome == OutcomeDeferred && ackPayload == 0,", "after cont expect", 1)
rep("expected=1/1/{seed + 35}/{DeferredSentinel}\");",
    "expected=1/1/{seed + 35}/{OutcomeSuccess} cont, ack {OutcomeDeferred}/payload0\");", "after cont expected", 1)
rep("Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && ackResult == seed + 35,",
    "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationOutcome == OutcomeDeferred && _lastContinuationResult == 0 && ackOutcome == OutcomeSuccess && ackPayload == seed + 35,", "before/inline cont expect", 1)
rep("expected=1/1/{DeferredSentinel}/{seed + 35} (completion deferred, ack claimed)",
    "expected=1/1/deferred-dummy0/{seed + 35} outcome0 ack (completion deferred, ack claimed)", "before/inline cont expected", 1)
# reprobe
rep("            int reprobe = _resumeToken(token);",
    "            _resumeToken(token, out int reprobe, out int reprobeOutcome);", "reprobe call", 1)
rep("Expect(reprobe == seed + 35 && claimAfterReprobe == 1",
    "Expect(reprobe == seed + 35 && reprobeOutcome == OutcomeSuccess && claimAfterReprobe == 1", "reprobe expect", 1)
rep('$"HOST_TRAMPOLINE_REPROBE token={Ptr(token)} second_result={reprobe} claim_after={claimAfterReprobe} resume_count_after={resumeCountAfterReprobe} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} thread={ThreadId} osTid={OsTid()}"',
    '$"HOST_TRAMPOLINE_REPROBE token={Ptr(token)} second_result={reprobe} second_outcome={reprobeOutcome} claim_after={claimAfterReprobe} resume_count_after={resumeCountAfterReprobe} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} thread={ThreadId} osTid={OsTid()}"', "reprobe log", 1)
# bridge counts expectation: step55 resume queries is_canceled+is_faulted once each; step30 host RESULT only tracks 5 counts - keep, but extract expectation stays.
# retired probes (pending + fastcompleted)
rep("""            int retiredResume = _resumeToken(token);
            int retiredAck = _ackYield(token);""",
    """            _resumeToken(token, out int retiredResume, out int retiredResumeOutcome);
            _ackYield(token, out int retiredAckPayload, out int retiredAckOutcome);""", "retired calls", 2)
rep("Expect(retiredResume == RetiredSentinel && retiredAck == RetiredSentinel && retiredClaimBefore == 1 && retiredClaimAfter == 1,",
    "Expect(retiredResumeOutcome == OutcomeRetired && retiredResume == 0 && retiredAckOutcome == OutcomeRetired && retiredAckPayload == 0 && retiredClaimBefore == 1 && retiredClaimAfter == 1,", "retired expect pending", 1)
rep("Expect(retiredResume == RetiredSentinel && retiredAck == RetiredSentinel && retiredClaimBefore == 0 && retiredClaimAfter == 0,",
    "Expect(retiredResumeOutcome == OutcomeRetired && retiredResume == 0 && retiredAckOutcome == OutcomeRetired && retiredAckPayload == 0 && retiredClaimBefore == 0 && retiredClaimAfter == 0,", "retired expect fast", 1)
h = h.replace('cond expected={RetiredSentinel}/{RetiredSentinel}/1/1', 'cond expected=retired/retired/1/1')
# RESULT lines: add outcome fields (pending + fastcompleted share retiredResume/retiredAck field text twice)
rep("ack_result={ackResult} destroys={destroyCount}", "ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} cont_outcome={_lastContinuationOutcome} cont_payload={_lastContinuationResult} destroys={destroyCount}", "pending RESULT ack fields", 1)
n = h.count("retiredResume={retiredResume} retiredAck={retiredAck}")
assert n == 2, n
h = h.replace("retiredResume={retiredResume} retiredAck={retiredAck}",
              "retiredResume={retiredResume} retiredResumeOutcome={retiredResumeOutcome} retiredAck={retiredAckOutcome} retiredAckPayload={retiredAckPayload}")
# remaining mentions are interpolations inside Expect message strings only
h = h.replace("{DeferredSentinel}", "{OutcomeDeferred}").replace("{RetiredSentinel}", "{OutcomeRetired}")
assert "DeferredSentinel" not in h and "RetiredSentinel" not in h, "sentinel names remain"
open(HP, "w", encoding="utf-8", newline="\n").write(h)
print("transform_round1_55 OK")
