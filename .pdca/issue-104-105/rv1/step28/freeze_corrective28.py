#!/usr/bin/env python3
"""Corrective freeze for Step 28 fix 1 (n=2): coherent final status record
for the corrected candidate (loop dispatch), defect-history applied count
0->1, progress rows. Bookkeeping only; candidate unchanged here."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
BA="9ba9e49f63781e64e1108588f5efccb8596f823f28eebe681b4b9be7a155c008"
KEY="step28-pending-loop-dispatch-absent"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
OBS=sha(STEP+"/observation-step28.md"); DO=sha(STEP+"/do-report-step28.md"); PKT=sha(STEP+"/check-packet-step28-pending-attestation.md")
VER=sha(STEP+"/logs/verify-step28.log"); PEND=sha(STEP+"/logs/pending-summary.log"); RED=sha(STEP+"/logs/run-red-old-001.log")
CHK=sha(STEP+"/check-report-step28-recheck.md"); NEWHOST=sha(STEP+"/host/Program.cs")
assert SES=="ses_d4745dc82ffepUc9HpVyMiTQq8", SES
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
# Steps index
rep("corrective DO at n=2 in progress); overlay pdca-dotnet)",
    f"fix 1 applied at n=2); corrective candidate FROZEN pending primary attestation (observation-step28.md sha256 {OBS}; do-report-step28.md sha256 {DO}; check-packet-step28-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 134/134 PASS, compat PASS, comparable red/green); overlay pdca-dotnet)")
# Current step tail
rep(f"; Step 28 candidate FROZEN pending attestation (observation sha256 a3f3541d…11a422ce; verify 124/124 PASS; compat PASS))\nNext-step seed:",
    f"; Step 28 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 134/134 PASS; compat PASS); corrective freeze at n=2 (fix 1 applied for {KEY}))\nNext-step seed:")
# Checkpoint append
anchor="маршрут и критерии неизменны, миграция A→B не засчитывается."
assert t.count(anchor)>=1
t=t.replace(anchor, anchor+f" Corrective freeze шага 28 (n=2): исправленный кандидат (observation sha256 {OBS}; host Program.cs sha256 {NEWHOST}) заморожен после corrective-записи fix 1; копия этого финального status в тот же внешний путь выполняется сразу после записи; доказательство — logs/external-checkpoint-copy-freeze-step28.log; аттестация пары PENDING primary, до неё reliance нет и финальный ready receipt не выпускается; status после копии не изменяется.",1)
# DO result append after corrective-started sentence
rep("comparable red — сохранённый снимок старого хоста sensitivity/preserved/red-old-host/ (Program.cs sha256 802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e, PendingPendingHost e11ac5a7e7eb2e1cd69cc3228a42191995a7e0ac4df8880c774adc2fa2193dc2).",
    f"comparable red — сохранённый снимок старого хоста sensitivity/preserved/red-old-host/ (Program.cs sha256 802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e, PendingPendingHost e11ac5a7e7eb2e1cd69cc3228a42191995a7e0ac4df8880c774adc2fa2193dc2). Fix 1 выполнен только в хосте (Program.cs sha256 {NEWHOST}): pending-мода после HOST_YIELD_ACK pump’ит очередь трёх реальных несвязанных с resume работ на потоке-владельце (lib-bytes/lib-text/payload-checksum с результатами length/checksum/lines/weighted, taskState=Pending в каждой LOOP_DISPATCH_EXECUTED) и только затем открывает gate; generated-библиотека sha256 067dc548…5dae, IR, мост, fixture и маршрут continuation→trampoline→same-frame resume не изменены. Comparable red/green на том же argv и той же библиотеке: RED (пересобранный из сохранённого исходника старый хост, logs/run-red-old-001.log sha256 {RED}) exit 0 RESULT=OK result=42 без единого LOOP_DISPATCH_EXECUTED; GREEN пять pending-прогонов (seed 7×3, 0, 10) exit 0, в каждом ровно три LOOP_DISPATCH_EXECUTED строго между HOST_YIELD_ACK и HOST_COMPLETING_GATE при taskState=Pending, loopDispatched=3, результаты работ сверены верификатором с фактическим файлом библиотеки; suspend/resume/42, claim=1, reprobe-refused, lifetime/destroy/token-release и контроли (fastcompleted claim=0/register=0, obtain bridges 1/0/0/0/0, sensitivity, int, 10 negatives) снова зелёны тем же раннером (pending-summary sha256 {PEND}); первая red-попытка с apphost-без-dll (exit 154) сохранена в logs/first-corrective-failed/, полный red-вывод пересобран из сохранённого исходника (logs/build-red-old-host.log exit 0). Verifier 134/134 PASS (verify-step28.log sha256 {VER}); compat + task-start PASS; шаги 24–27 артефакты hash-checked неизменны. Dispatch никогда не доставляет resume; миграция A→B, раннее/inline completion, гонки, failure/cancel, GC и измерения не заявляются. Кандидат заморожен pending primary attestation + CHECK (recheck).")
# CHECK record append after recheck paragraph
rep("следующая попытка того же шага и ревизии (n=2 при старте коррекции); для повторного CHECK нужен сопоставимый прогон red (исходный кандидат) vs green (исправленный); миграция A→B и отложенные требования #105 не засчитаны.",
    "следующая попытка того же шага и ревизии (n=2 при старте коррекции); для повторного CHECK нужен сопоставимый прогон red (исходный кандидат) vs green (исправленный); миграция A→B и отложенные требования #105 не засчитаны. Corrective fix 1 применён при n=2 (кандидат заморожен pending attestation; comparable red/green и dispatch-трассы — в DO result выше); recheck — после свежей primary attestation corrective freeze-пары.")
# Defect history applied count 0 -> 1
rep("fixes applied: 0 (corrective DO started at n=2, fix 1 in progress)",
    "fixes applied: 1 (corrective DO at n=2; queue pump of unrelated work on loop-owner thread between yield ACK and gate in pending host mode, comparable red/green)")
# Changed files bullets after corrective-start bullet
marker="- .pdca/issue-104-105/rv1/step28/{check-report-step28-recheck.md, sensitivity/preserved/red-old-host/, corrective_start28.py}"
i=t.index(marker); j=t.index("\n", i)
add=(f"\n- .pdca/issue-104-105/rv1/step28/host/Program.cs → corrective fix 1 (n=2): очередь реальных несвязанных работ (lib-bytes/lib-text/payload-checksum) pump’ится на потоке-владельце между HOST_YIELD_ACK и gate; LOOP_DISPATCH_EXECUTED + loopDispatched=3; библиотека/IR/мост/fixture без изменений\n"
     f"- .pdca/issue-104-105/rv1/step28/{{observation-step28.md, do-report-step28.md}} → corrective-секции (§11 / fix 1): comparable red/green, dispatch-трассы, сверка результатов работ верификатором; прежние версии сохранены как observation-step28-r1.md / do-report-step28-r1.md\n"
     f"- .pdca/issue-104-105/rv1/step28/{{run_step28.py, verify_step28.py, build_packet28c.py, make_packet28c.py, freeze_corrective28.py}} → обновлённые раннер (red-сборка/прогон, dispatch-порядок), верификатор (134/134, dispatch+red проверки), corrective-пакет и freeze-скрипты\n"
     f"- .pdca/issue-104-105/rv1/step28/logs/* (corrective) → run-red-old-001 + build-red-old-host, 5 новых pending трасс с LOOP_DISPATCH_EXECUTED, pending-summary с red, first-corrective-failed (exit 154 apphost-only), verify 134/134, compat PASS")
t=t[:j]+add+t[j:]
# Git state line
old_git=f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 28 opening + freeze; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 27; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись. Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step28.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается."
assert old_git in t, "git line anchor"
t=t.replace(old_git,
    f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 28 opening + freeze + corrective n=2; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 27; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись. Corrective freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step28.log; прежний freeze-лог сохранён как step28/logs/external-checkpoint-copy-freeze-step28-r1.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",1)
row1=f"{NOW} | DO | r1 | n=2 | corrective evidence recorded (recording-time row; per-log UTC inside logs): opened corrective Step 28 at n=2 against round-1 attested pair sha256 b0770302…eda7e2928b1f0 (cmp exit 0, 1144762/1144762) with recheck CHECK pinned (sha256 {CHK}); sole candidate change is the pending host mode (Program.cs sha256 {NEWHOST}): after HOST_YIELD_ACK the loop-owner thread pumps a queue of three real work items unrelated to resume delivery (lib-bytes file read+checksum, lib-text read+line count, in-memory payload weighted checksum), each traced LOOP_DISPATCH_EXECUTED with taskState=Pending on the owner thread/osTid, before Reader.CompletePending opens the gate; generated library/IR/bridge/fixtures unchanged (libpendingawait.so sha256 067dc548…5dae); comparable RED from the preserved original host source rebuilt by the runner (build-red-old-host exit 0) against the same library: exit 0 RESULT=OK result=42 with zero LOOP_DISPATCH_EXECUTED (logs/run-red-old-001.log sha256 {RED}); GREEN five pending runs exit 0 (seed 7 x3, seed0, seed10): exactly three dispatch events each between ACK and gate while Pending, loopDispatched=3, work results recomputed by verifier from the actual library artifact, then unchanged direct continuation->trampoline same-frame resume to single 42, claim=1, reprobe refused, lifetime/destroy/token-release exactly once; fastcompleted/obtain/sensitivity/int/negative controls green again (pending-summary sha256 {PEND}); first red attempt apphost-only exit 154 preserved in logs/first-corrective-failed/; verify_step28 134/134 PASS exit 0 (logs/verify-step28.log sha256 {VER}); compat + task-start PASS backward-compatible; Steps 24-27 artifacts hash-checked unchanged; dispatch never delivers resume, A->B migration/early completion/races/failure/cancel/GC/measurements not claimed or credited | step28/logs/pending-summary.log; run-red-old-001.log; run-pending-001.log; verify-step28.log; compat-step28.log; task-start-compat-step28.log; observation-step28.md\n"
row2=f"{NOW} | DO | r1 | n=2 | Step 28 corrective candidate FROZEN pending attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify 134/134 PASS, compat PASS, red/green comparable); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/remote/publication | step28/do-report-step28.md; step28/check-packet-step28-pending-attestation.md; logs/external-checkpoint-copy-freeze-step28.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective frozen step28 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} pkt={PKT} ver={VER}")
