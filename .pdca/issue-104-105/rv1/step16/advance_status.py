#!/usr/bin/env python3
"""Step 16 corrective-DO advance: record outgoing n=1/3 (CHECK r1 not
accepted + clarification Q2/Q3) and advance attempt to n=2/3 only now,
when the report correction starts. Verifies frozen hashes and that the
defect key has no earlier occurrence/fix in status history. No other
status fields changed here (freeze-correct script does the rest)."""
import datetime, hashlib, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
EXP={
 P:"7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4",
 STEP+"/observation-step16.md":"0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf",
 STEP+"/check-report-step16-r1.md":"48f7333f6f7942420b67573c4782b7eba3ab125884d144274f4c4315b6d7bd41",
 STEP+"/check-clarification-step16-r1.md":"0c510cc911f741e5d4ee75ce9b4eed930f567c0c575e9ffd4aa10531b1a49909",
 STEP+"/src/host.cpp":"f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f",
}
for p,exp in EXP.items():
    assert sha(p)==exp, f"hash drift {p}: {sha(p)} != {exp}"
s=open(P).read()
assert s.count("104-DIRECT-OPT-2/free-path-attribution")==0, "key already in history (recurrence?)"
now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def rep(old,new):
    global s
    assert old in s, "missing: "+old[:120]
    assert s.count(old)==1, f"not unique ({s.count(old)}): "+old[:120]
    s=s.replace(old,new,1)
rep("- cycle: `N=16` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=15→N=16 записан outgoing writer'ом шага 15 до открытия; Step 15 closed N=15/r=1/n=1/3, Steps 1–15 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)",
    "- cycle: `N=16` · revision: `r=1` · attempt: `n=2` (ACT-boundary advance N=15→N=16 записан outgoing writer'ом шага 15 до открытия; Step 15 closed N=15/r=1/n=1/3, Steps 1–15 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений; CHECK r1 при n=1/3 `not accepted` (104-DIRECT-OPT-2 unmet, ключ 104-DIRECT-OPT-2/free-path-attribution confirmed, первое возникновение — прежних исправлений/рецидивов в истории нет); corrective DO продвигает попытку к n=2/3 в момент старта коррекции по уточнению Q2/Q3, цикл и ревизия PLAN не меняются)")
rep("Attempt: 1/3 (boundary ACT record advances N=4→N=5 before fresh-executor opening;",
    "Attempt: 2/3 (boundary ACT record advances N=4→N=5 before fresh-executor opening;")
rep("Step 16 opened at n=1 by fresh sole writer ses_d484ed11affeCbGBy5MbeHk0pF under N=16/r=1/n=1/3, manual",
    "Step 16 opened at n=1 by fresh sole writer ses_d484ed11affeCbGBy5MbeHk0pF under N=16/r=1/n=1/3, manual; Step 16 CHECK r1 при n=1/3 not accepted (104-DIRECT-OPT-2 unmet, confirmed 104-DIRECT-OPT-2/free-path-attribution, first fix); corrective DO открыт при n=2/3 (попытка продвинута в момент старта коррекции, N/r без изменений)")
tail="| step16/do-report-step16.md; step16/check-packet-step16-pending-attestation.md; logs/external-checkpoint-copy-freeze-step16.log (written at copy)"
assert s.count(tail)==1, s.count(tail)
rows=(f"\n{now} | CHECK | r1 | n=1 | outgoing attempt preserved: CHECK r1 pinned verbatim + clarification pinned verbatim (ses_d48479016ffendUnZECTlefGF6; Q1 no/Q2 yes — substantive corrective DO for the required comparative report under 104-DIRECT-OPT-2, previous 'counters unchanged' withdrawn, not-accepted verdict for the original candidate stands; history verified before start: key 104-DIRECT-OPT-2/free-path-attribution first occurrence at n=1, no earlier fix/recurrence in status history — status occurrences before this write: 0); candidate files unchanged at advance | step16/check-report-step16-r1.md (sha256 48f7333f…bd41); step16/check-clarification-step16-r1.md (sha256 0c510cc9…0909)"
f"\n{now} | DO | r1 | n=2 | DO started: first corrective DO for 104-DIRECT-OPT-2/free-path-attribution begins (attempt advances 1/3 → 2/3 at correction start; N=16/r=1 unchanged, clarification itself changed no counters); correct only observation-step16.md:220-222 free-path attribution (+ do-report binding); no C++/IR/object/binary/fixture/raw-log changes, no new runs, preserved raw evidence reused | .pdca/status/issue-104-105.md (§Step 16); step16/check-clarification-step16-r1.md")
s=s.replace(tail,tail+rows,1)
open(P,"w").write(s)
print(f"advanced step16 to n=2 utc={now} bytes={len(s.encode())}")
