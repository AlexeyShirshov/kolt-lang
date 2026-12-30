#!/usr/bin/env python3
"""Step 39 evidence-round-1 freeze checkpoint copy: status -> designated
external path. Logs argv/exits/hashes/sizes/UTC. Does not modify status."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/status/issue-104-105.md"
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
LOG=WT+"/.pdca/issue-104-105/rv1/step39/logs/external-checkpoint-copy-round1-step39.log"
FROZEN_SHA="af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def run(argv):
    p=subprocess.run(argv,cwd=WT,capture_output=True,text=True)
    return p.returncode,p.stdout,p.stderr
def main():
    assert sha(SRC)==FROZEN_SHA, sha(SRC)
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.dirname(DST),exist_ok=True)
    recs=[]
    rc_cp,o,e=run(["cp",SRC,DST]); recs.append(("cp",["cp",SRC,DST],rc_cp,o,e))
    rc_cmp,o,e=run(["cmp",SRC,DST]); recs.append(("cmp",["cmp",SRC,DST],rc_cmp,o,e))
    rc_head,head,_=run(["git","rev-parse","HEAD"])
    rc_br,br,_=run(["git","branch","--show-current"])
    rc_top,top,_=run(["git","rev-parse","--show-toplevel"])
    def meta(p):
        st=os.stat(p)
        return sha(p), st.st_size, datetime.datetime.fromtimestamp(st.st_mtime,datetime.timezone.utc).isoformat()
    s_sha,s_sz,s_mt=meta(SRC); d_sha,d_sz,d_mt=meta(DST)
    ok=(rc_cp==0 and rc_cmp==0 and s_sha==d_sha and s_sz==d_sz and s_sha==FROZEN_SHA)
    with open(LOG,"w") as fh:
        fh.write("# Step 39 evidence-round-1 freeze external checkpoint copy\n")
        fh.write(f"recorded_utc={now}\nhead={head.strip()} (exit {rc_head})\nbranch={br.strip()} (exit {rc_br})\ntoplevel={top.strip()} (exit {rc_top})\n")
        fh.write(f"source={SRC}\ndestination={DST}\n")
        fh.write(f"source_sha256={s_sha} size={s_sz} mtime_utc={s_mt}\n")
        fh.write(f"destination_sha256={d_sha} size={d_sz} mtime_utc={d_mt}\n")
        fh.write(f"identical={s_sha==d_sha and s_sz==d_sz}\n")
        fh.write("--- command records ---\n")
        for label,argv,rc,o,e in recs:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nRESULT={'PASS' if ok else 'FAIL'}\n")
        fh.write("note: status unchanged after copy; attestation PENDING primary; no recheck receipt before attestation; no ready/recheck receipt issued by this dispatch.\n")
    print(f"copy_exit={rc_cp} cmp_exit={rc_cmp} sha={s_sha} size={s_sz} identical={s_sha==d_sha} log={LOG} sha256_log={sha(LOG)}")
    return 0 if ok else 1
if __name__=="__main__": raise SystemExit(main())
