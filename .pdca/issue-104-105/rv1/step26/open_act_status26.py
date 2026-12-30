#!/usr/bin/env python3
"""Step 26 ACT-open bookkeeping (accepted on recheck; candidate unchanged).

Pins accepted CHECK + separate independence, aligns Step 26 phase
DO->ACT at the actual transition, keeps record OPEN pending the
mandatory retrospective (packet ready), preserves counters/defect
history/candidate. No Step 27 opening, no commit, no external refresh
in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step26"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d476c309cffehcgp4mmVAYy3T3")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="84ab475fca4be204e7c899d75e1e1676336166f1"
PAIR="23841128a77c90cc88dba98acaafeaf41ada506a982aa1eee09a79fbfb1b795a"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step26-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step26.md")
RETRO=sha(STEP+"/retrospective-step26-ready.md")
EV="8f00cae859c24834a086796b3db0d39e22c703d172155b2860d541cf4348b3ff"
CHK1="babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6"
SCOUT="3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7"
BIND="de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f"
assert SES=="ses_d476c309cffehcgp4mmVAYy3T3", SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step26.md")=="688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6"
assert sha(STEP+"/compiler/kolt_task_native.py")=="0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537"
assert sha(STEP+"/check-report-step26-r1.md")==CHK1
assert sha(STEP+"/step26-clr-root-lifecycle-round1.md")==EV
assert sha(STEP+"/check-receipt-step26-recheck-ready.md")=="65c918d5b79714ebc45c886637494751acb2c2a5e8b32efe708cfbfb80f277b4"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# 1 Steps index step26 evidence segment tail
rep(f"evidence round1 FROZEN pending primary attestation (step26-clr-root-lifecycle-round1.md sha256 {EV}; check-report-step26-r1.md sha256 {CHK1}; scout observation sha256 {SCOUT}); overlay pdca-dotnet)",
    f"evidence round1 FROZEN pending primary attestation (step26-clr-root-lifecycle-round1.md sha256 {EV}; binding log sha256 {BIND}; check-report-step26-r1.md sha256 {CHK1}; scout observation sha256 {SCOUT}); CHECK accepted on recheck (ses_d4765c474ffeXUR43BqCyf2DrD at N=26/r=1/n=1/3; 105-TASK-ONLY-1..3 met on unchanged candidate; first CHECK not accepted evidence-only, round 1 lifecycle binding closed the sole gap); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
# 2 Current step tail
rep(f"; evidence round1 FROZEN pending attestation (evidence sha256 {EV[:8]}…{EV[-8:]}))\nNext-step seed:",
    f"; evidence round1 FROZEN pending attestation (evidence sha256 {EV[:8]}…{EV[-8:]}); CHECK accepted on recheck (ses_d4765c474ffeXUR43BqCyf2DrD; 105-TASK-ONLY-1..3 met; r1 finding closed, no product defect); ACT opened accepted (record OPEN pending retrospective; Step 26 phase aligned DO->ACT at the actual transition))\nNext-step seed:")
# 3 Checkpoint anchor (round1 freeze sentence tail)
anchor="round1-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-round1-step26.log; аттестация пары PENDING primary, до неё reliance нет и ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)>=1
t=t.replace(anchor, anchor+f" Round1-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1038062/1038062; mtimes 2026-12-27 22:48:02 +0500 / 22:48:02 +0500; log: logs/external-checkpoint-copy-round1-step26.log); recheck CHECK (ses_d4765c474ffeXUR43BqCyf2DrD) принял шаг 26 — 105-TASK-ONLY-1..3 met на неизменённом кандидате (round1 binding scout-наблюдения к замороженной сборке закрыл единственный пробел r1 по жизненному циклу CLR-корня); независимость actual-run аттестована отдельно (check-independence-actual-runs-step26.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 27 не открыт и не выбран.",1)
# 4-7 Step 26 section scoped edits
marker="### Step 26\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
# 4 phase alignment
srep("- phase: `DO` · record: `open` · outcome: `pending`",
     "- phase: `ACT` · record: `open` · outcome: `accepted`")
# 5 CHECK record: append accepted paragraph before ACT record heading
srep("\n#### ACT record\n", f"""
CHECK accepted on recheck выполнен (ses_d4765c474ffeXUR43BqCyf2DrD; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step26/check-report-step26-accepted.md, sha256 {ACC}): вердикт `accepted` при N=26/r=1/n=1/3 — принят только Task-only срез шага 26, не #105 целиком; 105-TASK-ONLY-1 met (компиляция .kolt, opt -passes=verify, llc и линковка exit 0; метаданные подтвердили точную Reader.ReadAsync(): Task<int>; вариант с вызовом дал 1 вызов fixture, контрольный без вызова — 0), 105-TASK-ONLY-2 met (во всех трёх запусках generated-функция вернулась обычным вызовом при том же Pending Task до открытия gate; в проверенном пути нет suspension/ожидания/polling/регистрации continuation), 105-TASK-ONLY-3 met (независимое наблюдение на замороженной сборке связывает opaque ID с GCHandleType.Normal именно для Task из ReadAsync(); первый release удаляет запись и вызывает Free() до успешного возврата, повторный выходит до Free(); все три трассы объяснены: один release, затем 0 и Missing; рецепт и ограничения задокументированы); finding 105-TASK-ONLY-3/clr-root-lifecycle закрыт, дефект реализации не подтверждён; GC-выживание само по себе по-прежнему не доказывает корень, Missing не доказывает освобождение — пробел закрывает сочетание привязанного наблюдения с трассами; низкоуровневой CLR-трассы нет, конкурентный release/общие GC-гарантии/await/миграция не засчитаны, результат 35 прочитал managed-наблюдатель, не native await; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step26/check-independence-actual-runs-step26.md (sha256 {IND}) — Executor ses_d476c309cffehcgp4mmVAYy3T3 pdca-executor opencode-go/muse-ember-1.1#max 89 assistant records (1 error-flagged, recovered in-session, no alternate model/variant) vs CHECK ses_d4765c474ffeXUR43BqCyf2DrD pdca-check openai/gpt-6.2-sol#high 11 records (initial + recheck), 0 errors; Scout ses_d47645c65ffeKOwZTCIKDBhJx8 pdca-scout openai/gpt-6-luna#default 15 records, 0 errors; no failover.

