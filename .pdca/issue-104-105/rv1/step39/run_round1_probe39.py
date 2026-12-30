#!/usr/bin/env python3
"""Step 39 evidence round 1 runner (action repeat-stale-token-natural-reuse).
Builds ONLY the separate probe harness (round1-probehost/) and runs
six isolated targeted processes against the UNCHANGED frozen
library build/librepeat.so (sha256 bound before and after).
No candidate bridge/compiler/host file is modified; no other
candidate runs are repeated. Each process runs cycles 1..9 of the
sequential pending path; at live cycle 9 the saved cycle-1 logical
identity (pointer+generation) is presented through one probe kind:
stale-query (also at seed 1000), stale-resume, stale-ack,
stale-release, stale-close. Exit 0 iff every process recorded the
expected factual evidence shape (this records evidence; it does
not judge 105-REPEAT-3)."""
import datetime, hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
LOGS=STEP+"/logs/round1"
BUILD=STEP+"/build/round1-probe-out"
LIB=STEP+"/build/librepeat.so"
PROBE_EXE=BUILD+"/ProbeHost"
HOME=os.path.expanduser("~")
DOTNET=HOME+"/.dotnet/dotnet"
LD_PATH=HOME+"/.local/llvm-14/usr/lib/llvm-14/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
ENV=dict(os.environ); ENV["LD_LIBRARY_PATH"]=LD_PATH
ENV["DOTNET_CLI_TELEMETRY_OPTOUT"]="1"; ENV["DOTNET_NOLOGO"]="1"
FROZEN={
 "compiler/kolt_repeat_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 "bridge/bridge.c":"12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a",
 "host/Program.cs":"00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
 "host-sequential/Program.cs":"2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23",
 "build/librepeat.so":"e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3",
 "build/migrationawait.ll":"541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b",
 "observation-step39.md":"0a2ce4643a002dd4af5b815e3e432331cf5f8d16a18b696cde7c810c8d212d37",
 "do-report-step39.md":"f5d3dbe3ff0c6325465d5ec706bbf4a2f00617bdfd535fca46e8b4cefff78b3c",
 "check-packet-step39-pending-attestation.md":"f3c537e092dee98062f10b65d6ff0b064e1f8c29d9206957c0703018be2c522d",
 "check-receipt-step39-ready.md":"35bed14fa9962b91323ffe8e2ced3db7c8356aea1af322119ab9bbdf7cecc176",
 "plan-step39-boundary.md":"88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254",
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
with open(os.path.join(LOGS,"identity.log"),"w",encoding="utf-8") as fh:
    fh.write(f"# round1 frozen identity inspection recorded_utc={now()}\n")
    fh.write(f"git_toplevel=/home/alex/sources/kolt-lang-worktrees/issue-104-105\n")
    for rel,want in FROZEN.items():
        p = WT+"/.pdca/issue-104-105/rv1/"+rel if rel=="plan-step39-boundary.md" else os.path.join(STEP,rel)
        got=sha(p); ok=got==want
        fh.write(f"{rel} sha256={got} expected={want} match={ok}\n")
        if not ok: failures.append(f"identity-{rel}")
    fh.write(f"probehost_Program.cs.orig_expected_sha256={FROZEN['host-sequential/Program.cs']} (copy source; patched copy bound by patch_probehost39.py output)\n")
    fh.write(f"librepeat_before_sha256={sha(LIB)}\n")

rc,_,_=run([DOTNET,"build",STEP+"/round1-probehost/ProbeHost.csproj","-c","Release","-o",BUILD,"--nologo","-v","q"],
           "build-probehost.log",timeout=300,extra="probe-only harness build (separate from frozen candidate; loads unchanged librepeat.so at runtime)")
if rc!=0 or not os.path.isfile(PROBE_EXE): failures.append("build-probehost")

RUNS=[
 ("stale-query",7,"query"),
 ("stale-query",1000,"query"),
 ("stale-resume",7,"resume"),
 ("stale-ack",7,"ack"),
 ("stale-release",7,"release"),
 ("stale-close",7,"close"),
]
summary=[]
for kind,seed,_short in RUNS:
    logname=f"run-{kind}-seed{seed}.log"
    rc,out,err=run([PROBE_EXE,"stalereuse",LIB,str(seed),"9",kind],logname,timeout=120,
                   extra=f"evidence round1 targeted process: cycles1..9 sequential pending path on unchanged librepeat.so sha256={FROZEN['build/librepeat.so']}; at live cycle9 present saved cycle-1 logical identity (pointer+generation) via probe kind={kind} only; isolated process per probe kind")
    before=next((ln for ln in out.splitlines() if ln.startswith("STALE_BEFORE ")),"")
    probe=next((ln for ln in out.splitlines() if ln.startswith("STALE_QUERY_PROBE ") or ln.startswith("STALE_RESUME_PROBE ") or ln.startswith("STALE_ACK_PROBE ") or ln.startswith("STALE_RELEASE_PROBE ") or ln.startswith("STALE_CLOSE_PROBE ")),"")
    term=next((ln for ln in out.splitlines() if ln.startswith("STALE_RELEASE_TERMINATED ") or ln.startswith("STALE_CLOSE_TERMINATED ")),"")
    cycle_ok=[ln for ln in out.splitlines() if ln.startswith("SEQ_CYCLE_OK ")]
    problems=[]
    if rc!=0: problems.append(f"exit={rc}")
    if err!="": problems.append("stderr nonempty")
    if out.count("CHECK_FAIL")!=0: problems.append(f"CHECK_FAIL x{out.count('CHECK_FAIL')}")
    if fld(before,"savedGeneration")!="1" or fld(before,"curGeneration")!="9": problems.append("saved/cur generation != 1/9")
    if fld(before,"samePointerAsSaved")!="True": problems.append("saved pointer != cycle9 pointer (natural slot reuse not observed)")
    if fld(before,"savedToken")!=fld(before,"curToken"): problems.append("token values differ")
    if not probe: problems.append("probe line missing")
    expect_cycles = 8 if kind in ("stale-release","stale-close") else 9
    if len(cycle_ok)!=expect_cycles: problems.append(f"SEQ_CYCLE_OK={len(cycle_ok)} expected={expect_cycles}")
    if kind in ("stale-release","stale-close") and not term: problems.append("terminated line missing")
    summary.append((kind,seed,rc,before,probe,term,len(cycle_ok),problems))
    if problems: failures.append(f"{kind}-seed{seed}:{problems[:2]}")

lib_after=sha(LIB)
if lib_after!=FROZEN["build/librepeat.so"]: failures.append("lib changed during round1")
with open(os.path.join(LOGS,"round1-summary.log"),"w",encoding="utf-8") as fh:
    fh.write(f"# round1 targeted evidence summary recorded_utc={now()}\n")
    fh.write(f"librepeat_sha256_before={FROZEN['build/librepeat.so']} after={lib_after} unchanged={lib_after==FROZEN['build/librepeat.so']}\n")
    fh.write(f"probehost_sha256={sha(STEP+'/round1-probehost/Program.cs')}\n")
    for kind,seed,rc,before,probe,term,nok,problems in summary:
        fh.write(f"\n[{kind} seed={seed}] exit={rc} seq_cycle_ok={nok} problems={problems}\nSTALE_BEFORE {before}\nPROBE {probe}\n")
        if term: fh.write(f"TERMINATED {term}\n")
    fh.write(f"\nRESULT={'PASS' if not failures else 'FAIL'} failures={failures}\n")
    fh.write("note: this runner records factual evidence shape only; it does not judge 105-REPEAT-3.\n")

print(f"lib_after={lib_after}")
print(f"failures={failures}")
sys.exit(0 if not failures else 1)
