#!/usr/bin/env python3
"""Step 27 ACT-open bookkeeping (accepted at first CHECK; candidate unchanged).

Pins accepted CHECK + separate independence, aligns Step 27 phase
DO->ACT at the actual transition, keeps record OPEN pending the
mandatory retrospective (packet ready), preserves counters/defect
history/candidate. No Step 28 opening, no commit, no external refresh
in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step27"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47576f4cffeF5IoT97Waa0QDs")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="f61ca1d8cb7c9216861c04741368175669532bd6"
PAIR="f49320cd2569020eb8d79d54988600bdbf8bee599ce9373a92c1e9365d91b142"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step27-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step27.md")
RETRO=sha(STEP+"/retrospective-step27-ready.md")
OBS="eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058"
DO="0a9d75980f87d67f4bde84460e000f85360159efedeff30e7104b8d973564bf8"
PKT="f8452651a7c82284ace3b4ea23182e88dd35dca0ee812fe591bd1db98dfb6ee7"
assert SES=="ses_d47576f4cffeF5IoT97Waa0QDs", SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step27.md")==OBS
assert sha(STEP+"/compiler/kolt_fastawait_native.py")=="b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1"
assert sha(STEP+"/check-receipt-step27-ready.md")=="5a281d2edd7466ba9062a64a3fc5d0ffbeb386d1b5fa97c165743aab0a50a9b2"
assert sha(STEP+"/check-packet-step27-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# 1 Steps index step27 evidence segment tail
rep(f"→ evidence: .pdca/issue-104-105/rv1/step27/ (candidate FROZEN pending primary attestation (observation-step27.md sha256 {OBS}; do-report-step27.md sha256 {DO}; check-packet-step27-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 90/90 PASS, compat PASS); overlay pdca-dotnet)",
    f"→ evidence: .pdca/issue-104-105/rv1/step27/ (candidate FROZEN pending primary attestation (observation-step27.md sha256 {OBS}; do-report-step27.md sha256 {DO}; check-packet-step27-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 90/90 PASS, compat PASS); CHECK accepted (ses_d474ffc30ffeCh41rBzeV3U1I2 at N=27/r=1/n=1/3, first CHECK; 105-FAST-AWAIT-1..3 met on unchanged candidate); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
# 2 Current step tail
rep(f"; Step 27 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 90/90 PASS; compat PASS))\nNext-step seed:",
    f"; Step 27 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 90/90 PASS; compat PASS); CHECK accepted (ses_d474ffc30ffeCh41rBzeV3U1I2; 105-FAST-AWAIT-1..3 met; no confirmed defect, sensitivity caveat recorded); ACT opened accepted (record OPEN pending retrospective; Step 27 phase aligned DO->ACT at the actual transition))\nNext-step seed:")
# 3 Checkpoint anchor (freeze sentence tail)
anchor=f"Step 27 candidate FROZEN pending attestation (observation-step27.md sha256 {OBS}; do-report-step27.md sha256 {DO}; check-packet-step27-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step27.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1085565/1085565; mtimes 2026-12-27 23:06:17 +0500 / 23:06:21 +0500; log: logs/external-checkpoint-copy-freeze-step27.log); CHECK (ses_d474ffc30ffeCh41rBzeV3U1I2) принял шаг 27 — 105-FAST-AWAIT-1..3 met на неизменённом кандидате при первом CHECK (sensitivity-оговорка CHECK зафиксирована: nocall-контроль не runtime-контроль с единственной переменной, режим хоста различался); независимость actual-run аттестована отдельно (check-independence-actual-runs-step27.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 28 не открыт и не выбран.",1)
# 4-7 Step 27 section scoped edits
marker="### Step 27\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`",
     "- phase: `ACT` · record: `open` · outcome: `accepted`")
srep("\n#### ACT record\n", f"""
CHECK accepted выполнен (ses_d474ffc30ffeCh41rBzeV3U1I2; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step27/check-report-step27-accepted.md, sha256 {ACC}): вердикт `accepted` при N=27/r=1/n=1/3 — принят только fast path await уже завершённого CLR Task<int>, не #105 целиком; 105-FAST-AWAIT-1 met (без suspend capability выведена для readValue и прямого caller, но не obtainTask; без await тот же caller получает false; компиляция/opt/llc exit 0; Task-only запуск без запроса статуса/извлечения), 105-FAST-AWAIT-2 met (fixture вернула RanToCompletion до await; один запрос статуса и одно извлечение по тому же handle/taskId; обычный возврат без регистрации continuation/приостановки/синхронного ожидания/polling/смены потока; pending-контроль exit 87 без извлечения и возврата), 105-FAST-AWAIT-3 met (IR+disassembly связывают seed со значением 35 того же Task; пять запусков exit 0: 7→42×3, 0→35, 10→45; сильный handle удерживался до извлечения, generated-release ровно один, повтор не изменил счётчик; команды/версии/target зафиксированы); подтверждённых дефектов нет; оговорка CHECK: nocall-сравнение подтверждает чувствительность компиляции к исходнику, но не является runtime-контролем с единственной переменной (режим хоста различался fastawait/fastawait-nocall) — вывод об исполнении опирается на основные трассы, IR и дизассемблирование; focused verifier 90/90 не full gate; реальная приостановка/перенос frame/межпоточное возобновление/гонки/ошибки/отмена/измерения/смешанный прототип не засчитаны, #105 целиком остаётся открытым; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step27/check-independence-actual-runs-step27.md (sha256 {IND}) — Executor ses_d47576f4cffeF5IoT97Waa0QDs pdca-executor opencode-go/muse-ember-1.1#max 76 assistant records, 0 errors vs CHECK ses_d474ffc30ffeCh41rBzeV3U1I2 pdca-check openai/gpt-6.2-sol#high 9 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=27/r=1/n=1/3, первый CHECK; попытка не потрачена). Record остаётся OPEN pending retrospective; пакет retrospective-step27-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact scope inputs. Кандидат/счётчики/история дефектов сохранены, замороженный кандидат без изменений, шаг 28 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector источники, scripts/logs/reports incl. verdict accepted+independence+retrospective, plan/checkpoint refs, не status в одиночку), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step27/logs/* → свидетельства (env/tool-identity с пинами шагов 24/25/26, metadata-инспекторы+descriptor+capability, compile/opt/llc/nm/objdump/link, 5 canonical трасс, obtain/pending(87) контроли, same-path чувствительность с preserved снимками, int-прогоны, 8 negative проб, verify 90/90 + first-failed, compat + task-start PASS)"
assert cf_anchor in sec
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step27/{{check-report-step27-accepted.md, check-independence-actual-runs-step27.md}} → припиненные дословно accepted вердикт CHECK (ses_d474ffc30ffeCh41rBzeV3U1I2) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step27/{{retrospective-step27-ready.md, build_retro_packet27.py, open_act_status27.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщик/открытие ACT (record OPEN, продукт без изменений)""")
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step27.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step27.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1085565/1085565); CHECK accepted при первом CHECK, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 28 не открыт.")
t=head_sec+sec
# 9 Progress rows
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d474ffc30ffeCh41rBzeV3U1I2; fast-path await slice only accepted at N=27/r=1/n=1/3 — 105-FAST-AWAIT-1 met (capability inferred without suspend for readValue+caller, not obtainTask; without await same caller infers false; compile/opt/llc exit 0; Task-only run no status query/extraction), 105-FAST-AWAIT-2 met (fixture RanToCompletion before await; single status query and single extraction on same handle/taskId; ordinary return, no continuation registration/suspension/sync wait/poll/forced switch; pending control exit 87 no extraction/return), 105-FAST-AWAIT-3 met (IR+disassembly tie seed to same task 35; five runs exit 0: 7->42 x3, 0->35, 10->45; strong handle held to extraction, generated release exactly once, repeat no-op; commands/versions/target recorded); no confirmed defects, CHECK caveat recorded: nocall comparison is compile-sensitivity not single-variable runtime control (host mode differed), execution conclusion rests on main traces/IR/disassembly; real suspension/frame transfer/cross-thread resume/races/errors/cancel/measurements/mixed prototype uncredited, #105 whole remains open; route CHECK->ACT); actual-run independence pinned separately (DO ses_d47576f4cffeF5IoT97Waa0QDs muse-ember-1.1#max 76 records 0 errors vs CHECK ses_d474ffc30ffeCh41rBzeV3U1I2 gpt-6.2-sol#high 9 records 0 errors, no failover) | step27/check-report-step27-accepted.md (sha256 {ACC}); step27/check-independence-actual-runs-step27.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 27 (accepted fast-path scope recorded: 105-FAST-AWAIT-1..3 met incl. separately judged static capability conclusion; record stays OPEN pending retrospective; Step 27 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, frozen candidate unchanged, no product change, Step 28 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector sources, scripts/logs/reports incl. verdict accepted+independence+retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step27/retrospective-step27-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 27)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step27 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
