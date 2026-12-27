#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step24"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47a6a95fffeQ2LM7S8s5wV62S")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="65a4c180e8251d6e7321ae925b1e27329a9c28de"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
OBS=sha(STEP+"/observation-step24.md"); DO=sha(STEP+"/do-report-step24.md"); PKT=sha(STEP+"/check-packet-step24-pending-attestation.md")
VER=sha(STEP+"/logs/verify-step24.log")
assert OBS=="e5aea46c671fb2995b6b1f978474d2aa90313f682ca5cde6b551c8ca466d7b9e", OBS
assert DO=="6f1d41d6928ff90ee60f3bf562b80262be6a25d09d3d44400a1a129355c5ffc4", DO
assert PKT=="7fe4a9a84730771472c8c853983dea9989e2a39547d9c378a4c6890b8a85fcb6", PKT
assert VER=="96cab8e0f6e1e29e0de948468ac5c0cbab6c727d3adcdd6d70e85ee9c6a339ad", VER
assert SES=="ses_d47a6a95fffeQ2LM7S8s5wV62S", SES
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:200]
    t=t.replace(old,new,cnt)
# 1 Steps index evidence
rep("→ evidence: .pdca/issue-104-105/rv1/step24/ (candidate in progress; overlay pdca-dotnet)",
    f"→ evidence: .pdca/issue-104-105/rv1/step24/ (candidate FROZEN pending primary attestation (observation-step24.md sha256 {OBS}; do-report-step24.md sha256 {DO}; check-packet-step24-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 80/80 PASS, compat PASS); overlay pdca-dotnet)")
# 2 Current step tail
rep(f"; Step 24 opened N=24/r=1/n=1/3 by fresh sole writer {SES})\nNext-step seed:",
    f"; Step 24 opened N=24/r=1/n=1/3 by fresh sole writer {SES}; Step 24 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 80/80 PASS; compat PASS))\nNext-step seed:")
# 3 Checkpoint anchor
anchor=f"Step 24 opened at n=1 by fresh sole writer {SES} под N=24/r=1/n=1/3 против этой пары."
assert anchor in t
t=t.replace(anchor, anchor+f" Step 24 candidate FROZEN pending attestation (observation-step24.md sha256 {OBS}; do-report-step24.md sha256 {DO}; check-packet-step24-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step24.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации.",1)
# 4 Step 24 DO result
rep("pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step24/).",
    f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step24/observation-step24.md (sha256 {OBS}); do-report-step24.md (sha256 {DO}); check-packet-step24-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). Диагностический отчёт #105 (105-BASE-1..3): фактическая CLR-декларация InteropProbe.Reader.ReadAsync(): Task<System.Int32> доказана метаданными изолированной fixture (InteropProbe.dll sha256 6dbcaf7a…e5c7c4; blob 00001512390108 = GENERICINST/CLASS/TypeRef-ряд14 Task`1/1×I4); 7 реальных .kolt-образцов прогнаны через frontend CLI parse/--dump-ast/check (21 прогон): a-obtain exit 0 accepted, b-await exit 1 KFE0002(5,27) call-on-non-name, b2-member exit 0 accepted синтаксически, c-direct exit 1 тот же KFE0002 в callee, d-generic exit 1 KFE0002(3,20), e-suspend exit 1 KFE0002(3,1)+(5,27), p-proposed exit 1 KFE0002(4,32)+(5,27); frontend check = parse+ownership only (без binding). Semantic binder не запускался: Kolt.Semantic.dll отсутствует (test-s exit 1), stage-0 требует Java (build.sh need_kotc), java -version в этом диспетче exit 127 наблюдаемо релевантно только этому этапу, provisioning не выполнялся; предсказания binder'а (KSE0008 по неподдерживаемому возврату Task<int> — декодер только Int32/Boolean/Void; KSE0017 member access сверх IntArray.size) помечены PREDICTED по исходникам и не объявляются проверенными. Managed dll2klib GetAwaiter + bir2cir AwaitPlan/CLR state machines описаны как managed support, не native и не отсутствие managed await. Verifier 80/80 PASS (logs/verify-step24.log sha256 {VER}); первый проход 72/80 сохранён first-failed (формулировки verifier/отчёта, образцы и логи не менялись); compat + task-start PASS (1002 tracked-пути только .pdca/). Native execution, end-to-end и executed Cross-thread поведение не заявляются; все остальные требования #105 сохранены. Вердикт принадлежит CHECK.")
