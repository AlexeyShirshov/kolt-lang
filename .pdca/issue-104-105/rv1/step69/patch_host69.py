#!/usr/bin/env python3
"""Step 69 host patch: add mode g1reuse to the copied step-39 probe host
(proto/host69/Program.cs only; accepted step-39 host untouched).
g1reuse = stalereuse cycles 1..9 on the actual generated path, plus at
live cycle 9 (gen 9, slot 0): current-identity admission, stale
(gen-1) refusal at every protected entry, re-admission, a concurrent
stale hammer thread while pending, and a post-completion stale station
before cleanup. Each anchor replacement asserts count==1."""
import pathlib, sys

P = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step69/proto/host69/Program.cs")
text = P.read_text(encoding="utf-8")
orig = text

def repl(old, new, label):
    global text
    c = text.count(old)
    print(f"{label}: count={c}")
    if c != 1:
        print(f"ABORT {label} expected 1")
        sys.exit(1)
    text = text.replace(old, new, 1)

# 1 static delegate fields
repl("    private static IntPtrIntFn _ownershipStateFn;\n",
     "    private static IntPtrIntFn _ownershipStateFn;\n"
     "    private static IntPtrIntFn _ownershipTryFn;\n"
     "    private static IntPtrIntFn _ownershipReleaseResumeFn;\n"
     "    private static IntPtrPtrFn _resolveHandleFn;\n",
     "static-fields")

# 2 IsPendingMode
repl('|| m == "own-resume" || m == "own-teardown" || m == "multi" || m == "sequential" || m == "stalereuse";',
     '|| m == "own-resume" || m == "own-teardown" || m == "multi" || m == "sequential" || m == "stalereuse" || m == "g1reuse";',
     "is-pending-mode")

# 3 continuations list skip for g1reuse (like sequential)
repl('        if (_mode != "sequential")\n        {\n            lock (Continuations) { Continuations.Add(continuation); }\n        }',
     '        if (_mode != "sequential" && _mode != "g1reuse")\n        {\n            lock (Continuations) { Continuations.Add(continuation); }\n        }',
     "continuations-skip")

# 4 arg parse for g1reuse
repl("""            _probeKind = args[4];
        }
        else if (needsSeed && args.Length != 3)""",
     """            _probeKind = args[4];
        }
        else if (mode == "g1reuse")
        {
            if (args.Length != 4 || !int.TryParse(args[3], out seqCycles) || seqCycles != 9)
            {
                Console.Error.WriteLine("usage: g1reuse requires <seed> 9");
                return 2;
            }
        }
        else if (needsSeed && args.Length != 3)""",
     "arg-parse-g1reuse")

# 5 new delegate assignments
repl("""            _ownershipStateFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_state"));""",
     """            _ownershipStateFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_state"));
            _ownershipTryFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_try_resume"));
            _ownershipReleaseResumeFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_release_resume"));
            _resolveHandleFn = Marshal.GetDelegateForFunctionPointer<IntPtrPtrFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_resolve_handle"));""",
     "delegate-assignments")

# 6 sequential dispatch includes g1reuse
repl('if (mode == "sequential" || mode == "stalereuse")',
     'if (mode == "sequential" || mode == "stalereuse" || mode == "g1reuse")',
     "seq-dispatch")

# 7 predecessor probe skip for g1reuse (custom station instead)
repl('if (seqPrevToken != IntPtr.Zero && mode != "stalereuse")',
     'if (seqPrevToken != IntPtr.Zero && mode != "stalereuse" && mode != "g1reuse")',
     "prev-probe-skip")

