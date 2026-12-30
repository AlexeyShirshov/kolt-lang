#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step25"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d477e6318ffegcJ4HxBXmAsPqQ")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="b013c37a8661c2b0eda5a68e78336282531a1d40"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
OBS=sha(STEP+"/observation-step25.md"); DO=sha(STEP+"/do-report-step25.md"); PKT=sha(STEP+"/check-packet-step25-pending-attestation.md")
VER=sha(STEP+"/logs/verify-step25.log")
assert OBS=="9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26", OBS
assert DO=="783b21b9d79a11cec30f7e53ee2b49f6101ebc19b05ea0ff4a92f957aa2cb6ea", DO
assert PKT=="7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832", PKT
assert VER=="08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa", VER
assert SES=="ses_d477e6318ffegcJ4HxBXmAsPqQ", SES
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:200]
    t=t.replace(old,new,cnt)
# 1 Steps index evidence
rep("→ evidence: .pdca/issue-104-105/rv1/step25/ (candidate in progress; overlay pdca-coder)",
    f"→ evidence: .pdca/issue-104-105/rv1/step25/ (candidate FROZEN pending primary attestation (observation-step25.md sha256 {OBS}; do-report-step25.md sha256 {DO}; check-packet-step25-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 128/128 PASS, compat PASS); overlay pdca-coder)")
# 2 Current step tail
rep(f"; Step 25 opened N=25/r=1/n=1/3 by fresh sole writer {SES})\nNext-step seed:",
    f"; Step 25 opened N=25/r=1/n=1/3 by fresh sole writer {SES}; Step 25 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 128/128 PASS; compat PASS))\nNext-step seed:")
# 3 Checkpoint anchor
anchor=f"Step 25 opened at n=1 by fresh sole writer {SES} под N=25/r=1/n=1/3 против этой пары."
assert anchor in t
t=t.replace(anchor, anchor+f" Step 25 candidate FROZEN pending attestation (observation-step25.md sha256 {OBS}; do-report-step25.md sha256 {DO}; check-packet-step25-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step25.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации.",1)
# 4 Step 25 DO result
rep("pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step25/).",
    f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step25/observation-step25.md (sha256 {OBS}); do-report-step25.md (sha256 {DO}); check-packet-step25-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). Первый исполняемый синхронный Kolt → native срез #105 (105-SRC-NATIVE-1..3): изолированный компилятор compiler/kolt_native.py (sha256 55ad73d4…74106da) — общий recursive-descent emitter документированного Int-поднабора без имён образцов и заранее заготовленных тел — компилирует фактические .kolt-функции compute(a: Int, b: Int): Int с локалами в LLVM IR (target x86_64-pc-linux-gnu), opt -passes=verify и llc -O0 exit 0, nm показывает T compute, C-хост генерируется из сигнатуры IR, native-прогоны с runtime-аргументами: v1 (a*3+b; t-7) = 19,-7,-12,21,818 и v2 (a*5+b; t+11) = 51,11,0,59,1082 на (7,5),(0,0),(-3,4),(10,-2),(123,456) — контролируемая правка тела при тех же аргументах меняет и вычисление IR (mul 3/sub 7 → mul 5/add 11), и все результаты; v3 двухлокальная проба = 40,32,-16; всего 13 успешных native-прогонов + expected-negative no-args exit 2 отдельно; 5 unsupported образцов (suspend, Task<Int>, .await(), строка, неизвестное имя) отклонены exit 1 с диагностикой unsupported без выходного файла. Закреплённый user-local LLVM 14.0.0 по абсолютным путям с записанным LD_LIBRARY_PATH, gcc 11.4.0 только для линковки хоста; Context7 по LLVM LangRef с оговоркой о версии записан в observation. Verifier 128/128 PASS (logs/verify-step25.log sha256 {VER}), независимый evaluator пересчитывает все результаты; compat + task-start PASS (1076 tracked-путей только .pdca/, 24 коммита). Task/suspension/CLR interop и полный Reader.ReadAsync() не заявляются и не засчитываются; все остальные требования #105 сохранены. Вердикт принадлежит CHECK.")
