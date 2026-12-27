#!/usr/bin/env python3
"""Step 34 ACT-open bookkeeping (accepted at first CHECK n=1/3;
candidate unchanged). Pins accepted CHECK + separate independence,
aligns Step 34 phase DO->ACT, keeps record OPEN pending the mandatory
retrospective (packet ready), preserves counters/candidate/history and
DT_TEXTREL as non-blocking ACT metadata. No Step 35 opening, no commit,
no external refresh in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step34"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"
PAIR="d57706caeda7692a22e34e9c0f6b9e9f3ce60e1beba1b90ed28b30af78f0e15f"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step34-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step34.md")
RETRO=sha(STEP+"/retrospective-step34-ready.md")
OBS="2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c"
DO="0cce0ea14778224c65ff196a710b7778964121ef3a62f65ced047fec3ff3e6c3"
PKT="64b93ddc9069055084a058f6dd0eea422caaffe320427f6d6ffe70b5d918343c"
READY="d90218445de391676628e6c3071f7833f5ff92bbb2e5a2085f2db12ce5cb3520"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step34.md")==OBS
assert sha(STEP+"/compiler/kolt_late_native.py")=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
assert sha(STEP+"/host/Program.cs")=="3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421"
assert sha(STEP+"/fixture-cancel/Reader.cs")=="c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5"
assert sha(STEP+"/check-receipt-step34-ready.md")==READY
assert sha(STEP+"/check-packet-step34-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep("late predicate PASS); overlay pdca-dotnet)",
    "late predicate PASS); CHECK accepted (ses_d46d7ff08ffedqtTIH7Lz7RIDH at N=34/r=1/n=1/3; 105-LATE-CALLBACK-1..3 met; DT_TEXTREL confirmed non-blocking, no candidate defect); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
anchor=f"Step 34 opened at n=1 by fresh sole writer {SES} под N=34/r=1/n=1/3 против этой пары. Step 34 candidate FROZEN pending attestation (observation-step34.md sha256 {OBS}; do-report-step34.md sha256 {DO}; check-packet-step34-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step34.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1504267/1504267; mtimes 2026-12-28 01:17:57 +0500 / 01:17:57 +0500; log: logs/external-checkpoint-copy-freeze-step34.log); ready receipt check-receipt-step34-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d46d7ff08ffedqtTIH7Lz7RIDH) принял шаг 34 — 105-LATE-CALLBACK-1..3 met на неизменённом кандидате при n=1/3 (принят только упорядоченный late callback: yield → teardown при WaitingForActivation → завершение того же CLR Task → фактический вызов ранее зарегистрированного continuation → отказ stage10 до обращения к освобождённому состоянию, без resume и без повторного destroy; живой контроль after прошёл напрямую с результатом 42; verifier 202/202; DT_TEXTREL confirmed неблокирующее, дефектов кандидата нет); независимость actual-run аттестована отдельно (check-independence-actual-runs-step34.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 35 не открыт и не выбран.",1)
marker="### Step 34\n"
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
CHECK accepted выполнен (ses_d46d7ff08ffedqtTIH7Lz7RIDH; припинен accepted verdict: .pdca/issue-104-105/rv1/step34/check-report-step34-accepted.md, sha256 {ACC}): вердикт `accepted` при N=34/r=1/n=1/3 — принят только упорядоченный late callback после teardown, #105 целиком не принят; критерии сверены с plan-step34-boundary.md и исходным #105 (для среза полны, непротиворечивы и проверяемы; остальные требования #105 не сняты); 105-LATE-CALLBACK-1 met (compile/llc/link логи связывают Kolt-исходник с загруженной библиотекой, каждый этап exit 0; в обоих late-прогонах exit 0 видны одна регистрация на pending Task, подтверждённый yield, три диспетчеризации цикла и teardown при WaitingForActivation, только затем тот же Task перешёл в RanToCompletion и зарегистрированный continuation вошёл с теми же handle, token и объектом Task — не ручная проба), 105-LATE-CALLBACK-2 met (в обоих late-прогонах фактический callback получил stage=10 и -2147483648; claim и resume остались 0, извлечения исхода и повторного destroy не было; проверки IR и моста verify-step34.log:160–189 подтверждают, что ветка отказа проверяет реестр по значению указателя до чтения полей token; живой контроль CancelHost after seed7 exit 0 прошёл напрямую с CLR-потока в тот же native frame с одним resume и результатом 42), 105-LATE-CALLBACK-3 met (child и parent уничтожены по одному разу, token и адаптерный handle освобождены по одному разу, liveRoots=0 ещё до завершения Task; один терминальный переход Task, закрытая корутина результата не выдала; callback использовал отдельно живущие данные замыкания и retired-реестра, а не освобождённую frame/token; команды, exit codes и среда зафиксированы: x86_64-pc-linux-gnu, LLVM 14.0.0, .NET 10.0.401); подтверждённых дефектов в границах шага нет; совместимость с HEAD и task-start baseline exit 0, изменения ограничены .pdca/; финальный verifier 202/202 exit 0; предел доказательства — высокая уверенность для двух контролируемых прогонов с одним token на процесс; гонки callback с teardown, ABA, forced GC и общая конкурентная безопасность не проверены; DT_TEXTREL confirmed неблокирующее (link exit 0; переносимость не установлена) — ACT metadata, не дефект кандидата; production/build/tests без изменений от HEAD и task-start; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step34/check-independence-actual-runs-step34.md (sha256 {IND}) — Executor ses_d46dfd095ffe26J4B2Nvd75Jl5 pdca-executor opencode-go/muse-ember-1.1#max 86 assistant records, 0 errors vs CHECK ses_d46d7ff08ffedqtTIH7Lz7RIDH pdca-check openai/gpt-6.2-sol#high 7 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=34/r=1/n=1/3, первый CHECK, без corrective attempts; подтверждённых дефектов кандидата нет). Record остаётся OPEN pending retrospective; пакет retrospective-step34-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 34 scope inputs (без check.md/overlay). DT_TEXTREL сохранён как confirmed неблокирующее ACT metadata (link-migrationawait.log, exit 0; переносимость не установлена). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 35 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector источники, late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step34/{run_step34.py, verify_step34.py, collect_compat34.py, late_predicate34.py, open_status34.py, scaffold34.py, adapt_runner34.py, adapt_verify34.py, adapt_host34.py, adapt_predicate34.py, make_packet34.py, build_packet34.py, freeze_status34.py, copy_checkpoint_freeze34.py}"
assert cf_anchor in sec, "changed-files anchor"
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step34/{{check-report-step34-accepted.md, check-independence-actual-runs-step34.md, check-receipt-step34-ready.md}} → припиненные accepted вердикт CHECK (ses_d46d7ff08ffedqtTIH7Lz7RIDH) + отдельная actual-run независимость + ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)\n"
     f"- .pdca/issue-104-105/rv1/step34/{{retrospective-step34-ready.md, build_retro_packet34.py, make_ready34.py, open_act_status34.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики ready/ACT-open (record OPEN, продукт без изменений)")
sec=sec[:j2]+add+sec[j2:]
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step34.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step34.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1504267/1504267); ready receipt собран packaging-only; CHECK accepted при n=1/3, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned; DT_TEXTREL confirmed неблокирующее); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 35 не открыт.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned (ses_d46d7ff08ffedqtTIH7Lz7RIDH; step-34 late-callback slice accepted at N=34/r=1/n=1/3 — accepted only the verified order yield -> teardown -> completion of the same CLR Task -> actual invocation of the registered continuation -> refusal before access to freed state, #105 whole preserved; criteria verified against plan-step34-boundary.md and original #105 (complete for this slice, non-contradictory, judgeable, remaining #105 requirements not removed); 105-LATE-CALLBACK-1 met (compile/llc/link logs bind the Kolt source to the loaded library, each stage exit 0; in both late runs exit 0 one registration on a pending Task, confirmed yield, three loop dispatches and teardown at WaitingForActivation are visible, only then did the same Task reach RanToCompletion and the registered continuation enter with the same handle, token and Task object — not a manual probe), 105-LATE-CALLBACK-2 met (in both late runs the actual callback received stage=10 and -2147483648; claim and resume stayed 0, no outcome extraction and no repeat destroy; IR/bridge checks verify-step34.log:160-189 confirm the refusal branch checks the registry by pointer value before reading token fields; live control CancelHost after seed7 exit 0 passed directly from the CLR thread into the same native frame with one resume and result 42), 105-LATE-CALLBACK-3 met (child and parent destroyed once each, token and adapter handle released once each, liveRoots=0 before the Task completed; one terminal Task transition, closed coroutine issued no result; callback used separately-living closure and retired-registry data, not the freed frame/token; commands, exit codes and environment recorded: x86_64-pc-linux-gnu, LLVM 14.0.0, .NET 10.0.401); compatibility vs HEAD and task-start baseline exit 0 confined to .pdca/, final verifier 202/202 exit 0, no confirmed defects in slice bounds; proof limit high confidence for two controlled runs with one token per process — callback/teardown races, ABA, forced GC and general concurrent safety not verified, #105 remains open; DT_TEXTREL confirmed non-blocking (link exit 0, portability not established), no candidate defects; no production/build/test changes vs HEAD/task-start; route CHECK->ACT); actual-run independence pinned separately (DO ses_d46dfd095ffe26J4B2Nvd75Jl5 muse-ember-1.1#max 86 records 0 errors vs CHECK ses_d46d7ff08ffedqtTIH7Lz7RIDH gpt-6.2-sol#high 7 records 0 errors, no failover) | step34/check-report-step34-accepted.md (sha256 {ACC}); step34/check-independence-actual-runs-step34.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 34 (accepted late-callback scope recorded: 105-LATE-CALLBACK-1..3 met at first CHECK n=1, no corrective attempts; DT_TEXTREL preserved as confirmed non-blocking ACT metadata; record stays OPEN pending retrospective; Step 34 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 34 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 35 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector sources, late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step34/retrospective-step34-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 34)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step34 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
