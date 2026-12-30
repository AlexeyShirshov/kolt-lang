#!/usr/bin/env python3
"""Step 61 host delta on the accepted step31 host (asserted replacements):
mode faultdiag (pending like fault, but the gate calls
Reader.FaultPendingBadMessage()), protected Message read inside
OnFaultCodeCallback (caught-threw -> code 31061 bound to the original
exception type, fallback marker, second exception type/message), and
diag expectations/RESULT fields. The normal fault (31031) and after
success paths are unchanged."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step61/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("// Step 31 managed host + adapter (boundary glue, managed side).",
    "// Step 61 managed host + adapter (boundary glue, managed side; step31 fault protocol plus the faultdiag diagnostic-failure mode).")
rep("    private const int ExpectedFaultCode = 31031;           // controlled fixture exception mapping",
    "    private const int ExpectedFaultCode = 31031;           // controlled fixture exception mapping\n    private const int ExpectedDiagFaultCode = 31061;       // BadMessageException with caught-throwing Message getter (step 61)")
rep('    private static string _lastFaultMessage = "";\n    private static int _lastFaultCode;',
    '    private static string _lastFaultMessage = "";\n    private static string _lastFaultMessageDiag = "";\n    private static string _lastSecondType = "";\n    private static string _lastSecondMessage = "";\n    private static int _lastFaultCode;')
rep('        return m == "fault" || m == "after";',
    '        return m == "fault" || m == "faultdiag" || m == "after";')
# protected Message read in OnFaultCodeCallback
old = """            string innerType = inner == null ? "" : inner.GetType().FullName;
            string innerMessage = inner == null ? "" : inner.Message;
            int code = (innerType == "System.InvalidOperationException"
                        && innerMessage.Contains("kolt-step31-fixture-fault"))
                ? ExpectedFaultCode
                : 31030;
            _faultExtractCount++;
            _lastFaultType = innerType;
            _lastFaultMessage = innerMessage;
            _lastFaultCode = code;"""
new = """            string innerType = inner == null ? "" : inner.GetType().FullName;
            string innerMessage = "";
            string messageDiag = "ok";
            string secondType = "";
            string secondMessage = "";
            if (inner != null)
            {
                try { innerMessage = inner.Message; }
                catch (Exception msgEx)
                {
                    innerMessage = "<message-getter-threw>";
                    messageDiag = "caught-threw";
                    secondType = msgEx.GetType().FullName ?? "";
                    try { secondMessage = msgEx.Message; }
                    catch (Exception) { secondMessage = "<second-message-getter-threw>"; }
                }
            }
            int code = (innerType == "System.InvalidOperationException"
                        && innerMessage.Contains("kolt-step31-fixture-fault"))
                ? ExpectedFaultCode
                : (innerType == "InteropProbe.BadMessageException" && messageDiag == "caught-threw")
                ? ExpectedDiagFaultCode
                : 31030;
            _faultExtractCount++;
            _lastFaultType = innerType;
            _lastFaultMessage = innerMessage;
            _lastFaultMessageDiag = messageDiag;
            _lastSecondType = secondType;
            _lastSecondMessage = secondMessage;
            _lastFaultCode = code;"""
rep(old,new)
rep('''                $"innerType={innerType} innerMessage={innerMessage} faultCode={code} " +''',
    '''                $"innerType={innerType} innerMessage={innerMessage} messageDiag={messageDiag} " +
                $"secondType={secondType} secondMessage={secondMessage} faultCode={code} " +''')
rep('Console.Error.WriteLine("usage: FaultHost <fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");',
    'Console.Error.WriteLine("usage: FaultHost <fault|faultdiag|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");')
rep('            if (mode == "fault" || mode == "after")',
    '            if (mode == "fault" || mode == "faultdiag" || mode == "after")')
rep('            bool faultMode = mode == "fault";',
    '            bool faultMode = mode == "fault";\n            bool diagMode = mode == "faultdiag";')
rep('            int expectedReprobe = faultMode ? FaultSentinel : seed + 35;',
    '            int expectedReprobe = (faultMode || diagMode) ? FaultSentinel : seed + 35;')
# gate branch
rep("""            if (faultMode)
            {
                Console.WriteLine($"HOST_FAULTING_GATE""",
    """            if (faultMode || diagMode)
            {
                Console.WriteLine($"HOST_FAULTING_GATE""")
rep("                cret = Reader.FaultPending();",
    "                cret = diagMode ? Reader.FaultPendingBadMessage() : Reader.FaultPending();")
# expectations branch: insert diag branch before fault branch
old_exp = """            if (faultMode)
            {
                Expect(tres == FaultSentinel, $"fault tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");"""
new_exp = """            if (diagMode)
            {
                Expect(tres == FaultSentinel, $"faultdiag tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");
                Expect(tfaultKind == 2 && tfaultCode == ExpectedDiagFaultCode,
                    $"faultdiag kind/code={tfaultKind}/{tfaultCode} expected=2/{ExpectedDiagFaultCode} (status Faulted of the SAME task; diagnostic failure did not substitute the outcome)");
                Expect(_faultExtractCount == 1 && _lastFaultType == "InteropProbe.BadMessageException" && _lastFaultMessage == "<message-getter-threw>" && _lastFaultMessageDiag == "caught-threw" && _lastSecondType == "System.InvalidOperationException" && _lastSecondMessage == "second-exception-from-Message-getter-step61-diag" && _lastFaultCode == ExpectedDiagFaultCode,
                    $"faultdiag extract count/type/message/diag/second/code={_faultExtractCount}/{_lastFaultType}/{_lastFaultMessage}/{_lastFaultMessageDiag}/{_lastSecondType}/{_lastSecondMessage}/{_lastFaultCode} expected=1/InteropProbe.BadMessageException/<message-getter-threw>/caught-threw/System.InvalidOperationException/second-exception-from-Message-getter-step61-diag/{ExpectedDiagFaultCode}");
                Expect(_resultExtractCount == 0 && bridgeResultCalls() == 0,
                    $"faultdiag result extracts managed/bridge={_resultExtractCount}/{bridgeResultCalls()} expected=0/0 (Task.Result never accessed on the faulted task)");
            }
            else if (faultMode)
            {
                Expect(tres == FaultSentinel, $"fault tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");"""
rep(old_exp,new_exp)
rep("""            if (faultMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,""",
    """            if (faultMode || diagMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,""")
rep("""            if (faultMode)
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 0 && bFaultQ == 1 && bFaultCode == 1 && bRel == 1 && bReg == 1,""",
    """            if (faultMode || diagMode)
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 0 && bFaultQ == 1 && bFaultCode == 1 && bRel == 1 && bReg == 1,""")
rep("faultType={_lastFaultType} faultMessage={_lastFaultMessage}\");",
    "faultType={_lastFaultType} faultMessage={_lastFaultMessage} faultMessageDiag={_lastFaultMessageDiag} faultSecondType={_lastSecondType} faultSecondMessage={_lastSecondMessage}\");")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"host adapted sha256={sha(P)}")