# 8 station 1 + hammer, inserted before the normal ack of cycle 9
station1 = """                    if (mode == "g1reuse" && cycle == 8)
                    {
                        var g1IsRetiredFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                            NativeLibrary.GetExport(lib, "kolt_clr_token_is_retired"));
                        IntPtr curResolve1 = _resolveHandleFn(token);
                        long curGenQ1 = seqTokenGeneration(token);
                        int curOwn1 = _ownershipStateFn(token);
                        int curIsRet1 = g1IsRetiredFn(token);
                        IntPtr curChild1 = tokenChild(token);
                        Console.WriteLine($"G1_CURRENT_ADMIT_1 cycle=9 curToken={Ptr(token)} curGeneration={gen} resolved={Ptr(curResolve1)} resolvedNonNull={curResolve1 != IntPtr.Zero} genQuery={curGenQ1} ownershipState={curOwn1} isRetired={curIsRet1} childViaCurrent={Ptr(curChild1)} childMatchesYield={curChild1 == childHdl} curClaim={tokenClaim(token)} curOutcome={tokenOutcome(token)} curAcked={tokenAcked(token)} curTaskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        long staleGenQ = seqTokenGeneration(seqFirstToken);
                        int staleIsRet = g1IsRetiredFn(seqFirstToken);
                        int staleRetClaim = tokenRetiredClaim(seqFirstToken);
                        int staleOwn = _ownershipStateFn(seqFirstToken);
                        IntPtr staleResolve = _resolveHandleFn(seqFirstToken);
                        int staleTry = _ownershipTryFn(seqFirstToken);
                        int staleClose = _ownershipCloseFn(seqFirstToken);
                        int staleRelRes = _ownershipReleaseResumeFn(seqFirstToken);
                        int staleWait = _ownershipWaitFn(seqFirstToken);
                        int staleTokenRelease = tokenRelease(seqFirstToken);
                        int staleResumeR = _resumeToken(seqFirstToken);
                        int staleAckR = _ackYield(seqFirstToken);
                        Console.WriteLine($"G1_STALE_REFUSE_1 cycle=9 staleToken={Ptr(seqFirstToken)} staleGeneration={seqFirstGen} curToken={Ptr(token)} curGeneration={gen} genQuery={staleGenQ} isRetired={staleIsRet} retiredClaim={staleRetClaim} ownershipState={staleOwn} resolved={Ptr(staleResolve)} tryResume={staleTry} closeForTeardown={staleClose} releaseResume={staleRelRes} waitResumeDone={staleWait} tokenRelease={staleTokenRelease} resume={staleResumeR} ack={staleAckR} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterDone={tokenDone(token)} afterResumeCount={tokenResumeCount(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} curGenQueryAfter={seqTokenGeneration(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        IntPtr curResolve2 = _resolveHandleFn(token);
                        long curGenQ2 = seqTokenGeneration(token);
                        int curOwn2 = _ownershipStateFn(token);
                        Console.WriteLine($"G1_CURRENT_ADMIT_2 cycle=9 curToken={Ptr(token)} curGeneration={gen} resolved={Ptr(curResolve2)} sameResolvedAsAdmit1={curResolve2 == curResolve1} genQuery={curGenQ2} ownershipState={curOwn2} curClaim={tokenClaim(token)} curOutcome={tokenOutcome(token)} curAcked={tokenAcked(token)} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(curResolve1 != IntPtr.Zero && curResolve2 == curResolve1 && curGenQ1 == gen && curGenQ2 == gen && curOwn1 == 0 && curOwn2 == 0 && curIsRet1 == 0 && curChild1 == childHdl
                            && staleGenQ == -1 && staleIsRet == -1 && staleRetClaim == -1 && staleOwn == -1 && staleResolve == IntPtr.Zero && staleTry == -1 && staleClose == -1 && staleRelRes == 0 && staleWait == -1 && staleTokenRelease == 0 && staleResumeR == RetiredSentinel && staleAckR == RetiredSentinel
                            && tokenClaim(token) == 0 && tokenOutcome(token) == 0 && tokenAcked(token) == 0 && tokenDone(token) == 0 && tokenResumeCount(token) == 0
                            && coroIsDone(parentHdl) == 0 && coroIsDone(childHdl) == 0 && QueryStatus(handle) == "WaitingForActivation"
                            && seqLiveFn() == 1 && seqActiveFn() == 1 && seqTokenGeneration(token) == gen,
                            $"g1 station1 cycle=9 current admission vs stale refusal on same slot (curResolve/gen/own/isRet/child={Ptr(curResolve1)}/{curGenQ1}/{curOwn1}/{curIsRet1}/{Ptr(curChild1)}; stale gen/isRet/retClaim/own/resolve/try/close/relRes/wait/release/resume/ack={staleGenQ}/{staleIsRet}/{staleRetClaim}/{staleOwn}/{Ptr(staleResolve)}/{staleTry}/{staleClose}/{staleRelRes}/{staleWait}/{staleTokenRelease}/{staleResumeR}/{staleAckR}) with live gen{gen} operation untouched");
                        const int hammerIters = 300;
                        int[] hammerCounts = new int[16];
                        int hammerTidSeen = -1;
                        var hammerDone = new ManualResetEventSlim(false);
                        IntPtr staleSaved = seqFirstToken;
                        var hammerThread = new Thread(() =>
                        {
                            hammerTidSeen = OsTid();
                            for (int hi = 0; hi < hammerIters; hi++)
                            {
                                if (_resumeToken(staleSaved) == RetiredSentinel) hammerCounts[0]++;
                                if (_ackYield(staleSaved) == RetiredSentinel) hammerCounts[1]++;
                                if (_ownershipTryFn(staleSaved) == -1) hammerCounts[2]++;
                                if (_ownershipCloseFn(staleSaved) == -1) hammerCounts[3]++;
                                if (_ownershipReleaseResumeFn(staleSaved) == 0) hammerCounts[4]++;
                                if (_ownershipWaitFn(staleSaved) == -1) hammerCounts[5]++;
                                if (tokenRelease(staleSaved) == 0) hammerCounts[6]++;
                                if (seqTokenGeneration(staleSaved) == -1) hammerCounts[7]++;
                                if (_ownershipStateFn(staleSaved) == -1) hammerCounts[8]++;
                                if (g1IsRetiredFn(staleSaved) == -1) hammerCounts[9]++;
                                if (tokenRetiredClaim(staleSaved) == -1) hammerCounts[10]++;
                                if (_resolveHandleFn(staleSaved) == IntPtr.Zero) hammerCounts[11]++;
                            }
                            hammerDone.Set();
                        });
                        hammerThread.Name = "g1-stale-hammer";
                        hammerThread.IsBackground = false;
                        hammerThread.Start();
                        bool hammerJoined = hammerDone.Wait(TimeSpan.FromSeconds(60));
                        hammerThread.Join(TimeSpan.FromSeconds(10));
                        Console.WriteLine($"G1_HAMMER cycle=9 iterations={hammerIters} joined={hammerJoined} hammerOsTid={hammerTidSeen} loopOsTid={OsTid()} resumeRefused={hammerCounts[0]} ackRefused={hammerCounts[1]} tryRefused={hammerCounts[2]} closeRefused={hammerCounts[3]} releaseResumeRefused={hammerCounts[4]} waitRefused={hammerCounts[5]} tokenRelease0={hammerCounts[6]} genMinus1={hammerCounts[7]} ownStateMinus1={hammerCounts[8]} isRetiredMinus1={hammerCounts[9]} retiredClaimMinus1={hammerCounts[10]} resolveNull={hammerCounts[11]} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterResumeCount={tokenResumeCount(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} curGenQueryAfter={seqTokenGeneration(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(hammerJoined && hammerTidSeen > 0 && hammerTidSeen != OsTid()
                            && hammerCounts[0] == hammerIters && hammerCounts[1] == hammerIters && hammerCounts[2] == hammerIters && hammerCounts[3] == hammerIters && hammerCounts[4] == hammerIters && hammerCounts[5] == hammerIters && hammerCounts[6] == hammerIters && hammerCounts[7] == hammerIters && hammerCounts[8] == hammerIters && hammerCounts[9] == hammerIters && hammerCounts[10] == hammerIters && hammerCounts[11] == hammerIters
                            && tokenClaim(token) == 0 && tokenOutcome(token) == 0 && tokenAcked(token) == 0 && tokenResumeCount(token) == 0
                            && coroIsDone(parentHdl) == 0 && coroIsDone(childHdl) == 0 && QueryStatus(handle) == "WaitingForActivation"
                            && seqLiveFn() == 1 && seqActiveFn() == 1 && seqTokenGeneration(token) == gen,
                            $"g1 hammer cycle=9 stale presentations from a second thread while live gen{gen} pending (counts={string.Join(",", hammerCounts)} joined={hammerJoined} hammerTid={hammerTidSeen}) with current operation untouched");
                    }
"""
repl("                    int ackResult = _ackYield(token);",
     station1 + "                    int ackResult = _ackYield(token);",
     "station1-hammer")