# 5 Changed files
old_cf="- .pdca/status/issue-104-105.md → открытие шага 24 (память/координаты/Checkpoint/Step 24 record/Progress log); история шагов 1–23, исторический STOP и retrospective-campaign.md сохранены без изменений"
assert old_cf in t
rep(old_cf, old_cf+f"""
- .pdca/issue-104-105/rv1/step24/observation-step24.md → диагностический отчёт о границе компилятора (105-BASE-1..3): fixture-метаданные, 7 образцов × frontend-стадии, observed vs PREDICTED, managed vs native, первый пробел и неизвестное
- .pdca/issue-104-105/rv1/step24/{{samples/*.kolt, fixture/, inspector/}} → изолированные реальные .kolt-образцы, CLR fixture InteropProbe.Reader.ReadAsync(): Task<int> и metadata-inspector (не компиляторные этапы)
- .pdca/issue-104-105/rv1/step24/{{do-report-step24.md, check-packet-step24-pending-attestation.md}} → DO-отчёт, CHECK-пакет pending attestation (полный check.md + выбранные секции pdca-coder/pdca-dotnet + PLAN дословно; не ready receipt)
- .pdca/issue-104-105/rv1/step24/{{run_step24.py, run_inspector2.py, verify_step24.py, collect_compat24.py, open_status24.py, build_packet24.py, freeze_status24.py, copy_checkpoint_freeze24.py}} → runner/verifier/compat и bookkeeping-скрипты
- .pdca/issue-104-105/rv1/step24/logs/* → свидетельства (21 frontend-прогон + AST, metadata-inspector2, builds, env/java/compiler-identity, verify 80/80 + first-failed 72/80, compat + task-start PASS)""")
# 6 Git state paragraph Step 24
rep("status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 24 opening; boundary pair attested pre-open sha256 9708bf5e…79626148, cmp exit 0), tracked в HEAD 65a4c180e8251d6e7321ae925b1e27329a9c28de как принятый шаг 23; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.",
    "status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 24 opening + freeze; boundary pair attested pre-open sha256 9708bf5e…79626148, cmp exit 0), tracked в HEAD 65a4c180e8251d6e7321ae925b1e27329a9c28de как принятый шаг 23; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись. Freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step24.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.")
# 7 Progress rows
row1=f"{NOW} | DO | r1 | n=1 | diagnostic evidence recorded (recording-time row; per-log UTC inside logs): opened Step 24 against primary-attested boundary pair sha256 9708bf5e…ba779626148 (cmp exit 0, 920955/920955); fixture InteropProbe.dll sha256 6dbcaf7a…e5c7c4 build exit 0, metadata inspector exit 0 (Reader public static, ReadAsync public static 0 generic params, sig blob 00001512390108 = GENERICINST CLASS TypeRef-row14 Task`1 1xI4; first inspector2 build exit 1 CS1061 TypeSpecifications absent, fixed same attempt); frontend CLI dll sha256 906965ce…fa022f2 (sources unchanged since task-start a35bd10c) 21 runs: a-obtain 0/0/0 accepted, b-await 1 KFE0002(5,27), b2-member 0/0/0, c-direct 1 KFE0002(5,27), d-generic 1 KFE0002(3,20), e-suspend 1 KFE0002(3,1)+(5,27), p-proposed 1 KFE0002(4,32)+(5,27) (parse/ast/check per sample, logs/run-frontend-*.log + frontend-summary.log); semantic binder NOT run (Kolt.Semantic.dll absent test-s exit 1, stage-0 Java/koltc build.sh need_kotc, java -version exit 127 observed relevant-only, no provisioning) — KSE0008/KSE0017 labelled PREDICTED from sources; verify_step24 first pass 72/80 FAIL preserved (logs/verify-step24-first-failed.log, wording) then 80/80 PASS exit 0; compat + task-start PASS (1002 tracked .pdca-only); managed GetAwaiter/bir2cir described managed-only; no native execution claim, accepted #104 artifacts hash-unchanged, no production/normal-build/existing-test changes | step24/logs/frontend-summary.log; metadata-inspector2.log; verify-step24.log; compat-step24.log; task-start-compat-step24.log; observation-step24.md\n"
row2=f"{NOW} | DO | r1 | n=1 | Step 24 candidate FROZEN pending attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify 80/80 PASS, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run; no commit/push/PR/fetch/provisioning/GitHub-status | step24/do-report-step24.md; step24/check-packet-step24-pending-attestation.md; logs/external-checkpoint-copy-freeze-step24.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen step24 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