# 5 Changed files
old_cf="- .pdca/status/issue-104-105.md → открытие шага 25 (память/координаты/Checkpoint/Step 25 record/Progress log); история шагов 1–24, исторический STOP и retrospective-campaign.md сохранены без изменений"
assert old_cf in t
rep(old_cf, old_cf+f"""
- .pdca/issue-104-105/rv1/step25/observation-step25.md → отчёт шага 25 (105-SRC-NATIVE-1..3): поднабор и граница, фактические .kolt-источники, сгенерированный IR и diff контролируемой правки, native-результаты, unsupported-отказы, toolchain/LD_LIBRARY_PATH, рецепт, пределы
- .pdca/issue-104-105/rv1/step25/{{compiler/kolt_native.py, samples/*.kolt}} → изолированный прототип-компилятор поднабора и фактические образцы (3 поддерживаемых + 5 unsupported)
- .pdca/issue-104-105/rv1/step25/{{do-report-step25.md, check-packet-step25-pending-attestation.md}} → DO-отчёт, CHECK-пакет pending attestation (полный check.md + выбранные секции pdca-coder дословно + PLAN дословно; не ready receipt)
- .pdca/issue-104-105/rv1/step25/{{run_step25.py, verify_step25.py, build_observation25.py, collect_compat25.py, open_status25.py, build_packet25.py, freeze_status25.py, copy_checkpoint_freeze25.py}} → runner/verifier/compat и bookkeeping-скрипты
- .pdca/issue-104-105/rv1/step25/logs/* → свидетельства (compile/opt/llc/nm/objdump/link + 13 native-прогонов + no-args expected-negative, 5 unsupported, env/tool-identity, artifact-manifest, verify 128/128, compat + task-start PASS)""")
# 6 Git state paragraph Step 25
rep("status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 25 opening; boundary pair attested pre-open sha256 8df4119a…04fc2517, cmp exit 0), tracked в HEAD b013c37a8661c2b0eda5a68e78336282531a1d40 как принятый шаг 24; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.",
    "status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 25 opening + freeze; boundary pair attested pre-open sha256 8df4119a…04fc2517, cmp exit 0), tracked в HEAD b013c37a8661c2b0eda5a68e78336282531a1d40 как принятый шаг 24; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись. Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step25.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.")
# 7 Progress rows
row1=f"{NOW} | DO | r1 | n=1 | source-dependent evidence recorded (recording-time row; per-log UTC inside logs): opened Step 25 against primary-attested boundary pair sha256 8df4119a…fc2517 (cmp exit 0, 958753/958753); isolated compiler compiler/kolt_native.py sha256 55ad73d4…74106da (general subset emitter, no sample names/hard-coded results) compiled actual .kolt v1/v2/v3: opt -passes=verify exit 0, llc -O0 -mtriple=x86_64-pc-linux-gnu exit 0, nm T compute, gcc-linked generated hosts exit 0; 13 native runs exit 0 (v1 19,-7,-12,21,818; v2 51,11,0,59,1082; v3 40,32,-16) + no-args expected-negative exit 2 recorded separately; controlled v1->v2 body edit at same signature/args changed IR computation (mul3/sub7 -> mul5/add11) and every result; 5 unsupported samples exit 1 unsupported-diagnostic no-output; pinned LLVM 14.0.0 absolute tools with recorded LD_LIBRARY_PATH, Context7 LangRef consulted (version caveat), gcc 11.4.0; verify_step25 128/128 PASS exit 0; compat + task-start PASS (24 commits, 1076 tracked .pdca-only); Task/suspension/CLR excluded, #105 whole not credited, accepted #104/Step24 artifacts unchanged, no production/normal-build/existing-test changes | step25/logs/native-summary.log; unsupported-summary.log; verify-step25.log; compat-step25.log; task-start-compat-step25.log; observation-step25.md\n"
row2=f"{NOW} | DO | r1 | n=1 | Step 25 candidate FROZEN pending attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify 128/128 PASS, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run; no commit/push/PR/fetch/provisioning/GitHub-status | step25/do-report-step25.md; step25/check-packet-step25-pending-attestation.md; logs/external-checkpoint-copy-freeze-step25.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen step25 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
