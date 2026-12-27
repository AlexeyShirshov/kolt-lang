#!/usr/bin/env python3
"""Step 30 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local30.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step30"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="23821e10b73408c46caf888862addb9f81aade60"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step30.md")
RETRO_READY="33914a35b444226b56581e0577c293d1c53005b5ace88ca3222476f8f3fc364b"
ACC=sha(STEP+"/check-report-step30-accepted.md")
OBS="5745cdafd8e270ced0f056e872bbeb353c4aee7fe497f71d692051002f39f24e"
assert SES.startswith("ses_"), SES
assert sha(STEP+"/host/Program.cs")=="8ca39b8373641ee65e0d6d0a7696a05712c0d78146d25f15927994bab02d0de5"
assert sha(STEP+"/observation-step30.md")==OBS
assert sha(STEP+"/retrospective-step30-ready.md")==RETRO_READY
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
suf=f"Step 30 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 241/241 PASS; compat PASS))"
assert t.count(suf)==2, t.count(suf)
t=t.replace(suf, f"Step 30 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 241/241 PASS; compat PASS); CHECK accepted (ses_d471210e8ffeASJbOeZWvb1pvm; 105-CLR-HANDOFF-1..3 met; DT_TEXTREL non-blocking); ACT closed accepted (completed; retrospective pinned))")
chk="шаг 31 не открыт и не выбран."
assert t.count(chk)>=1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 30 припинована дословно (retrospective-step30.md sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 30 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture-completed/fixture-pending/fixture-inline/host/host-completed/host-pending/host-inline/inspector исходники, образцы, canonical IR/objects/descriptor/capability, after/before/inline/regression свидетельства и скрипты, логи, пакеты/receipts, accepted verdict и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–29 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=30/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
marker="### Step 30\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `accepted`",
     "- phase: `ACT` · record: `completed` · outcome: `accepted`")
i_act=sec.index("\n#### ACT record\n")
i_less=sec.index("\n#### Lessons learned\n", i_act)
outcome=(f"""
Outcome (шаг 30): ACCEPTED по независимому CHECK (ses_d471210e8ffeASJbOeZWvb1pvm при n=1/3, первый CHECK; подтверждённых дефектов кандидата по критериям нет). Приняты только три управляемых порядка CLR handoff, не #105 целиком: 105-CLR-HANDOFF-1 met (after 5 + before 3 запуска exit 0; в after сначала зафиксирован ack, затем CLR continuation получила claim и возобновила тот же frame на B, пока A жив и выполнил три loop-dispatch при pending; в before публикация дала outcome=1/acked=0/claim=0, тот же frame возобновился на стороне ack только после подтверждения yield; везде один resume и seed+35; libuv wakeup/выделенный поток/Kolt scheduler/синхронное ожидание/polling исключены как доставка resume, loop-affine cleanup на A), 105-CLR-HANDOFF-2 met (inline 3 запуска exit 0; тот же Task pending при выборе ветки await, continuation вошла и вернулась на OS-потоке регистрации до выхода из регистрации, публикация отложила resume, затем реальный yield+ack+единственное возобновление; fastcompleted/obtain без handoff, результат 42 предикат не удовлетворил; ложный зачёт опровергнут порядком событий, идентичностью Task и OS TID), 105-CLR-HANDOFF-3 met (pre/lowered IR связывает обе entry с одной claim-функцией: два seq_cst флага и один cmpxchg перед resume; во всех 11 запусках один claim/вход/извлечение/handle release, по одному destroy и token release; повтор до retirement frame не возобновил, после retirement обе entry отказали до разыменования). Подтверждённое неблокирующее DT_TEXTREL (link exit 0) сохранено как ACT metadata: библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие TEXTREL, не установлена. Миграционный зачёт шага 29 не переносится на before/inline; гонки с cancellation/release/destroy, ABA, ошибки, GC-стресс, метрики и смешанный прототип остаются открытыми требованиями #105 и не засчитаны. Ретроспектива припинована дословно (step30/retrospective-step30.md, sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 30 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step30-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-inline/host/host-completed/host-pending/host-inline/inspector исходники, canonical IR/objects/descriptor/capability, after/before/inline/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–29 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=30/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step30/retrospective-step30.md (дословный оригинал ses_d471210e8ffeASJbOeZWvb1pvm — сессия CHECK в retrospective mode; пакет: retrospective-step30-ready.md sha256 {RETRO_READY}). Что сработало: управляемые порядки after/before/inline проверяли не только результат, но момент публикации, идентичность Task и frame, поток и сторону, получившую право на resume; проверка сгенерированного и lowered IR дополнила трассы (один наблюдаемый resume сам по себе не доказывает общую синхронизированную точку); контроль fastcompleted тоже вернул 42, но предикат правильно не засчитал его как handoff. Что не сработало: первый прогон упал по разным причинам — completed-хост не собрался из-за вызова отсутствующего CompletePending; runner путал stage=1 с stage=11; inline-предикат брал OS TID из строки без этого поля; первый verifier отдельно не распознал объявление internal; сохранённые логи отделяют ошибку сборки и ошибки проверки свидетельств от поведения самого handoff. Уроки: (1) Конкурентность: сочетать управляемые порядки с проверкой общей точки арбитража и отрицательным контролем, который выдаёт тот же конечный результат. (2) Инструменты проверки: разбирать маркеры как точные поля и проверять предикат на сохранённых положительных и отрицательных трассах до полного прогона; отсутствующее поле диагностировать отдельно от несовпадения значений. (3) Сборка: при изменении общего хоста сначала собрать все варианты фикстур, особенно если их API различается. Категории: дизайн эксперимента/конкурентность, инструменты проверки, сборка. Пределы: выводы относятся к трём управляемым порядкам на проверенной конфигурации; не переносят доказательство миграции на before/inline и не распространяются на конкурентную отмену и освобождение, ABA, GC-стресс или переносимость при DT_TEXTREL; новых проверок не было. Сигнал: ретроспектива завершена.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step30/{retrospective-step30-ready.md, build_retro_packet30.py, make_ready30.py, open_act_status30.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step30/{{retrospective-step30.md, close_act_status30.py, commit_local30.py}} → припиненная дословно ретроспектива шага 30 (ses_d471210e8ffeASJbOeZWvb1pvm; сигнал: ретроспектива завершена; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 30 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 31 не открыт."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 31 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 30 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d471210e8ffeASJbOeZWvb1pvm; signal: Ретроспектива завершена); Step 30 ACT CLOSED accepted CLR-handoff scope only (105-CLR-HANDOFF-1..3 met at first CHECK n=1; three controlled orderings after/before/inline each resume same frame exactly once after ack via single cmpxchg claim, seed+35; inline distinguished by registration-boundary traces same TID; fastcompleted/obtain earn no handoff credit; step-29 migration NOT transferred to early/inline; DT_TEXTREL confirmed non-blocking ACT metadata, portability not established); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=30/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 30 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/after-before-inline+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step30/retrospective-step30.md (sha256 {RETRO}); step30/check-report-step30-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step30 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
