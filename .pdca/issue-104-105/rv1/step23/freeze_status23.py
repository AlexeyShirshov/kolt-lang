#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47be6d36ffepTo1w0gEMG56tR")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
REP=sha(STEP+"/final-report-104.md"); DO=sha(STEP+"/do-report-step23.md"); PKT=sha(STEP+"/check-packet-step23-pending-attestation.md")
VER=sha(STEP+"/logs/verify-step23.log")
assert REP=="614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9", REP
assert DO=="9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594", DO
assert PKT=="d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455", PKT
assert VER=="c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12", VER
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:200]
    t=t.replace(old,new,cnt)
# 1 Steps index: step23 evidence tail + frozen insertion before verdict
assert t.count("→ evidence: .pdca/issue-104-105/rv1/step23/ (candidate in progress; overlay нет)")>=1
rep("→ evidence: .pdca/issue-104-105/rv1/step23/ (candidate in progress; overlay нет)", f"→ evidence: .pdca/issue-104-105/rv1/step23/ (candidate FROZEN pending primary attestation (final-report-104.md sha256 {REP}; do-report-step23.md sha256 {DO}; check-packet-step23-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify 108/108 PASS, compat PASS); overlay нет)")
# 2 Current step tail append
rep(f"; Step 23 opened N=23/r=1/n=1/3 by fresh sole writer {SES})\nNext-step seed:",
    f"; Step 23 opened N=23/r=1/n=1/3 by fresh sole writer {SES}; Step 23 candidate FROZEN pending attestation (final-report sha256 {REP[:8]}…{REP[-8:]}; verify 108/108 PASS; compat PASS))\nNext-step seed:")
# 3 Checkpoint append after opening sentence
anchor=f"Step 23 opened at n=1 by fresh sole writer {SES} под N=23/r=1/n=1/3 против этой пары."
assert anchor in t
t=t.replace(anchor, anchor+f" Step 23 candidate FROZEN pending attestation (final-report-104.md sha256 {REP}; do-report-step23.md sha256 {DO}; check-packet-step23-pending-attestation.md sha256 {PKT}, PENDING attestation); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step23.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации.",1)
# 4 Step 23 DO result
rep("pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step23/).",
    f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step23/final-report-104.md (sha256 {REP}); do-report-step23.md (sha256 {DO}); check-packet-step23-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). Итоговый отчёт #104: callee-allocated frame storage при неизвестной цели (вызывающий передаёт только (seed, op, buf) и указатель функции; выбранный ramp делает coro.alloc→coro.size собственной цели→malloc→coro.begin; 40 B small / 72 B large, alignment 8 B; в проверенной конфигурации косвенный вход callq *%reg не меняет сигнатуру, не добавляет аллокаций — 1.000000 frame alloc/read и 40/72 B во всех 8 ячейках шага 17 — и не добавляет уровня для resume, уже косвенного через ResumeFn слота кадра; сравнение только внутри одной цели); sync C ABI шага 22 отделён от coroutine ABI (native-only, CLR/PInvoke/GC не заявляются); scoped GO для следующего прототипа/backend-проектирования в проверенной оболочке и scoped NO-GO для production backend/convention; блокеры B1–B5 отдельно от рисков R1–R8; оценка интеграции 39–76 человеко-дней по строкам с допущениями/исключениями; observed lifetimes отделены от static checker OWN-I1…I10 (не реализован); карта покрытия всех исходных требований #104 с genuine residuals без предрешения CHECK (реальный immediate rc<0 только injection, cancel-гонки, allocation failure, alignment >8 B, caller-allocated descriptor, stack upper bounds, causal timing, полное время реального чтения). Пределы сохранены/исправлены: Step18 без causal timing (hook, timer floor 21 нс, квант ≈11 нс), Step19 covered + UNKNOWN_malloc/UNKNOWN_free без верхней границы и не worst case, Step20 нули только в PLT-охвате O0/direct/small, Step21 wording исправлен (unmeasured = ни измеренный ноль, ни proven nonzero; замороженный артефакт шага 21 не меняется), Step22 native-only. Verifier 108/108 PASS (logs/verify-step23.log sha256 {VER}); первый проход 106/108 сохранён first-failed (строки ожиданий verifier, кандидат не менялся); compat + task-start PASS (22 коммита, 964 tracked-пути дельты только .pdca/). Вердикт принадлежит CHECK; отдельный gate по полному оригиналу #104 обязателен, принятие отчёта #105 не открывает.")
