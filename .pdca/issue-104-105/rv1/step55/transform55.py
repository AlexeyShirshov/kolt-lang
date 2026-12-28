#!/usr/bin/env python3
"""Step 55 derivation from accepted Step 39 artifacts (copied in):
compiler kolt_async_outcome.py gains separate payload/outcome out-channels
on @kolt_resume_token/@kolt_token_ack_yield (outcome 0 success-result /
1 deferred / 2 retired, payload dummy 0 unless outcome 0, both assigned on
every path, no -2147483647/-2147483648 sentinel returns); host gains the
matching out-delegate, classifies only by outcome, and an optional gate
value for the after mode so seed+value can be the former sentinels as data.
Bridge is byte-identical to accepted Step 39."""
import os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"

def load(p): return open(p, encoding="utf-8").read()
def save(p, t):
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("wrote", p)

def rep(t, old, new, label, cnt=None):
    n = t.count(old)
    assert n >= 1, (label, n, old[:160])
    if cnt is not None:
        assert n == cnt, (label, n, cnt, old[:160])
    return t.replace(old, new)

# ---------- compiler ----------
cp = S55 + "/compiler/kolt_async_outcome.py"
c = load(cp)
c = rep(c, "; ModuleID = 'kolt-step32.cancelawait'", "; ModuleID = 'kolt-step55.asyncoutcome'", "moduleid", 1)
c = rep(c, "and returns the DEFERRED sentinel (-2147483647) without touching the\nframe.",
        "and publishes outcome=1 (deferred) with dummy payload 0 on the\nseparate out-channels without touching the frame.", "doc deferred", 1)
c = rep(c, "returns INT_MIN before ownership, token-field or frame access.",
        "publishes outcome=2 (retired) with dummy payload 0 before ownership,\ntoken-field or frame access.", "doc retired", 1)
c = rep(c, """The internal claim protocol, ramp and resume segments are
unchanged and operate on the resolved struct pointer.
""",
        """The internal claim protocol, ramp and resume segments are
unchanged and operate on the resolved struct pointer.

Step 55: the exported completion/ack entries take two separate out-channels,
``i32* payload_out`` and ``i32* outcome_out``, assigned on EVERY path before
return (entry stores payload=0/outcome=2 first; the claim point overwrites
with outcome=1/payload=0 on deferred and outcome=0/payload=token-result on a
published claim). Outcome codes: 0 = result published in payload_out,
1 = deferred (no result, operation not terminated), 2 = retired refusal
(no result published). No consumer classifies by the numeric payload: the
former deferred/retired sentinel values are ordinary successful payloads.
""", "doc step55", 1)
c = rep(c, 'lines.append("; -2147483647 without touching any frame. The cmpxchg winner (origin")',
        'lines.append("; outcome=1/dummy payload 0 on the out-channels, without touching any frame. The cmpxchg winner (origin")', "comment deferred", 1)
c = rep(c, 'lines.append("; -2147483648). Trace stages via bridge: 1=completion-enter")',
        'lines.append("; outcome=2/dummy payload 0). Trace stages via bridge: 1=completion-enter")', "comment retired", 1)
c = rep(c, 'lines.append("define internal i32 @kolt_token_try_claim_resume(i8* %tok, i32 %origin) {")',
        'lines.append("define internal void @kolt_token_try_claim_resume(i8* %tok, i32 %origin, i32* %payload.out, i32* %outcome.out) {")', "claim sig", 1)
c = rep(c, 'lines.append("  ret i32 -2147483647")',
        'lines.append("  store i32 0, i32* %payload.out, align 4")\n        lines.append("  store i32 1, i32* %outcome.out, align 4")\n        lines.append("  ret void")', "claim deferred ret", 1)
c = rep(c, 'lines.append("  ret i32 %res")',
        'lines.append("  store i32 %res, i32* %payload.out, align 4")\n        lines.append("  store i32 0, i32* %outcome.out, align 4")\n        lines.append("  ret void")', "claim finish ret", 1)
# resume entry
c = rep(c, 'lines.append("define i32 @kolt_resume_token(i8* %hnd) {")',
        'lines.append("define void @kolt_resume_token(i8* %hnd, i32* %payload.out, i32* %outcome.out) {")', "resume sig", 1)
c = rep(c, 'lines.append("; traces stage 12 and returns INT_MIN; unknown/retired (-1)")',
        'lines.append("; traces stage 12 and publishes outcome=2; unknown/retired (-1)")', "resume comment stale", 1)
