#!/usr/bin/env python3
"""Step 29 ACT-open bookkeeping (accepted at first CHECK n=1/3;
candidate unchanged). Pins accepted CHECK + separate independence,
aligns Step 29 phase DO->ACT, keeps record OPEN pending the mandatory
retrospective (packet ready), preserves counters/candidate/history and
DT_TEXTREL as non-blocking ACT metadata. No Step 30 opening, no commit,
no external refresh in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step29"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04"
PAIR="d5a3e50faaa98383b6d80bd63bd9fc0aa73673f8e1371e015c05ac977d17ecca"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step29-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step29.md")
RETRO=sha(STEP+"/retrospective-step29-ready.md")
OBS="68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875"
DO="251a63150e16caef268740cbc947ad4094eb91acd84436efc4ef81a1c83c6d63"
PKT="08c9d418bfc2dc64e0f7e80adab8cb532deefc1ca353c56d3ed3136e36a99689"
READY="9ec3d27fd9ecbdab980a4da9c563ad4cfd1d5352e53f2acd9e53d170d3c4dcdf"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step29.md")==OBS
assert sha(STEP+"/compiler/kolt_migration_native.py")=="e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306"
assert sha(STEP+"/host/Program.cs")=="a204f24e839eaaefeb652c1c876f1b4867d2f69860ed7499b79942fa918eddb2"
assert sha(STEP+"/check-receipt-step29-ready.md")==READY
assert sha(STEP+"/check-packet-step29-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
# 1 Steps index (unique step29 evidence tail)
rep("same-executable predicate PASS); overlay pdca-dotnet)",
    "same-executable predicate PASS); CHECK accepted (ses_d4721e832ffeL09Ax3jrHFVmek at N=29/r=1/n=1/3; 105-MIGRATION-1..4 met; DT_TEXTREL confirmed non-blocking, no candidate defect); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
# 2 Checkpoint append after step29 freeze sentence (unique via PKT hash anchor)
anchor=f"Step 29 candidate FROZEN pending attestation (observation-step29.md sha256 {OBS}; do-report-step29.md sha256 {DO}; check-packet-step29-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step29.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1220010/1220010; mtimes 2026-12-27 23:57:22 +0500 / 23:57:22 +0500; log: logs/external-checkpoint-copy-freeze-step29.log); ready receipt check-receipt-step29-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d4721e832ffeL09Ax3jrHFVmek) принял шаг 29 — 105-MIGRATION-1..4 met на неизменённом кандидате при n=1/3 (OS TID 384023→384024 внутри той же корутины до/после await, A жив при resume на B, 7+35=42 на B; DT_TEXTREL confirmed неблокирующее, дефектов кандидата нет); независимость actual-run аттестована отдельно (check-independence-actual-runs-step29.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 30 не открыт и не выбран.",1)
# 3 Step 29 section scoped edits
marker="### Step 29\n"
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
CHECK accepted выполнен (ses_d4721e832ffeL09Ax3jrHFVmek; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step29/check-report-step29-accepted.md, sha256 {ACC}): вердикт `accepted` при N=29/r=1/n=1/3 — принят один сценарий принудительной миграции той же сгенерированной Kolt-корутины с OS-потока A на отличный OS-поток B при живом A (#105 целиком не принят); 105-MIGRATION-1 met (Task pending при входе в await и после возврата из корутины; на A yield acknowledgement и три выполненные операции цикла при pending, только затем gate; после возобновления на B нативная проба зафиксировала живой A), 105-MIGRATION-2 met (внутри readValue.coro непосредственно до suspend и при входе в resume сняты OS TID 384023→384024 с теми же token и frame; IR placement/lowering survival проверены; во всех пяти прогонах одна пара проб, разные TID, живой A — при этом shortcut «42 или TID одного callback» явно refuted: completed/Task-only контролы тем же предикатом отклонены exit 1), 105-MIGRATION-3 met (handle 1/taskId 1 от регистрации до единственного извлечения 35 на B; frame seed привязан IR и наблюдением; три запуска seed=7 дали 42, seed 0/10 дали 35/45), 105-MIGRATION-4 met (gate после подтверждённого yield; CLR worker вызывает C ABI trampoline напрямую тем же opaque token; один claim/resume, отказ повтора, сигнал после trampoline до destroy на A; обе frame/token/Task handle освобождены по одному разу; A-stack exclusion задокументирована; ожидание сигнала после gate resume не доставляет); дополнительные rerun runner/verifier CHECK exit 0 (149/149), target x86_64-pc-linux-gnu + pinned LLVM 14.0.0, production/build/tests без изменений от task-start; confirmed неблокирующее DT_TEXTREL (link exit 0; библиотека работает на проверенном target, переносимость не установлена) — ACT metadata, не дефект кандидата; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step29/check-independence-actual-runs-step29.md (sha256 {IND}) — Executor ses_d472816d7ffepQvHIakTtVHwiV pdca-executor opencode-go/muse-ember-1.1#max 95 assistant records, 0 errors vs CHECK ses_d4721e832ffeL09Ax3jrHFVmek pdca-check openai/gpt-6.2-sol#high 9 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=29/r=1/n=1/3, первый CHECK, без corrective attempts; дефектов кандидата не подтверждено). Record остаётся OPEN pending retrospective; пакет retrospective-step29-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 29 scope inputs (без check.md/overlay). DT_TEXTREL сохранён как confirmed неблокирующее ACT metadata (link-migrationawait.log, exit 0; переносимость не установлена). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 30 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector источники, migration/fastcompleted/obtain/sensitivity/regression свидетельства, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step29/{run_step29.py, verify_step29.py, collect_compat29.py, migration_predicate29.py, run_predicate_receipt29.py, open_status29.py, build_packet29.py, freeze_status29.py, copy_checkpoint_freeze29.py, mechanical_rename29.py, rewrite_verify29.py, diag_migration_pred.py}"
assert cf_anchor in sec, "changed-files anchor"
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step29/{{check-report-step29-accepted.md, check-independence-actual-runs-step29.md, check-receipt-step29-ready.md}} → припиненные дословно accepted вердикт CHECK (ses_d4721e832ffeL09Ax3jrHFVmek) + отдельная actual-run независимость + ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)\n"
     f"- .pdca/issue-104-105/rv1/step29/{{retrospective-step29-ready.md, build_retro_packet29.py, make_ready29.py, open_act_status29.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики ready/ACT-open (record OPEN, продукт без изменений)")
sec=sec[:j2]+add+sec[j2:]
srep("Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step29.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step29.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Freeze-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1220010/1220010); ready receipt собран packaging-only; CHECK accepted при n=1/3, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned; DT_TEXTREL confirmed неблокирующее); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 30 не открыт.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim (ses_d4721e832ffeL09Ax3jrHFVmek; step-29 forced-migration slice accepted at N=29/r=1/n=1/3 — 105-MIGRATION-1 met (Task pending at await entry and after coroutine return on A; yield ack + 3 loop operations while pending before gate; native probe recorded A alive after B resume), 105-MIGRATION-2 met (OS TIDs 384023->384024 inside readValue.coro immediately before suspend and at resume entry, same token/frame, IR placement and lowering survival verified, one probe pair with distinct TIDs and live A in all five runs; 42-or-callback-TID shortcut refuted), 105-MIGRATION-3 met (handle 1/taskId 1 registration to single extraction of 35 on B; frame seed tied by IR/observation; seed7 x3 ->42, seed0->35, seed10->45), 105-MIGRATION-4 met (gate only after confirmed yield; CLR worker directly calls C ABI trampoline with same opaque token; exactly one claim/resume, repeat refused, signal after trampoline return before destroys on A; both frames/token/Task handle released exactly once; A-stack exclusion documented; host outcome wait after gate does not deliver resume); additional CHECK reruns of run/verify exit 0 (149/149), x86_64-pc-linux-gnu + pinned LLVM 14.0.0, no production/build/test changes vs task-start; one confirmed non-blocking DT_TEXTREL finding (link exit 0, portability not established), no candidate defects under step criteria; fastpath/Task-only controls earn no migration credit; early/inline completion/races/failure/cancel/GC-stress/measurements/mixed prototype uncredited, #105 whole preserved; route CHECK->ACT); actual-run independence pinned separately (DO ses_d472816d7ffepQvHIakTtVHwiV muse-ember-1.1#max 95 records 0 errors vs CHECK ses_d4721e832ffeL09Ax3jrHFVmek gpt-6.2-sol#high 9 records 0 errors, no failover) | step29/check-report-step29-accepted.md (sha256 {ACC}); step29/check-independence-actual-runs-step29.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 29 (accepted forced-migration scope recorded: 105-MIGRATION-1..4 met at first CHECK n=1, no corrective attempts; DT_TEXTREL preserved as confirmed non-blocking ACT metadata; record stays OPEN pending retrospective; Step 29 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 29 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 30 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector sources, migration/fastcompleted/obtain/sensitivity/regression evidence, scripts/logs/reports incl. accepted verdict+independence+retrospective+ready receipt, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step29/retrospective-step29-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 29)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step29 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