# 5 Changed files append bullets after opening bullet (unique step23 opening bullet)
old_cf="- .pdca/status/issue-104-105.md → открытие шага 23 (память/координаты/Checkpoint/Step 23 record/Progress log); история шагов 1–22, исторический STOP и retrospective-campaign.md сохранены без изменений"
assert old_cf in t
rep(old_cf, old_cf+f"""
- .pdca/issue-104-105/rv1/step23/final-report-104.md → итоговый отчёт #104 (ABI/storage, matched comparisons, stack, allocations, LOC/worker с исправленной формулировкой, lifetimes vs checker, sync separation, handoff, карта покрытия, блокеры/риски, оценка 39–76 ч-д)
- .pdca/issue-104-105/rv1/step23/{{do-report-step23.md, check-packet-step23-pending-attestation.md}} → DO-отчёт, CHECK-пакет pending attestation (полный check.md + PLAN дословно; не ready receipt)
- .pdca/issue-104-105/rv1/step23/{{verify_step23.py, collect_compat23.py, open_status23.py, freeze_status23.py}} → verifier/compat и bookkeeping-скрипты
- .pdca/issue-104-105/rv1/step23/logs/* → свидетельства (verify 108/108 PASS + first-failed 106/108, compat + task-start PASS)""")
# 6 Git state paragraph in Step 23 section (unique anchor)
rep("status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 23 opening; boundary pair attested pre-open sha256 b3aba746…e2d4066e, cmp exit 0), tracked в HEAD fa6f3bc5081a648d5a9d67354935e2670a499ba0 как принятый шаг 22; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись.",
    "status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 23 opening + freeze; boundary pair attested pre-open sha256 b3aba746…e2d4066e, cmp exit 0), tracked в HEAD fa6f3bc5081a648d5a9d67354935e2670a499ba0 как принятый шаг 22; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись. Freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step23.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.")
# 7 Progress rows
row1=f"{NOW} | DO | r1 | n=1 | documentary evidence recorded (recording-time row; per-log UTC inside logs): verify_step23 108/108 PASS exit 0 recomputing report numbers against accepted Steps 6/9/11-22 artifacts (frame 40/72B align8 and 1.000000 alloc/read all cells Step17, code-size table, spills/no-elision, Step18 hook medians 54-152ns with timer floor 21ns quantum ~11ns and no causal attribution, Step19 covered stack table with UNKNOWN_malloc/UNKNOWN_free and no worst-case claim, Step20 pooled 300 frame 1x40B with other categories 0 within PLT coverage, Step21 LOC 267/858 with corrected unmeasured wording neither zero nor proven nonzero, Step16/22 direct and sync-native numbers incl. n=4096 medians 11722/5872 ns/batch); first verifier pass 106/108 preserved (logs/verify-step23-first-failed.log, two wrong expectation strings in verifier, candidate unchanged); compat + task-start PASS (22 commits, 964 tracked delta paths all .pdca/, tracked diff vs HEAD status only); estimate row-sum 39-76 person-days recomputed; scoped GO/NO-GO, blockers B1-B5 vs risks R1-R8, full original-#104 coverage matrix with residuals and no CHECK pre-judgement; no new product runs/builds, no provisioning, accepted artifacts hash-unchanged | step23/logs/verify-step23.log; verify-step23-first-failed.log; compat-step23.log; task-start-compat-step23.log\n"
row2=f"{NOW} | DO | r1 | n=1 | Step 23 candidate FROZEN pending attestation (final-report sha256 {REP}; do-report sha256 {DO}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify 108/108 PASS, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run; no commit/push/PR/fetch/provisioning | step23/do-report-step23.md; step23/check-packet-step23-pending-attestation.md; logs/external-checkpoint-copy-freeze-step23.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen step23 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
