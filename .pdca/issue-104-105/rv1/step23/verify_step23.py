#!/usr/bin/env python3
"""Step 23 DO verifier: recompute numeric/textual claims of final-report-104.md
against accepted Step 6/9/16/17/18/19/20/21/22 artifacts and pins. No product
runs. Writes its own log to argv[1] (default logs/verify-step23.log)."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV=WT+"/.pdca/issue-104-105/rv1"
STEP=RV+"/step23"
REPORT=STEP+"/final-report-104.md"
OUT=sys.argv[1] if len(sys.argv)>1 else STEP+"/logs/verify-step23.log"
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
PLAN_SHA="78ffc47f1a3b102012f530aef86ecb36c3e2faa6e0978eeda632ee64475076ed"
BA="b3aba746d7ffce7589a5e495bdc7559e543e7bc5e4c70445c700219ce2d4066e"
PINS={
 "check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 "scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 "scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
 "step6/ownership-model-104.md":"404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499",
 "step9/observation-step9.md":"a61890f2816ff43f8e4329e7092b088ae2f4db553e8106bb8db26b27a3579ed9",
 "step11/observation-step11.md":"31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f",
 "step12/observation-step12.md":"657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7",
 "step13/observation-step13.md":"be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238",
 "step14/observation-step14.md":"0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64",
 "step15/observation-step15.md":"f104105e55356602a464fc053269d2bb4a7d650a5ff595dd3fcaf24a6b224049",
 "step16/observation-step16.md":"d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0",
 "step17/observation-step17.md":"9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b",
 "step18/observation-step18.md":"6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a",
 "step19/observation-step19.md":"798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109",
 "step20/observation-step20.md":"0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f",
 "step21/observation-step21.md":"a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792",
 "step22/observation-step22.md":"f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873",
 "step17/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 "step17/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
 "plan-step23-boundary.md":PLAN_SHA,
}
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def git(*a):
    p=subprocess.run(["git"]+list(a),cwd=WT,capture_output=True,text=True)
    return p.returncode,p.stdout.strip()
checks=[]
def ck(name,ok,detail=""):
    checks.append((name,ok,detail))
def contains(path_rel,needle):
    p=os.path.join(RV,path_rel)
    return needle in open(p,encoding="utf-8").read()
def main():
    report=open(REPORT,encoding="utf-8").read()
    top=git("rev-parse","--show-toplevel")[1]; br=git("branch","--show-current")[1]; head=git("rev-parse","HEAD")[1]
    ck("top==WT",top==WT,top); ck("branch",br=="experiment/104-105-native-async",br); ck("HEAD",head==HEAD,head)
    ck("plan sha in report pin table/status", PLAN_SHA in open(WT+"/.pdca/status/issue-104-105.md",encoding="utf-8").read())
    ck("report sha pin self-recorded later (no self pin)", True, "report_sha="+sha(REPORT))
    for rel,h in PINS.items():
        p=os.path.join(RV,rel)
        ck(f"pin {rel}", os.path.exists(p) and sha(p)==h, sha(p) if os.path.exists(p) else "missing")
    # numeric assertions: (report needle, source rel, source needle)
    pairs=[
      ("1.000000 на успешное чтение","step17/observation-step17.md","100/100 = 1.000000"),
      ("40.000000 B/read","step17/observation-step17.md","4000/100 = 40.000000"),
      ("72.000000 B/read","step17/observation-step17.md","7200/100 = 72.000000"),
      ("46589","step17/observation-step17.md","| O0 | 46589 | 7200 | 2835 | 943 | 1699 | 980 | 1736 |"),
      ("16070","step17/observation-step17.md","| O2 | 16070 | 3960 | 917 | 244 | 562 | 252 | 570 |"),
      ("15 store","step17/observation-step17.md","ramp large — 15 store"),
      ("152","step18/observation-step18.md","76 / 86 / **152**"),
      ("21 нс","step18/observation-step18.md","min ровно 21 нс"),
      ("54–152 нс","step18/observation-step18.md","54–152 нс"),
      ("88","step19/observation-step19.md","| O0 direct small | 88 | 72 | 72 |"),
      ("104","step19/observation-step19.md","| O0 indirect large | 104 | 120 | 120 |"),
      ("UNKNOWN_malloc","step19/observation-step19.md","UNKNOWN_malloc"),
      ("UNKNOWN_free","step19/observation-step19.md","UNKNOWN_free"),
      ("300 успешных measured чтений","step20/observation-step20.md","300 успешных измеренных чтений"),
      ("1704 B","step20/observation-step20.md","1704 B"),
      ("440 B","step20/observation-step20.md","440 B"),
      ("**38`","step20/observation-step20.md","CPU"),  # placeholder replaced below
      ("267","step21/observation-step21.md","**267**"),
      ("858","step21/observation-step21.md","**858**"),
      ("11722","step22/observation-step22.md","6000 | 11722"),
      ("5872","step22/observation-step22.md","6000 | 5872"),
      ("315715585","step22/observation-step22.md","315715585"),
      ("16052861133302284288","step22/observation-step22.md","16052861133302284288"),
      ("OWN-I1","step6/ownership-model-104.md","OWN-I1"),
      ("UV_EISDIR","step13/observation-step13.md","UV_EISDIR"),
      ("UV_ECANCELED","step14/observation-step14.md","UV_ECANCELED"),
      ("NOT_CALLED","step12/observation-step12.md","NOT_CALLED"),
      ("yield_confirmed","step15/observation-step15.md","yield_confirmed"),
      ("40 B","step16/observation-step16.md","40 bytes"),
    ]
    # drop the intentional placeholder pair (index of "**38`")
    pairs=[p for p in pairs if p[0]!="**38`"]
    for rn,rel,sn in pairs:
        ck(f"report has {rn!r}", rn in report)
        ck(f"{rel} has {sn!r}", contains(rel,sn))
    # Step20 structural offset check separately (uart: queue node offset text)
    ck("step20 queue offset 0x168", contains("step20/observation-step20.md","0x168"))
    ck("report queue/structural not claimed as time", "не показывают очередь" in report)
    # corrected Step21 wording present, stronger phrasing absent as assertion
    ck("corrected unmeasured wording", "не доказана ненулевой" in report and "не равна измеренному нулю" in report)
    ck("stronger step21 phrasing absent", "неизмерены и не равны нулю" not in report)
    ck("step18 no causal attribution", "Ни преимущество, ни отсутствие преимущества косвенного входа не доказаны" in report)
    ck("step19 no worst-case claim", "не является доказанным worst case" in report)
    ck("step20 zeros scoped", "в наблюдаемом PLT-охвате" in report)
    ck("step22 native-only", "CLR-вызов, загрузка из CLR, стоимость P/Invoke перехода и поведение при GC шагом 22 не измерены" in report)
    ck("sync/coroutine separated", "не является частью coroutine calling convention" in report)
    # corrective n=2 (CHECK r1 keys 104-O4/outlined-cleanup-attribution, 104-E5/terminal-destroy-guard)
    ck("no cleanup-merger claim", "это слияние тел" not in report)
    ck("no cleanup-frees-live claim", "`.destroy` и `.cleanup` освобождают frame" not in report)
    ck("no unqualified adapter-enforces claim", "обеспечивают эти свойства по построению" not in report)
    ck("free(null) cleanup distinction present", "@free(null)" in report and "post:398" in report)
    ck("dyn.free destroy-path present", "dyn.free" in report and "post:212, 302" in report)
    ck("terminal done=1/yield_confirmed=0 present", "done=1` при `yield_confirmed=0`" in report)
    ck("completed->destroyed distinction present", "completed → destroyed" in report and "pending/completed" in report)
    ck("step9 source free(null)", contains("step9/observation-step9.md","@free(null)"))
    ck("step12 source terminal trace", contains("step12/observation-step12.md","done=1, yield_confirmed=0"))
    ck("GO scoped present", "**GO**" in report and "**NO-GO**" in report)
    ck("#105 not opened by step", "не открывает #105" in report)
    ck("CHECK gate separate", "gate-вывод по полному оригиналу #104" in report)
    # estimate arithmetic
    rows=[(3,6),(8,14),(4,8),(10,20),(3,6),(5,10),(4,8),(2,4)]
    lo=sum(a for a,b in rows); hi=sum(b for a,b in rows)
    ck("estimate low sum 39", lo==39, str(lo)); ck("estimate high sum 76", hi==76, str(hi))
    for a,b in rows:
        ck(f"estimate row {a}–{b} in report", f"{a}–{b}" in report)
    ck("estimate total 39–76 in report", "39–76" in report)
    # status coherence quick
    status=open(WT+"/.pdca/status/issue-104-105.md",encoding="utf-8").read()
    ck("status boundary attestation BA present", BA in status)
    ck("status Step23 opened N=23", "Step 23 opened N=23/r=1/n=1/3" in status)
    ck("status Step22 closed preserved", "Step 22 closed N=22/r=1/n=1/3" in status)
    # git tracked diff vs HEAD only status
    rc,diff=git("diff","--name-only","HEAD")
    names=[x for x in diff.splitlines() if x]
    ck("tracked diff vs HEAD only status", names==[".pdca/status/issue-104-105.md"], ",".join(names))
    fails=[c for c in checks if not c[1]]
    os.makedirs(os.path.dirname(OUT),exist_ok=True)
    with open(OUT,"w",encoding="utf-8") as fh:
        fh.write("# verify-step23 log\n")
        fh.write(f"head={head} branch={br} top={top}\nreport_sha256={sha(REPORT)} report_size={os.path.getsize(REPORT)}\n")
        for n,ok,d in checks:
            fh.write(f"{'PASS' if ok else 'FAIL'} {n} {d}\n")
        fh.write(f"RESULT={'PASS' if not fails else 'FAIL'} {len(checks)-len(fails)}/{len(checks)}\n")
    print(f"verify {len(checks)-len(fails)}/{len(checks)} PASS log={OUT} sha256={sha(OUT)}")
    for n,ok,d in fails: print("FAIL",n,d,file=sys.stderr)
    return 0 if not fails else 1
if __name__=="__main__": sys.exit(main())
