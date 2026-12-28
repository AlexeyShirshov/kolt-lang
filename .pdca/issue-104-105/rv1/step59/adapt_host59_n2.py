#!/usr/bin/env python3
"""Corrective fix 1 for defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end
(first confirmed at n=1/3, no prior fix; n=1 snapshots preserved before this
edit). In gc-own-resume mode the generated resume segment's release
callback no longer frees the rooted handle before the trampoline returns:
it records the request (TASK_RELEASE_CALLBACK_DEFERRED, root still live)
and returns 1; loop-owner A performs the single actual ReleaseHandle
after HOST_OWN_TEARDOWN_JOINED (after trampoline return +
teardown wait/join), before frame/token cleanup. All other modes,
compiler and bridge unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="fcbf4afb549dcb856f8c1604360711cb66c2d5432a3ebd75fd3dbe8a47f2cfe7", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep("    private static int _overlapGcGen2Delta = -1;\n",
"""    private static int _overlapGcGen2Delta = -1;
    // Step 59 corrective fix 1: in gc-own-resume mode the generated
    // release callback only records its request here; the rooted handle
    // is actually freed exactly once by loop-owner A after the
    // trampoline returned and the teardown attempt joined.
    private static bool _gcOverlapHandleDeferred;
""")
rep("""    private static int OnReleaseCallback(long id)
    {
        NoteCallbackThread();
        _bridgeReleaseCallbackCount++;
        int ret = ReleaseHandle(id);""",
"""    private static int OnReleaseCallback(long id)
    {
        NoteCallbackThread();
        _bridgeReleaseCallbackCount++;
        if (_mode == "gc-own-resume")
        {
            // Corrective fix 1 for defect
            // 105-GC-OVERLAP-3/root-release-before-both-attempts-end:
            // the generated resume segment requests the handle release
            // before OWNERSHIP_RESUME_RELEASED, before the trampoline
            // returns, and before the teardown wait ends. Freeing the
            // rooted handle here (n=1) ended the root's lifetime before
            // both attempts ended. Record the request and keep the root
            // alive; A performs the single actual release after join.
            _gcOverlapHandleDeferred = true;
            Console.WriteLine($"TASK_RELEASE_CALLBACK_DEFERRED handle={id} ret=1 deferred=true bridge_release_callbacks={_bridgeReleaseCallbackCount} liveRoots={Table.Count} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 1;
        }
        int ret = ReleaseHandle(id);""")
rep("""                if (gcOverlapMode)
                {
                    Expect(gcCompletedFlag == 1 && gcGen2Delta >= 1 && _ownTeardownReturned == 1,
                        $"gc-overlap teardown joined after GC-inside-overlap callback-wins resume gcCompleted/gcGen2Delta/teardownReturned={gcCompletedFlag}/{gcGen2Delta}/{_ownTeardownReturned} expected=1/>=1/1 (the forced collection completed inside the overlap before the single resume released ownership DONE; teardown returned only after that release and joined before loop-owner cleanup, publishing no second outcome)");
                }""",
"""                if (gcOverlapMode)
                {
                    Expect(gcCompletedFlag == 1 && gcGen2Delta >= 1 && _ownTeardownReturned == 1,
                        $"gc-overlap teardown joined after GC-inside-overlap callback-wins resume gcCompleted/gcGen2Delta/teardownReturned={gcCompletedFlag}/{gcGen2Delta}/{_ownTeardownReturned} expected=1/>=1/1 (the forced collection completed inside the overlap before the single resume released ownership DONE; teardown returned only after that release and joined before loop-owner cleanup, publishing no second outcome)");
                    // Corrective fix 1: BOTH attempts have now ended
                    // (continuationAfter=1: trampoline returned;
                    // ownJoined: teardown wait returned and thread
                    // joined). Perform the single deferred rooted-handle
                    // release here, before frame/token cleanup below.
                    int hrelDeferred = ReleaseHandle(handle);
                    Console.WriteLine($"HOST_GCOVERLAP_HANDLE_RELEASE handle={handle} taskId={ownTaskObjectId} token={Ptr(token)} first={hrelDeferred} deferredCallbackSeen={(_gcOverlapHandleDeferred ? 1 : 0)} joined={ownJoined} closeRet={_ownTeardownRet} ownershipState={ownStateAfterResume} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} liveRoots={Table.Count} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()} loopOwnerOsTid={callingOsTid}");
                    Console.Out.Flush();
                    Expect(hrelDeferred == 1 && ownJoined && _gcOverlapHandleDeferred && _ownTeardownReturned == 1 && _continuationEnterCount == 1 && _continuationAfterCount == 1 && Table.Count == 0 && _releaseCount == 1,
                        $"gc-overlap deferred handle release first/deferredSeen/joined/teardownReturned/continuationEnter/continuationAfter/liveRoots/releaseCount={hrelDeferred}/{(_gcOverlapHandleDeferred ? 1 : 0)}/{ownJoined}/{_ownTeardownReturned}/{_continuationEnterCount}/{_continuationAfterCount}/{Table.Count}/{_releaseCount} expected=1/1/True/1/1/1/0/1 (the rooted Task handle is freed exactly once only after the callback/trampoline returned and the teardown wait/join completed; frame/token cleanup below still runs only after join and last permitted use)");
                }""")
open(P,"w",encoding="utf-8").write(t)
print(f"adapted host n2 pre={pre} post={sha(P)} size={os.path.getsize(P)}")