c = rep(c, 'lines.append("; traces stage 10 and returns INT_MIN. Then publish outcome")',
        'lines.append("; traces stage 10 and publishes outcome=2. Then publish outcome")', "resume comment retired", 1)
# ack entry
c = rep(c, 'lines.append("define i32 @kolt_token_ack_yield(i8* %hnd) {")',
        'lines.append("define void @kolt_token_ack_yield(i8* %hnd) {")'.replace("{", "{").replace("define void @kolt_token_ack_yield(i8* %hnd)", "define void @kolt_token_ack_yield(i8* %hnd, i32* %payload.out, i32* %outcome.out)"), "ack sig", 1)
# entry-init stores for both entries: after each entry label following resolve call insertion point.
# Resume entry label line appears once as 'lines.append("entry:")' many times; use context of resolve call (twice: resume+ack).
n = c.count('lines.append("  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)")')
assert n == 2, n
c = c.replace('lines.append("  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)")',
              'lines.append("  store i32 0, i32* %payload.out, align 4")\n        lines.append("  store i32 2, i32* %outcome.out, align 4")\n        lines.append("  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)")')
# sentinel returns -> ret void (5 sites)
n = c.count('lines.append("  ret i32 -2147483648")')
assert n == 5, n
c = c.replace('lines.append("  ret i32 -2147483648")', 'lines.append("  ret void")')
# claim calls inside entries
c = rep(c, 'lines.append("  %r = call i32 @kolt_token_try_claim_resume(i8* %tok, i32 1)")\n        lines.append("  ret i32 %r")',
        'lines.append("  call void @kolt_token_try_claim_resume(i8* %tok, i32 1, i32* %payload.out, i32* %outcome.out)")\n        lines.append("  ret void")', "claim call resume", 1)
c = rep(c, 'lines.append("  %r = call i32 @kolt_token_try_claim_resume(i8* %tok, i32 2)")\n        lines.append("  ret i32 %r")',
        'lines.append("  call void @kolt_token_try_claim_resume(i8* %tok, i32 2, i32* %payload.out, i32* %outcome.out)")\n        lines.append("  ret void")', "claim call ack", 1)
assert "-2147483648" not in c and 'ret i32 -2147483647' not in c
save(cp, c)

# ---------- host ----------
hp = S55 + "/host/Program.cs"
h = load(hp)
h = rep(h, """    private const int DeferredSentinel = int.MinValue + 1; // -2147483647
    private const int RetiredSentinel = int.MinValue;      // -2147483648""",
        """    private const int OutcomeSuccess = 0;                // result published in payload out-channel
    private const int OutcomeDeferred = 1;               // outcome not ready; dummy payload, operation continues
    private const int OutcomeRetired = 2;                // retired-token refusal; dummy payload, no result""", "host outcome consts", 1)
h = rep(h, "    private delegate int ResumeTokenFn(IntPtr token);",
        "    private delegate void ResumeTokenFn(IntPtr token, out int payload, out int outcome);", "host delegate", 1)
h = rep(h, "    private static int _lastContinuationResult;",
        "    private static int _lastContinuationResult;\n    private static int _lastContinuationOutcome;", "host cont outcome field", 1)
# continuation trampoline call + classification
h = rep(h, """            int r = _resumeToken(token);
            _lastContinuationResult = r;""",
        """            _resumeToken(token, out int r, out int rOutcome);
            _lastContinuationResult = r;
            _lastContinuationOutcome = rOutcome;""", "host cont call", 1)
n = h.count("trampoline_result={r}")
assert n >= 3, n
h = h.replace("trampoline_result={r}", "trampoline_result={r} trampoline_outcome={rOutcome}")
h = rep(h, "            if (r == DeferredSentinel)", "            if (rOutcome == OutcomeDeferred)", "host cont deferred branch", 1)
h = rep(h, "            else if (r == RetiredSentinel)", "            else if (rOutcome == OutcomeRetired)", "host cont retired branch", 1)
# multi-mode (compiled only with MULTI_FIXTURE; kept coherent)
h = rep(h, "                int ack1 = _ackYield(token1);",
        "                _ackYield(token1, out int ack1Payload, out int ack1);", "multi ack1", 1)
h = rep(h, "                int ack2 = _ackYield(token2);",
        "                _ackYield(token2, out int ack2Payload, out int ack2);", "multi ack2", 1)
