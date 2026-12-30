#!/usr/bin/env python3
"""Step 39 corrective fix-2 (n=3) targeted natural-reuse rerun.
Same six isolated processes as round1-n2, against the n=3 corrected
library (bridge-only fix; compiler/probe harness unchanged, sha
bound in identity.log). New logs go to logs/round1-n3/; n=1 and n=2
evidence under logs/round1/ and logs/round1-n2/ preserved untouched.
Post-fix2 expectations: stale query refuses with -1 (no current
generation/state disclosure), resume/ack/release/close refuse as
in n=2, live cycle 9 completes normally in every process."""
import datetime, hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
LOGS=STEP+"/logs/round1-n3"
BUILD=STEP+"/build/round1-probe-out"
LIB=STEP+"/build/librepeat.so"
PROBE_EXE=BUILD+"/ProbeHost"
HOME=os.path.expanduser("~")
DOTNET=HOME+"/.dotnet/dotnet"
LD_PATH=HOME+"/.local/llvm-14/usr/lib/llvm-14/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
ENV=dict(os.environ); ENV["LD_LIBRARY_PATH"]=LD_PATH
ENV["DOTNET_CLI_TELEMETRY_OPTOUT"]="1"; ENV["DOTNET_NOLOGO"]="1"
FROZEN={
 "compiler/kolt_repeat_native.py":"a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
 "bridge/bridge.c":"b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
 "host/Program.cs":"00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
 "host-sequential/Program.cs":"2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23",
 "round1-probehost/Program.cs":"f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea",
 "build/migrationawait.ll":"09c0e30a3bcab18914e0a069bf9e45b3272f8589698b878d43b9eac44b2284fd",
}
os.makedirs(LOGS,exist_ok=True)
def sha(p):
    if not os.path.isfile(p): return "MISSING"
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for c in iter(lambda: fh.read(1<<20), b""): h.update(c)
    return h.hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def fld(line,key):
    m=re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None
def run(argv,logname,timeout=180,extra=""):
    log=os.path.join(LOGS,logname); start=now()
    try:
        p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,timeout=timeout,env=ENV)
        rc,out,err=p.returncode,p.stdout,p.stderr
    except subprocess.TimeoutExpired as e:
        out=e.stdout.decode() if isinstance(e.stdout,bytes) else (e.stdout or "")
        err=(e.stderr.decode() if isinstance(e.stderr,bytes) else (e.stderr or ""))+"\nTIMEOUT\n"; rc=124
    except FileNotFoundError as e:
        rc,out,err=127,"",f"FileNotFoundError: {e}\n"
    end=now()
    with open(log,"w",encoding="utf-8") as fh:
        fh.write(f"# run {logname}\nrecorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={WT}\nargv={argv!r}\nenv_LD_LIBRARY_PATH={LD_PATH}\n")
        if extra: fh.write(extra if extra.endswith("\n") else extra+"\n")
        fh.write(f"exit={rc}\n--- stdout ---\n{out}")
        if not out.endswith("\n"): fh.write("\n")
        fh.write(f"--- stderr ---\n{err}")
        if err and not err.endswith("\n"): fh.write("\n")
    print(f"{logname}: exit={rc}")
    return rc,out,err

failures=[]
lib_before=sha(LIB)
with open(os.path.join(LOGS,"identity.log"),"w",encoding="utf-8") as fh:
    fh.write(f"# round1-n3 corrected identity inspection recorded_utc={now()}\n")
    for rel,want in FROZEN.items():
        got=sha(os.path.join(STEP,rel)); ok=got==want
        fh.write(f"{rel} sha256={got} expected={want} match={ok}\n")
        if not ok: failures.append(f"identity-{rel}")
    fh.write(f"librepeat.so sha256={lib_before} (dynamic pin from run_step39 fix-2 build; asserted unchanged after runs)\n")
    fh.write(f"n2_lib_expected=7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666 (preserved n=2 traces in logs/round1-n2/ are the read-disclosure regression baseline)\n")
    fh.write(f"n2_logs_preserved=logs/round1-n2/round1-n2-summary.log sha256={sha(STEP+'/logs/round1-n2/round1-n2-summary.log')}\n")
    fh.write(f"n1_logs_preserved=logs/round1/round1-summary.log sha256={sha(STEP+'/logs/round1/round1-summary.log')}\n")

rc,_,_=run([DOTNET,"build",STEP+"/round1-probehost/ProbeHost.csproj","-c","Release","-o",BUILD,"--nologo","-v","q"],
           "build-probehost.log",timeout=300,extra="probe harness build (source unchanged since n=2; loads fix-2 librepeat.so at runtime)")
if rc!=0 or not os.path.isfile(PROBE_EXE): failures.append("build-probehost")

