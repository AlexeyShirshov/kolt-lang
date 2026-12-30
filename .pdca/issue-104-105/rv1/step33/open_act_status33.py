#!/usr/bin/env python3
"""Step 33 ACT-open bookkeeping (accepted at first CHECK n=1/3;
candidate unchanged). Pins accepted CHECK + separate independence,
aligns Step 33 phase DO->ACT, keeps record OPEN pending the mandatory
retrospective (packet ready), preserves counters/candidate/history and
DT_TEXTREL as non-blocking ACT metadata. No Step 34 opening, no commit,
no external refresh in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step33"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="fd42fd405389a8f172eee8d33a83ee6b0423d242"
PAIR="b80d96a1e829d3fe9f2c4960450f1b99b651cb84c16f93b4d03683a00f04ea4e"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step33-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step33.md")
RETRO=sha(STEP+"/retrospective-step33-ready.md")
OBS="ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83"
DO="197bc4026c5e2b2aca6071fda907bd326b06954f04e7fff8d5454ad073ee29a3"
PKT="6e36509b9d3ce0fc6aa4df03d64610e027e34974f34715db140bd2c598467d5c"
READY="87689c55e29d02b68ee37dcf510dc8c70278ee72389dec830f4524615999372c"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step33.md")==OBS
assert sha(STEP+"/compiler/kolt_race_native.py")=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
assert sha(STEP+"/host/Program.cs")=="750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873"
assert sha(STEP+"/fixture-race/Reader.cs")=="ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f"
assert sha(STEP+"/check-receipt-step33-ready.md")==READY
assert sha(STEP+"/check-packet-step33-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep("race predicate PASS); overlay pdca-dotnet)",
    "race predicate PASS); CHECK accepted (ses_d46e732dcffe6Nw4LU9hHIrxvM at N=33/r=1/n=1/3; 105-CANCEL-RACE-1..3 met; DT_TEXTREL confirmed non-blocking, no candidate defect); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
anchor=f"Step 33 opened at n=1 by fresh sole writer {SES} под N=33/r=1/n=1/3 против этой пары. Step 33 candidate FROZEN pending attestation (observation-step33.md sha256 {OBS}; do-report-step33.md sha256 {DO}; check-packet-step33-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step33.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1443915/1443915; mtimes 2026-12-28 01:01:10 +0500 / 01:01:23 +0500; log: logs/external-checkpoint-copy-freeze-step33.log); ready receipt check-receipt-step33-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d46e732dcffe6Nw4LU9hHIrxvM) принял шаг 33 — 105-CANCEL-RACE-1..3 met на неизменённом кандидате при n=1/3 (success/cancellation race после подтверждённого yield в отдельных запусках с перекрывающимися попытками на разных OS-потоках: в одном выигрывает success (42/35), в другом cancellation (kind=3/code=32031); каждый запуск ровно один claim/resume и один терминальный исход; перекрытие интервалов попыток доказано, одновременное внутреннее исполнение CAS в TaskCompletionSource явно НЕ заявляется; DT_TEXTREL confirmed неблокирующее, дефектов кандидата нет); независимость actual-run аттестована отдельно (check-independence-actual-runs-step33.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 34 не открыт и не выбран.",1)
marker="### Step 33\n"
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
CHECK accepted выполнен (ses_d46e732dcffe6Nw4LU9hHIrxvM; припинен accepted verdict: .pdca/issue-104-105/rv1/step33/check-report-step33-accepted.md, sha256 {ACC}): вердикт `accepted` при N=33/r=1/n=1/3 — принят только срез гонки success/cancellation, #105 целиком не принят; критерии сверены с plan-step33-boundary.md и исходным #105 (проверяемы, покрывают срез, не противоречат; остальные требования #105 не сняты); 105-CANCEL-RACE-1 met (во всех четырёх race-прогонах после подтверждённого yield обе попытки вошли на разных OS-потоках, пока тот же Task был WaitingForActivation; гейт победителя зависел от входа проигравшего ДО терминального перехода — в success-режиме отмена уже внутри callback Cancel(), в cancel-режиме success-попытка уже вошла в свой метод; победитель true, проигравший false, статус не изменился; последовательный второй вызов после завершения Task исключён), 105-CANCEL-RACE-2 met (в каждом прогоне CLR continuation передал тот же opaque token напрямую в C ABI trampoline: один claim, один resume той же frame, один терминальный исход; success 42/35; cancellation kind=3/code=32031 без извлечения результата или fault; повторный trampoline не возобновил frame; три диспетчеризации на loop owner при pending Task, тестовые ожидания resume не доставляли; один cmpxchg до и после lowering), 105-CANCEL-RACE-3 met (единственный release Task handle следует за извлечением исхода; после возврата trampoline loop owner уничтожил child и parent по одному разу и освободил token; обе retired-пробы отклонены; все четыре RaceHost-прогона exit 0, argv/версии/target x86_64-pc-linux-gnu/LLVM 14.0.0/.NET 10.0.401/GCC 11.4.0 сохранены); подтверждённых дефектов в срезе нет; перекрытие интервалов попыток доказано, одновременное внутреннее исполнение CAS в TaskCompletionSource явно НЕ заявляется; гонки с cancellation/release/destroy, ABA, GC-стресс, метрики и смешанный прототип не доказаны; миграционный зачёт шага 29 на гонку не переносится; финальный verifier 167/167 exit 0 (первый проход 166/167 — сбой записи свидетельства, снимок собственного запуска отсутствовал, снимок сохранён, кандидат без изменений); DT_TEXTREL confirmed неблокирующее (link exit 0; переносимость не установлена) — ACT metadata, не дефект кандидата; production/build/tests без изменений от HEAD и task-start; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step33/check-independence-actual-runs-step33.md (sha256 {IND}) — Executor ses_d46ee7ff7ffe4r0hJJZfKEW3m2 pdca-executor opencode-go/muse-ember-1.1#max 95 assistant records, 0 errors vs CHECK ses_d46e732dcffe6Nw4LU9hHIrxvM pdca-check openai/gpt-6.2-sol#high 8 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=33/r=1/n=1/3, первый CHECK, без corrective attempts; подтверждённых дефектов кандидата нет). Record остаётся OPEN pending retrospective; пакет retrospective-step33-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 33 scope inputs (без check.md/overlay). DT_TEXTREL сохранён как confirmed неблокирующее ACT metadata (link-migrationawait.log, exit 0; переносимость не установлена). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 34 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector источники, race/sequential-cancel/faultreg/after/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step33/{run_step33.py, verify_step33.py, collect_compat33.py, race_predicate33.py, open_status33.py, scaffold33.py, adapt_runner33.py, adapt_verify33.py, make_packet33.py, build_packet33.py, freeze_status33.py, copy_checkpoint_freeze33.py}"
assert cf_anchor in sec, "changed-files anchor"
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step33/{{check-report-step33-accepted.md, check-independence-actual-runs-step33.md, check-receipt-step33-ready.md}} → припиненные accepted вердикт CHECK (ses_d46e732dcffe6Nw4LU9hHIrxvM) + отдельная actual-run независимость + ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)\n"
     f"- .pdca/issue-104-105/rv1/step33/{{retrospective-step33-ready.md, build_retro_packet33.py, make_ready33.py, open_act_status33.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики ready/ACT-open (record OPEN, продукт без изменений)")
sec=sec[:j2]+add+sec[j2:]
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step33.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step33.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1443915/1443915); ready receipt собран packaging-only; CHECK accepted при n=1/3, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned; DT_TEXTREL confirmed неблокирующее); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 34 не открыт.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned (ses_d46e732dcffe6Nw4LU9hHIrxvM; step-33 race slice accepted at N=33/r=1/n=1/3 — accepted only the controlled success/cancellation race after confirmed yield, #105 whole preserved; criteria verified against plan-step33-boundary.md and original #105 (judgeable, covering the slice, non-contradictory, remaining #105 requirements not removed); 105-CANCEL-RACE-1 met (all four race runs exit 0: after confirmed yield both attempts entered on different OS threads while the same Task was WaitingForActivation, the winner gate depended on the loser entry BEFORE the terminal transition — success mode cancel already inside the Cancel() callback, cancel mode success already inside its method — winner true/loser false with status unchanged, excluding a sequential second call after termination), 105-CANCEL-RACE-2 met (each run: CLR continuation passed the same opaque token directly to the C ABI trampoline, one claim, one resume of the same frame, one terminal outcome; success 42/35 outcomeKind=0; cancellation kind=3/code=32031 with no result/fault extraction; repeated trampoline did not resume the frame; three loop dispatches on the loop owner while pending, test waits delivered no resume; exactly one cmpxchg pre/post lowering), 105-CANCEL-RACE-3 met (single handle release follows outcome extraction; loop owner destroyed child/parent once each after trampoline return then released the token; both retired probes refused; all four RaceHost runs exit 0 with build/run argv, target x86_64-pc-linux-gnu, LLVM 14.0.0, .NET SDK 10.0.401, GCC 11.4.0 preserved); no confirmed defects in the slice; overlapping attempt intervals proven, simultaneous internal TaskCompletionSource CAS explicitly NOT claimed; final verifier 167/167 exit 0 (first pass 166/167 exit 1 was an evidence-recording failure — its own snapshot missing — preserved, candidate unchanged); DT_TEXTREL confirmed non-blocking (link exit 0, portability not established), no candidate defects; no production/build/test changes vs HEAD/task-start; cancellation/release/destroy races/ABA/GC-stress/metrics/mixed prototype unproven, Step 29 migration credit not transferred to the race, #105 remains open; route CHECK->ACT); actual-run independence pinned separately (DO ses_d46ee7ff7ffe4r0hJJZfKEW3m2 muse-ember-1.1#max 95 records 0 errors vs CHECK ses_d46e732dcffe6Nw4LU9hHIrxvM gpt-6.2-sol#high 8 records 0 errors, no failover) | step33/check-report-step33-accepted.md (sha256 {ACC}); step33/check-independence-actual-runs-step33.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 33 (accepted race scope recorded: 105-CANCEL-RACE-1..3 met at first CHECK n=1, no corrective attempts; DT_TEXTREL preserved as confirmed non-blocking ACT metadata; record stays OPEN pending retrospective; Step 33 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 33 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 34 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector sources, race/sequential-cancel/faultreg/after/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step33/retrospective-step33-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 33)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step33 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