h = rep(h, "ack_result={ack1} outcome=", "ack_result={ack1} ack_payload={ack1Payload} outcome=", "multi ack1 log", 1)
h = rep(h, "ack_result={ack2} outcome=", "ack_result={ack2} ack_payload={ack2Payload} outcome=", "multi ack2 log", 1)
h = rep(h, "Expect(ack1 == DeferredSentinel && ack2 == DeferredSentinel &&",
        "Expect(ack1 == OutcomeDeferred && ack1Payload == 0 && ack2 == OutcomeDeferred && ack2Payload == 0 &&", "multi ack expect", 1)
h = rep(h, "expected={DeferredSentinel}/{DeferredSentinel}/1/1/0/0/0/0 (BOTH yields acknowledged before any completion gate)",
        "expected={OutcomeDeferred}/{OutcomeDeferred}/1/1/0/0/0/0 (BOTH yields acknowledged before any completion gate; payloads dummy 0)", "multi ack expected", 1)
h = rep(h, """                int retRes1 = _resumeToken(token1);
                int retAck1 = _ackYield(token1);""",
        """                _resumeToken(token1, out int retRes1, out int retRes1Outcome);
                _ackYield(token1, out int retAck1Payload, out int retAck1);""", "multi ret1", 1)
h = rep(h, """                int retRes2 = _resumeToken(token2);
                int retAck2 = _ackYield(token2);""",
        """                _resumeToken(token2, out int retRes2, out int retRes2Outcome);
                _ackYield(token2, out int retAck2Payload, out int retAck2);""", "multi ret2", 1)
h = rep(h, "Expect(retRes1 == RetiredSentinel && retAck1 == RetiredSentinel && retClaim1 == 1\n                    && retRes2 == RetiredSentinel && retAck2 == RetiredSentinel && retClaim2 == 1,",
        "Expect(retRes1Outcome == OutcomeRetired && retRes1 == 0 && retAck1 == OutcomeRetired && retAck1Payload == 0 && retClaim1 == 1\n                    && retRes2Outcome == OutcomeRetired && retRes2 == 0 && retAck2 == OutcomeRetired && retAck2Payload == 0 && retClaim2 == 1,", "multi ret expect", 1)
h = rep(h, "expected={RetiredSentinel}/{RetiredSentinel}/1 twice (no resume/destroy or other use through a retired token, claim snapshots unchanged)",
        "expected={OutcomeRetired}/{OutcomeRetired}/1 twice (no resume/destroy or other use through a retired token, claim snapshots unchanged; payloads dummy 0)", "multi ret expected", 1)
# main ack site
h = rep(h, "            int ackResult = int.MinValue;",
        "            int ackResult = int.MinValue;\n            int ackPayload = int.MinValue;\n            int ackOutcome = -999;", "ack vars", 1)
h = rep(h, "            ackResult = _ackYield(token);",
        "            _ackYield(token, out ackPayload, out ackOutcome);\n            ackResult = ackOutcome;", "ack call", 1)
h = rep(h, '$"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} " +',
        '$"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} " +', "ack log", 1)
h = rep(h, "Expect(ackResult == DeferredSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,",
        "Expect(ackOutcome == OutcomeDeferred && ackPayload == 0 && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,", "ack expect", 1)
h = rep(h, "expected={DeferredSentinel}/1/0/0 (yield acknowledgement proven BEFORE any gate; claim deferred until outcome)",
        "expected={OutcomeDeferred}/payload0/1/0/0 (yield acknowledgement proven BEFORE any gate; claim deferred until outcome)", "ack expected", 1)
# late/own continuation expectations: classify by outcome, payload dummy 0
h = rep(h, "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == RetiredSentinel,\n                    $\"own-teardown continuation enter/after/trampoline={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} expected=1/1/{RetiredSentinel} (the same actual CLR continuation entered exactly once and received the ownership refusal, not a resume result)\");",
        "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationOutcome == OutcomeRetired && _lastContinuationResult == 0,\n                    $\"own-teardown continuation enter/after/trampolinePayload/trampolineOutcome={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{_lastContinuationOutcome} expected=1/1/0/{OutcomeRetired} (the same actual CLR continuation entered exactly once and received the ownership refusal, not a resume result)\");", "own cont expect", 1)
