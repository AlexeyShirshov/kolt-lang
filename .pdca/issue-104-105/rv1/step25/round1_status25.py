#!/usr/bin/env python3
"""Step 25 evidence-only round-1 status bookkeeping (candidate unchanged).

Pins CHECK r1 verdict verbatim, records the bounded same-path proving
action and freezes the evidence round pending fresh primary attestation.
Counters N=25/r=1/n=1/3 unchanged; no new attempt; defect history
unchanged (finding is unverified, no product defect confirmed).
Holds on any pin/status mismatch before writing."""
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step25"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d477e6318ffegcJ4HxBXmAsPqQ")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="b013c37a8661c2b0eda5a68e78336282531a1d40"
PAIR="b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e"
OBS="9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26"
DO="783b21b9d79a11cec30f7e53ee2b49f6101ebc19b05ea0ff4a92f957aa2cb6ea"
PKT="7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
CHK=sha(STEP+"/check-report-step25-r1.md")
EV=sha(STEP+"/step25-body-only-same-path-round1.md")
MAN=sha(STEP+"/logs/round1-artifact-manifest.log")
assert SES=="ses_d477e6318ffegcJ4HxBXmAsPqQ", SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step25.md")==OBS
assert sha(STEP+"/do-report-step25.md")==DO
assert sha(STEP+"/check-packet-step25-pending-attestation.md")==PKT
assert sha(STEP+"/check-receipt-step25-ready.md")=="aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f"
assert sha(STEP+"/compiler/kolt_native.py")=="55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
assert "round1-bodyonly-v1-compile.log" in os.listdir(STEP+"/logs")
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# 1 Steps index step25 evidence segment
rep(f"check-packet-step25-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 128/128 PASS, compat PASS); overlay pdca-coder)",
    f"check-packet-step25-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 128/128 PASS, compat PASS); CHECK r1 not accepted evidence-only (105-SRC-NATIVE-2 unverified; action step25-body-only-same-path round 1 on unchanged candidate); evidence round1 FROZEN pending primary attestation (step25-body-only-same-path-round1.md sha256 {EV}; check-report-step25-r1.md sha256 {CHK}); overlay pdca-coder)")
# 2 Current step tail
rep("; Step 25 candidate FROZEN pending attestation (observation sha256 9b0a40c0…a8ec0a26; verify 128/128 PASS; compat PASS))\nNext-step seed:",
    f"; Step 25 candidate FROZEN pending attestation (observation sha256 9b0a40c0…a8ec0a26; verify 128/128 PASS; compat PASS); CHECK r1 not accepted evidence-only (105-SRC-NATIVE-2 unverified; route CHECK->DO round1 step25-body-only-same-path; counters unchanged); evidence round1 FROZEN pending attestation (evidence sha256 {EV[:8]}…{EV[-8:]}))\nNext-step seed:")
# 3 Checkpoint anchor (freeze sentence)
anchor=f"Step 25 candidate FROZEN pending attestation (observation-step25.md sha256 {OBS}; do-report-step25.md sha256 {DO}; check-packet-step25-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step25.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 976103/976103; mtimes 2026-12-27 22:20:39 +0500 / 22:20:42 +0500; log: logs/external-checkpoint-copy-freeze-step25.log); CHECK r1 (ses_d477a064dffedrK3qbAR6ODGyK) `not accepted` evidence-only — 105-SRC-NATIVE-1 met, 105-SRC-NATIVE-2 unverified (исходные v1/v2-прогоны различались путями входа и выхода), 105-SRC-NATIVE-3 met; маршрут CHECK→DO только сбор доказательств, действие step25-body-only-same-path раунд 1, счётчики N=25/r=1/n=1/3 неизменны, кандидат неизменён. Evidence round1 FROZEN pending attestation (step25-body-only-same-path-round1.md sha256 {EV}; check-report-step25-r1.md sha256 {CHK}); round1-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-round1-step25.log; аттестация пары PENDING primary, до неё reliance нет и ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации.",1)
# 4-7 Step 25 section scoped edits
marker="### Step 25\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
# 4 DO result: append round-1 paragraph before CHECK record heading
srep("\n#### CHECK record\n", f"""
Evidence-only раунд 1 (действие шага CHECK `step25-body-only-same-path`, кандидат/счётчики без изменений, прочие проверки не повторялись): во временной области `step25/round1/work/` неизменённый компилятор выполнен дважды с одинаковыми argv и путями входа/выхода (`work/compute.kolt` → `work/compute.ll` → `work/compute.o` → `work/host.c` → `work/native-compute`), одинаковой сигнатурой и аргументами `(7, 5)`; менялись только строки тела (2–3) того же временного входного файла (v1 `a * 3 + b; return t - 7` → v2 `a * 5 + b; return t + 11`, сигнатура байт-идентична). Все 12 прогонов раунда exit 0 (compile/opt-verify/llc/nm/link/native ×2); IR изменился mul3/sub7→mul5/add11 (preserved work IR sha256 1faa9d36…3639f → df46fec1…bbd10626), свежий native-результат 19→51; `host.c` сгенерирован один раз из v1-IR и переиспользован без изменений (sha256 f16dc938…50cce до и после). Evidence: `step25-body-only-same-path-round1.md` (sha256 {EV}); `logs/round1-bodyonly-*.log`; `logs/round1-artifact-manifest.log` (sha256 {MAN}); preserved `round1/preserved/v{{1,2}}/`. Кандидат не менялся (пины сверены runner-ом до прогонов); вердикт принадлежит recheck CHECK.

#### CHECK record
""")
# 5 CHECK record line within Step 25 section
srep("not run: DO not finished (candidate freeze pending)",
     f"CHECK r1 выполнен (ses_d477a064dffedrK3qbAR6ODGyK; припинен дословно verdict: .pdca/issue-104-105/rv1/step25/check-report-step25-r1.md, sha256 {CHK}): вердикт `not accepted` при N=25/r=1/n=1/3 — 105-SRC-NATIVE-1 met (цепочка .kolt→IR→объект→native, все стадии exit 0, 13 native-результатов совпали с независимым вычислением), 105-SRC-NATIVE-2 unverified (при одинаковой сигнатуре и аргументах (7, 5) IR и результат изменились 19→51, но compile-v1/v2 различались путями входа и выхода; отсутствие буквальных имён образцов не исключает выбор ядра по другому признаку пути), 105-SRC-NATIVE-3 met (границы поднабора/команды/LLVM 14.0.0/target зафиксированы, 5 отрицательных проб exit 1 unsupported без .ll); находка 105-SRC-NATIVE-2 блокирует приёмку как unverified, дефект реализации не подтверждён; маршрут CHECK→DO только сбор доказательств, действие step25-body-only-same-path раунд 1; счётчики не менять, коммит только после приёмки. Evidence-only раунд 1 выполнен на неизменённом кандидате (см. DO result выше); recheck не запускался.")
