#!/usr/bin/env python3
import os, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
LOGS=WT+"/.pdca/issue-104-105/rv1/step38/logs"
def fld(line,key):
    m=re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None
EXPECTED = {
    "await-completed": dict(read=1, isc=1, result=1, release=1, register=0, isfaulted=0, iscanceled=0,
                            tokencreate=1, tokenrelease=1, allocroots=1, releasecount=1, registers=0, cont=0,
                            genmn=1, protomn=7, cbloop=4, cbpool=0, conttid=0),
    "await-pending": dict(read=1, isc=1, result=1, release=1, register=1, isfaulted=1, iscanceled=1,
                          tokencreate=1, tokenrelease=1, allocroots=1, releasecount=1, registers=1, cont=1,
                          genmn=2, protomn=9, cbloop=3, cbpool=4, conttid=1),
    "obtain-completed": dict(read=1, isc=0, result=0, release=0, register=0, isfaulted=0, iscanceled=0,
                             tokencreate=0, tokenrelease=0, allocroots=1, releasecount=1, registers=0, cont=0,
                             genmn=1, protomn=0, cbloop=1, cbpool=0, conttid=0),
    "obtain-pending": dict(read=1, isc=0, result=0, release=0, register=0, isfaulted=0, iscanceled=0,
                           tokencreate=0, tokenrelease=0, allocroots=1, releasecount=1, registers=0, cont=0,
                           genmn=1, protomn=0, cbloop=1, cbpool=0, conttid=0),
}
for mode,exp in EXPECTED.items():
    bad=0
    for i in range(200):
        p=os.path.join(LOGS,"cost-runs",f"cost-{mode}-{i:03d}.log")
        txt=open(p,encoding="utf-8",errors="replace").read()
        sl=next((ln for ln in txt.splitlines() if ln.startswith("SERIES ")),"")
        bl=next((ln for ln in txt.splitlines() if ln.startswith("BATCH ")),"")
        rl=next((ln for ln in txt.splitlines() if ln.startswith("RESULT=")),"")
        def F(line,k): return fld(line,k)
        pairs=[(sl,"confirmed","1"),(sl,"warmupConfirmed","30"),(sl,"peakLiveRoots","1"),(sl,"liveRootsEnd","0"),(sl,"idleSnapshotDeltaBytes","0"),(sl,"cbOnLoopThreadDelta",str(exp["cbloop"])),(sl,"cbOnPoolThreadDelta",str(exp["cbpool"])),(sl,"continuationDistinctTids",str(exp["conttid"])),(sl,"continuationEnterDelta",str(exp["cont"])),(bl,"bridgeReadDelta",str(exp["read"])),(bl,"bridgeIsCompletedDelta",str(exp["isc"])),(bl,"bridgeResultDelta",str(exp["result"])),(bl,"bridgeReleaseDelta",str(exp["release"])),(bl,"bridgeRegisterDelta",str(exp["register"])),(bl,"bridgeIsFaultedDelta",str(exp["isfaulted"])),(bl,"bridgeIsCanceledDelta",str(exp["iscanceled"])),(bl,"bridgeTokenCreateDelta",str(exp["tokencreate"])),(bl,"bridgeTokenReleaseDelta",str(exp["tokenrelease"])),(bl,"allocRootsDelta",str(exp["allocroots"])),(bl,"releaseCountDelta",str(exp["releasecount"])),(bl,"registersDelta",str(exp["registers"])),(bl,"genManagedToNativeDelta",str(exp["genmn"])),(bl,"protoManagedToNativeDelta",str(exp["prot"+"omn"]))]
        mism=[k for line,k,w in pairs if F(line,k)!=w]
        if not rl.startswith("RESULT=OK "): mism.append("RESULT")
        m=re.search(r"^exit=(\d+)$", txt, re.M)
        if not m or m.group(1)!="0": mism.append("exit")
        if mism:
            bad+=1
            if bad<=3: print(mode,i,"mismatch",mism)
    print(mode,"bad",bad)