h = rep(h, "Expect(signaled && _continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == RetiredSentinel,\n                    $\"late continuation delivered exactly once signaled/enter/after/trampoline={signaled}/{_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} expected=True/1/1/{RetiredSentinel} (the actual CLR continuation registered before teardown was invoked by the later completion and the trampoline returned the retired refusal, not a resume result)\");",
        "Expect(signaled && _continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationOutcome == OutcomeRetired && _lastContinuationResult == 0,\n                    $\"late continuation delivered exactly once signaled/enter/after/trampolinePayload/trampolineOutcome={signaled}/{_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{_lastContinuationOutcome} expected=True/1/1/0/{OutcomeRetired} (the actual CLR continuation registered before teardown was invoked by the later completion and the trampoline returned the retired refusal, not a resume result)\");", "late cont expect", 1)
# outcome-wait logs carry the outcome channel too
h = h.replace("trampolineResult={_lastContinuationResult}", "trampolineResult={_lastContinuationResult} trampolineOutcome={_lastContinuationOutcome}")
# gate value parameter (after mode else-branch)
h = rep(h, "        int seed = 7;",
        "        int seed = 7;\n        int gateValue = 35;", "gate var", 1)
h = rep(h, """        if (needsSeed && args.Length != 3)
        {
            Console.Error.WriteLine("usage: mode requires a seed argument");
            return 2;
        }""",
        """        if (needsSeed && args.Length < 3)
        {
            Console.Error.WriteLine("usage: mode requires a seed argument");
            return 2;
        }
        if (needsSeed && args.Length > 3 && !(args.Length == 4 && mode == "after" && int.TryParse(args[3], out gateValue)))
        {
            Console.Error.WriteLine("usage: optional gate value only for mode after");
            return 2;
        }""", "gate args", 1)
h = rep(h, "Console.WriteLine($\"HOST_START mode={mode} lib={libPath} seed={seed} thread={ThreadId} osTid={OsTid()}\");",
        "Console.WriteLine($\"HOST_START mode={mode} lib={libPath} seed={seed} gateValue={gateValue} thread={ThreadId} osTid={OsTid()}\");", "host start gate", 1)
# the generic else-branch gate (after success path)
h = rep(h, """            else
            {
                Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.CompletePending(35);
#endif""",
        """            else
            {
                Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} gateValue={gateValue} seed={seed} expectedResult={seed + gateValue} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.CompletePending(gateValue);
#endif""", "gate else", 1)
# success expectations use seed+gateValue in the generic else branch
h = rep(h, "            int expectedReprobe = cancelOutcomeMode ? CancelSentinel : (faultMode ? FaultSentinel : seed + 35);",
        "            int expectedReprobe = cancelOutcomeMode ? CancelSentinel : (faultMode ? FaultSentinel : seed + gateValue);", "expected reprobe", 1)
h = rep(h, "                Expect(tres == seed + 35, $\"pending tokenResult={tres} expected=seed+35={seed + 35}\");",
        "                Expect(tres == seed + gateValue && _lastContinuationOutcome == OutcomeSuccess && _lastContinuationResult == tres, $\"pending tokenResult={tres} expected=seed+gateValue={seed + gateValue} continuationOutcome={_lastContinuationOutcome} continuationPayload={_lastContinuationResult} (success published on the outcome channel; payload value itself never classifies)\");", "pending tres expect", 1)
h = rep(h, "                Expect(_resultExtractCount == 1 && _extractCompletedBefore && _lastExtractedValue == 35,\n                    $\"after extracts={_resultExtractCount} completedBefore={_extractCompletedBefore} extracted={_lastExtractedValue} expected=1/True/35\");",
        "                Expect(_resultExtractCount == 1 && _extractCompletedBefore && _lastExtractedValue == gateValue,\n                    $\"after extracts={_resultExtractCount} completedBefore={_extractCompletedBefore} extracted={_lastExtractedValue} expected=1/True/{gateValue}\");", "after extract expect", 1)
# continuation expectations (cancel/fault/after)
h = rep(h, "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == CancelSentinel && ackResult == DeferredSentinel,",
        "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == CancelSentinel && _lastContinuationOutcome == OutcomeSuccess && ackOutcome == OutcomeDeferred && ackPayload == 0,", "cancel cont expect", 1)
h = rep(h, "expected=1/1/{CancelSentinel}/{DeferredSentinel} (trampoline returned the native canceled outcome; no managed exception crossed the C ABI)",
        "expected=1/1/{CancelSentinel}/{OutcomeDeferred} (trampoline published the native canceled payload with protocol outcome success; no managed exception crossed the C ABI)", "cancel cont expected", 1)