#### ACT record
""")
# 6 ACT record pending -> ACT-open text (first occurrence in section)
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=26/r=1/n=1/3, recheck; первый CHECK r1 not accepted evidence-only, раунд 1 lifecycle-binding закрыл пробел на неизменённом кандидате, попытка не потрачена). Record остаётся OPEN pending retrospective; пакет retrospective-step26-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact scope inputs. Кандидат/счётчики/история дефектов сохранены, замороженный кандидат без изменений, шаг 27 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-pending/host/inspector источники, round1 evidence+binding+scout, scripts/logs/reports incl. verdicts r1+accepted+independence+retrospective, plan/checkpoint refs, не status в одиночку), внешнего refresh в этом диспетче нет.\n")
# 7 Changed files append
cf_anchor="- .pdca/issue-104-105/rv1/step26/logs/{round1-binding-step26.log} → binding-лог раунда 1 (хеши/cmp/argv/exit по сохранённым свидетельствам, без сборок и перепрогонов)"
assert cf_anchor in sec
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step26/{{check-report-step26-accepted.md, check-independence-actual-runs-step26.md}} → припиненные дословно accepted вердикт recheck CHECK (ses_d4765c474ffeXUR43BqCyf2DrD) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step26/{{retrospective-step26-ready.md, build_retro_packet26.py, open_act_status26.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщик/открытие ACT (record OPEN, продукт без изменений)""")
# 8 Git state append within Step 26
srep("round1-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-round1-step26.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready recheck receipt до неё не выпускается.",
     "round1-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-round1-step26.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready recheck receipt до неё не выпускается. Round1-пара затем ATTESTED primary (sha256 23841128…fb1b795a, cmp exit 0, 1038062/1038062); CHECK accepted on recheck, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 27 не открыт.")
t=head_sec+sec
# 9 Progress rows
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim on recheck (ses_d4765c474ffeXUR43BqCyf2DrD; Task-only slice only accepted at N=26/r=1/n=1/3 — 105-TASK-ONLY-1 met (compile/opt/llc/link exit 0, metadata exact signature, call variant 1 fixture invocation vs no-call control 0), 105-TASK-ONLY-2 met (all 3 runs: ordinary return while same Task Pending before gate, no suspension/wait/poll/continuation on obtain path), 105-TASK-ONLY-3 met (round1 bound scout observation: opaque id tied to GCHandleType.Normal for exactly the ReadAsync task; first release removes entry and Free()s, repeat exits before Free(); all 3 traces explained: one release, then 0 and Missing); r1 finding 105-TASK-ONLY-3/clr-root-lifecycle closed, no product defect confirmed, no low-level CLR trace, concurrent release/GC guarantees/await/migration uncredited, result 35 by managed observer not native await; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 89 records incl. 1 recovered error flag vs CHECK gpt-6.2-sol#high 11 records vs Scout gpt-6-luna#default 15 records, no failover) | step26/check-report-step26-accepted.md (sha256 {ACC}); step26/check-independence-actual-runs-step26.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 26 (accepted Task-only scope recorded: 105-TASK-ONLY-1..3 met; record stays OPEN pending retrospective; Step 26 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, frozen candidate unchanged, no product change, Step 27 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-pending/host/inspector sources, round1 evidence+binding+scout, scripts/logs/reports incl. verdicts r1+accepted+independence+retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step26/retrospective-step26-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 26)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step26 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