# 6 Changed files: append after the step25 logs bullet
cf_anchor="- .pdca/issue-104-105/rv1/step25/logs/* → свидетельства (compile/opt/llc/nm/objdump/link + 13 native-прогонов + no-args expected-negative, 5 unsupported, env/tool-identity, artifact-manifest, verify 128/128, compat + task-start PASS)"
assert cf_anchor in sec
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step25/{{check-report-step25-r1.md, step25-body-only-same-path-round1.md, evidence_round1_25.py, round1/}} → припиненный дословно CHECK r1 (not accepted, evidence-only) + evidence раунда 1 step25-body-only-same-path (same-path прогоны во временной области, preserved снимки v1/v2, manifest; кандидат без изменений)
- .pdca/issue-104-105/rv1/step25/logs/{{round1-bodyonly-*.log, round1-artifact-manifest.log}} → свидетельства раунда 1 (12 прогонов argv/exits/raw outputs)""")
# 7 Git state paragraph within Step 25
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step25.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     "Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step25.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 b9ab176a…43b7d32e, cmp exit 0, 976103/976103); CHECK r1 `not accepted` evidence-only, раунд 1 выполнен на неизменённом кандидате при неизменных счётчиках N=25/r=1/n=1/3; round1-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-round1-step25.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready recheck receipt до неё не выпускается.")
t=head_sec+sec
# 8 Progress rows
row_check=f"{NOW} | CHECK | r1 | n=1 | CHECK r1 pinned verbatim (ses_d477a064dffedrK3qbAR6ODGyK): verdict not accepted at N=25/r=1/n=1/3 — 105-SRC-NATIVE-1 met, 105-SRC-NATIVE-2 unverified (v1/v2 runs differed in input AND output paths; absence of literal sample names does not exclude kernel selection by another path feature), 105-SRC-NATIVE-3 met; finding 105-SRC-NATIVE-2/body-only-same-path blocks acceptance as unverified, no product defect confirmed; route CHECK->DO evidence-only round 1 action step25-body-only-same-path at (7, 5); candidate/counters/defect history unchanged, attempt not spent, commit only after acceptance | step25/check-report-step25-r1.md (sha256 {CHK})\n"
row_do=f"{NOW} | DO | r1 | n=1 | evidence-only round 1 (action step25-body-only-same-path; candidate/counters unchanged, no other checks rerun, no new attempt): identical argv/input+output paths/signature/args (7, 5) in isolated round1/work/, only body lines 2-3 of the same temporary compute.kolt edited between variants; 12/12 runs exit 0, IR mul3/sub7 -> mul5/add11 (preserved work IR sha256 1faa9d36…3639f -> df46fec1…bbd10626), fresh native 19 -> 51, host.c generated once from v1 IR and reused unchanged (sha256 f16dc938…50cce); frozen for recheck pending fresh primary attestation of new checkpoint pair, no ready recheck receipt before attestation; CHECK not run in this dispatch | step25/step25-body-only-same-path-round1.md (sha256 {EV}); logs/round1-artifact-manifest.log (sha256 {MAN}); logs/external-checkpoint-copy-round1-step25.log (written at copy)\n"
assert t.endswith("\n")
t=t+row_check+row_do
open(STATUS,"w",encoding="utf-8").write(t)
print(f"round1 status recorded ses={SES} utc={NOW} chk_sha={CHK} ev_sha={EV} man_sha={MAN} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