h = rep(h, "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,",
        "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && _lastContinuationOutcome == OutcomeSuccess && ackOutcome == OutcomeDeferred && ackPayload == 0,", "fault cont expect", 1)
h = rep(h, "expected=1/1/{FaultSentinel}/{DeferredSentinel} (trampoline returned the native fault outcome; no managed exception crossed the C ABI)",
        "expected=1/1/{FaultSentinel}/{OutcomeDeferred} (trampoline published the native fault payload with protocol outcome success; no managed exception crossed the C ABI)", "fault cont expected", 1)
h = rep(h, "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == seed + 35 && ackResult == DeferredSentinel,\n                    $\"after continuation enter/after/result={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} ackResult={ackResult} expected=1/1/{seed + 35}/{DeferredSentinel}\");",
        "Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == seed + gateValue && _lastContinuationOutcome == OutcomeSuccess && ackOutcome == OutcomeDeferred && ackPayload == 0,\n                    $\"after continuation enter/after/payload/outcome={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{_lastContinuationOutcome} ackOutcome={ackOutcome} ackPayload={ackPayload} expected=1/1/{seed + gateValue}/{OutcomeSuccess}/{OutcomeDeferred}/0 (payload classified only by the separate outcome channel)\");", "after cont expect", 1)
# reprobe (live second resume: claim loser republishes published result with outcome success)
h = rep(h, "            int reprobe = _resumeToken(token);",
        "            _resumeToken(token, out int reprobe, out int reprobeOutcome);", "reprobe call", 1)
h = rep(h, '$"HOST_TRAMPOLINE_REPROBE token={Ptr(token)} second_result={reprobe} claim_after={claimAfterReprobe} resume_count_after={resumeCountAfterReprobe} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} thread={ThreadId} osTid={OsTid()}"',
        '$"HOST_TRAMPOLINE_REPROBE token={Ptr(token)} second_result={reprobe} second_outcome={reprobeOutcome} claim_after={claimAfterReprobe} resume_count_after={resumeCountAfterReprobe} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} thread={ThreadId} osTid={OsTid()}"', "reprobe log", 1)
h = rep(h, "Expect(reprobe == expectedReprobe && claimAfterReprobe == 1 && resumeCountAfterReprobe == 1 && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1,",
        "Expect(reprobe == expectedReprobe && reprobeOutcome == OutcomeSuccess && claimAfterReprobe == 1 && resumeCountAfterReprobe == 1 && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1,", "reprobe expect", 1)
# retired probes (pending branch): capture counts before/after to prove no resume/destroy/result
h = rep(h, """            int retiredClaimBefore = tokenRetiredClaim(token);
            int retiredResume = _resumeToken(token);
            int retiredAck = _ackYield(token);
            int retiredClaimAfter = tokenRetiredClaim(token);
            Console.WriteLine(
                $"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} ack_result={retiredAck} " +
                $"retired_claim_before={retiredClaimBefore} retired_claim_after={retiredClaimAfter} " +
                $"bridgeTokenRelease={bridgeTokenReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(retiredResume == RetiredSentinel && retiredAck == RetiredSentinel && retiredClaimBefore == 1 && retiredClaimAfter == 1,
                $"retired probe resume/ack/claimBefore/claimAfter={retiredResume}/{retiredAck}/{retiredClaimBefore}/{retiredClaimAfter} expected={RetiredSentinel}/{RetiredSentinel}/1/1 (retired token refused without dereference, claim state unchanged)");""",
        """            int retiredClaimBefore = tokenRetiredClaim(token);
            long contEnterBeforeRetired = _continuationEnterCount + _continuationAfterCount;
            long bridgeRelBeforeRetired = bridgeResultCalls() + bridgeReleaseCalls() + bridgeTokenReleaseCalls();
            _resumeToken(token, out int retiredResume, out int retiredResumeOutcome);
            _ackYield(token, out int retiredAckPayload2, out int retiredAckOutcome);
            int retiredClaimAfter = tokenRetiredClaim(token);
            Console.WriteLine(
                $"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} resume_outcome={retiredResumeOutcome} ack_result={retiredAckOutcome} ack_payload={retiredAckPayload2} " +
                $"retired_claim_before={retiredClaimBefore} retired_claim_after={retiredClaimAfter} destroys_before_after={destroyCount}/{destroyCount} " +
                $"contEnterSum_before_after={contEnterBeforeRetired}/{_continuationEnterCount + _continuationAfterCount} bridgeCounters_before_after={bridgeRelBeforeRetired}/{bridgeResultCalls() + bridgeReleaseCalls() + bridgeTokenReleaseCalls()} " +
                $"bridgeTokenRelease={bridgeTokenReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(retiredResumeOutcome == OutcomeRetired && retiredResume == 0 && retiredAckOutcome == OutcomeRetired && retiredAckPayload2 == 0 && retiredClaimBefore == 1 && retiredClaimAfter == 1
                && contEnterBeforeRetired == _continuationEnterCount + _continuationAfterCount
                && bridgeRelBeforeRetired == bridgeResultCalls() + bridgeReleaseCalls() + bridgeTokenReleaseCalls(),
                $"retired probe resumeOutcome/resumePayload/ackOutcome/ackPayload/claimBefore/claimAfter={retiredResumeOutcome}/{retiredResume}/{retiredAckOutcome}/{retiredAckPayload2}/{retiredClaimBefore}/{retiredClaimAfter} expected={OutcomeRetired}/0/{OutcomeRetired}/0/1/1 with continuation/bridge counters unchanged (retired token refused by protected identity resolution without dereference or state access, no additional resume/destroy/result, claim state unchanged)");""", "pending retired probe", 1)