# 9 post-completion station before destroys
station2 = """                    if (mode == "g1reuse" && cycle == 8)
                    {
                        var g1IsRetiredFn2 = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                            NativeLibrary.GetExport(lib, "kolt_clr_token_is_retired"));
                        int pcResume = _resumeToken(seqFirstToken);
                        int pcAck = _ackYield(seqFirstToken);
                        int pcRelease = tokenRelease(seqFirstToken);
                        int pcClose = _ownershipCloseFn(seqFirstToken);
                        int pcTry = _ownershipTryFn(seqFirstToken);
                        long pcGenQ = seqTokenGeneration(seqFirstToken);
                        int pcOwn = _ownershipStateFn(seqFirstToken);
                        int pcIsRet = g1IsRetiredFn2(seqFirstToken);
                        Console.WriteLine($"G1_STALE_POSTCOMPLETE cycle=9 staleToken={Ptr(seqFirstToken)} staleGeneration={seqFirstGen} curToken={Ptr(token)} curGeneration={gen} resume={pcResume} ack={pcAck} tokenRelease={pcRelease} closeForTeardown={pcClose} tryResume={pcTry} genQuery={pcGenQ} ownershipState={pcOwn} isRetired={pcIsRet} curResult={tokenResult(token)} curClaim={tclaim} curResumeCount={tresumeCount} curDone={tdone} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} curGenQueryAfter={seqTokenGeneration(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(pcResume == RetiredSentinel && pcAck == RetiredSentinel && pcRelease == 0 && pcClose == -1 && pcTry == -1 && pcGenQ == -1 && pcOwn == -1 && pcIsRet == -1
                            && tokenResult(token) == expected && seqLiveFn() == 1 && seqTokenGeneration(token) == gen,
                            $"g1 postcomplete cycle=9 stale refusal after exactly one outcome, before current cleanup (resume/ack/release/close/try/gen/own/isRet={pcResume}/{pcAck}/{pcRelease}/{pcClose}/{pcTry}/{pcGenQ}/{pcOwn}/{pcIsRet}; result={tokenResult(token)} expected={expected})");
                    }
"""
repl("                    int destroyCount = 0;",
     station2 + "                    int destroyCount = 0;",
     "station2-postcomplete")

# 10 RESULT line uses actual mode (sequential unchanged)
repl('mode=sequential cycles={seqCompleted}',
     'mode={mode} cycles={seqCompleted}',
     "result-mode")

if text == orig:
    print("ABORT no change")
    sys.exit(1)
P.write_text(text, encoding="utf-8")
print(f"patched {P} len {len(orig)}->{len(text)}")