RUNS=[("stale-query",7),("stale-query",1000),("stale-resume",7),("stale-ack",7),("stale-release",7),("stale-close",7)]
summary=[]
for kind,seed in RUNS:
    logname=f"run-{kind}-seed{seed}.log"
    rc,out,err=run([PROBE_EXE,"stalereuse",LIB,str(seed),"9",kind],logname,timeout=120,
                   extra=f"evidence round1-n3 targeted process on fix-2 library sha256={lib_before}: saved cycle-1 handle (gen1) presented at live cycle 9 (gen9, same slot naturally) via probe kind={kind}; post-fix2 expectation refusal (query -1 no disclosure) with no state change + normal cycle-9 completion")
    before=next((ln for ln in out.splitlines() if ln.startswith("STALE_BEFORE ")),"")
    probe=next((ln for ln in out.splitlines() if ln.startswith("STALE_QUERY_PROBE ") or ln.startswith("STALE_RESUME_PROBE ") or ln.startswith("STALE_ACK_PROBE ") or ln.startswith("STALE_RELEASE_PROBE ") or ln.startswith("STALE_CLOSE_PROBE ")),"")
    cycle_ok=[ln for ln in out.splitlines() if ln.startswith("SEQ_CYCLE_OK ")]
    cyc9=next((ln for ln in cycle_ok if fld(ln,"cycle")=="9"),"")
    problems=[]
    if rc!=0: problems.append(f"exit={rc}")
    if err!="": problems.append("stderr nonempty")
    if out.count("CHECK_FAIL")!=0: problems.append(f"CHECK_FAIL x{out.count('CHECK_FAIL')}")
    if fld(before,"savedGeneration")!="1" or fld(before,"curGeneration")!="9": problems.append("saved/cur generation != 1/9")
    if fld(before,"samePointerAsSaved")!="False": problems.append("saved/cur handles unexpectedly equal")
    try:
        _sv=int(fld(before,"savedToken"),16); _cv=int(fld(before,"curToken"),16)
        if (_sv & 7) != (_cv & 7) or (_sv >> 3) != 1 or (_cv >> 3) != 9: problems.append("saved/cur handles not same-slot generations 1/9")
    except Exception:
        problems.append("handle parse failed")
    if fld(before,"savedGenObserved")!="-1": problems.append(f"stale generation query disclosed observed={fld(before,'savedGenObserved')}")
    if fld(before,"genMatchesSaved")!="False": problems.append("genMatchesSaved not False")
    if len(cycle_ok)!=9: problems.append(f"SEQ_CYCLE_OK={len(cycle_ok)} expected=9")
    exp_result="50" if seed==7 else "1043"
    if fld(cyc9,"result")!=exp_result: problems.append("cycle9 result=%s expected=%s" % (fld(cyc9,'result'), exp_result))
    if fld(cyc9,"origin")!="1": problems.append(f"cycle9 origin={fld(cyc9,'origin')}")
    if kind=="stale-query":
        if fld(probe,"observedGeneration")!="-1": problems.append(f"query observedGeneration={fld(probe,'observedGeneration')}")
        if fld(probe,"isRetired")!="-1": problems.append(f"query isRetired={fld(probe,'isRetired')}")
        if fld(probe,"generationMatchesSaved")!="False": problems.append("query genMatchesSaved")
    elif kind=="stale-resume":
        if fld(probe,"result")!="-2147483648": problems.append(f"resume result={fld(probe,'result')}")
        if fld(probe,"afterOutcome")!="0" or fld(probe,"afterAcked")!="0" or fld(probe,"afterClaim")!="0": problems.append("resume mutated cycle9 state")
        if "stage=13" not in out: problems.append("no stage13 trace")
    elif kind=="stale-ack":
        if fld(probe,"result")!="-2147483648": problems.append(f"ack result={fld(probe,'result')}")
        if fld(probe,"afterAcked")!="0" or fld(probe,"afterOutcome")!="0": problems.append("ack mutated cycle9 state")
        if "stage=13" not in out: problems.append("no stage13 trace")
    elif kind=="stale-release":
        if fld(probe,"result")!="0": problems.append(f"release result={fld(probe,'result')}")
        if fld(probe,"afterLiveTokens")!="1": problems.append("release changed live count")
    elif kind=="stale-close":
        if fld(probe,"result")!="-1": problems.append(f"close result={fld(probe,'result')}")
        if fld(probe,"afterOwnershipState")!="0" or fld(probe,"ownershipActiveAfter")!="1": problems.append("close changed ownership state")
    summary.append((kind,seed,rc,before,probe,cyc9,len(cycle_ok),problems))
    if problems: failures.append(f"{kind}-seed{seed}:{problems[:2]}")

lib_after=sha(LIB)
if lib_after!=lib_before: failures.append("lib changed during round1-n3")
with open(os.path.join(LOGS,"round1-n3-summary.log"),"w",encoding="utf-8") as fh:
    fh.write(f"# round1-n3 targeted evidence summary recorded_utc={now()}\n")
    fh.write(f"librepeat_sha256={lib_before} unchanged_during_runs={lib_after==lib_before} after={lib_after}\n")
    fh.write(f"probehost_sha256={sha(STEP+'/round1-probehost/Program.cs')}\n")
    fh.write(f"bridge_sha256={sha(STEP+'/bridge/bridge.c')}\ncompiler_sha256={sha(STEP+'/compiler/kolt_repeat_native.py')}\n")
    for kind,seed,rc,before,probe,cyc9,nok,problems in summary:
        fh.write(f"\n[{kind} seed={seed}] exit={rc} seq_cycle_ok={nok} problems={problems}\nSTALE_BEFORE {before}\nPROBE {probe}\nCYCLE9 {cyc9}\n")
    fh.write(f"\nRESULT={'PASS' if not failures else 'FAIL'} failures={failures}\n")
    fh.write("note: n=2 read-disclosure regression preserved in logs/round1-n2/ (savedGenObserved=9); n=1 interference in logs/round1/; this runner records post-fix2 refusal facts; verdict belongs to CHECK.\n")

print(f"lib_after={lib_after}")
print(f"failures={failures}")
sys.exit(0 if not failures else 1)