# RESULT line pending: rename ack fields + add outcomes/payload/gate
h = rep(h, "continuationEnter={_continuationEnterCount} claim={tclaim} origin={torigin} resume_count={tresumeCount} ack_result={ackResult} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredAck={retiredAck} retiredClaim={retiredClaimAfter}",
        "continuationEnter={_continuationEnterCount} claim={tclaim} origin={torigin} resume_count={tresumeCount} ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} cont_outcome={_lastContinuationOutcome} cont_payload={_lastContinuationResult} gateValue={gateValue} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredResumeOutcome={retiredResumeOutcome} retiredAck={retiredAckOutcome} retiredAckPayload={retiredAckPayload2} retiredClaim={retiredClaimAfter}", "pending RESULT", 1)
# fastcompleted retired probe
h = rep(h, """            int retiredResume = _resumeToken(token);
            int retiredAck = _ackYield(token);""",
        """            _resumeToken(token, out int retiredResume, out int retiredResumeOutcome);
            _ackYield(token, out int retiredAckPayload, out int retiredAckOutcome);""", "fast retired call", 1)
h = rep(h, "Expect(retiredResume == RetiredSentinel && retiredAck == RetiredSentinel && retiredClaimBefore == 0 && retiredClaimAfter == 0,\n                $\"fastcompleted retired probe resume/ack/claimBefore/claimAfter={retiredResume}/{retiredAck}/{retiredClaimBefore}/{retiredClaimAfter} expected={RetiredSentinel}/{RetiredSentinel}/0/0\");",
        "Expect(retiredResumeOutcome == OutcomeRetired && retiredResume == 0 && retiredAckOutcome == OutcomeRetired && retiredAckPayload == 0 && retiredClaimBefore == 0 && retiredClaimAfter == 0,\n                $\"fastcompleted retired probe resumeOutcome/resumePayload/ackOutcome/ackPayload/claimBefore/claimAfter={retiredResumeOutcome}/{retiredResume}/{retiredAckOutcome}/{retiredAckPayload}/{retiredClaimBefore}/{retiredClaimAfter} expected={OutcomeRetired}/0/{OutcomeRetired}/0/0/0\");", "fast retired expect", 1)
h = rep(h, "retiredResume={retiredResume} retiredAck={retiredAck} retiredClaim={retiredClaimAfter}\");",
        "retiredResume={retiredResume} retiredResumeOutcome={retiredResumeOutcome} retiredAck={retiredAckOutcome} retiredAckPayload={retiredAckPayload} retiredClaim={retiredClaimAfter}\");", "fast RESULT", 1)
assert "DeferredSentinel" not in h and "RetiredSentinel" not in h, "sentinel names remain"
save(hp, h)

# ---------- inspector csproj ----------
ip = S55 + "/inspector/Step55Inspector.csproj"
i = load(ip)
i = rep(i, "Step39Inspector", "Step55Inspector", "inspector name")
save(ip, i)
print("transform55 OK")
