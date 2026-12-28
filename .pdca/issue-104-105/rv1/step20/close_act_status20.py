#!/usr/bin/env python3
"""Close accepted ACT for Step 20 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step20"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="e19101c55ff5554dc7171945659717516c406e042db96aa0faf99bbe59587fc5", sha(STATUS)
retro=sha(STEP+"/retrospective-step20.md"); acc=sha(STEP+"/check-report-step20-accepted.md"); pkt=sha(STEP+"/retrospective-step20-ready.md")
assert open(STEP+"/retrospective-step20.md").read().rstrip().endswith("**Сигнал завершения: ретроспектива готова.**")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
i=t.index("20 → basis:"); j=t.index("20 → basis:")+5000
seg=t[i:j]
assert "→ verdict: pending" in seg
seg=seg.replace("→ verdict: pending","→ verdict: accepted (CHECK ses_d47e38777ffeGEqidf5dXwKeoX at N=20/r=1/n=1/3, first CHECK, no corrective attempts)",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 20 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 20 closed N=20/r=1/n=1/3 (ACT completed))"
t=t[:li]+line+t[lj:]
si=t.index("### Step 20\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `pending`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 20): ACCEPTED по независимому CHECK (104-READ-ALLOC-1..3 met при n=1/3, первый CHECK; дефектов кандидата не подтверждено). Принятый результат: раздельный отчёт по аллокациям успешного реального uv_fs_read через сгенерированную корутину в O0/direct/small — 3 серии × 100 успешных чтений после прогрева: ровно 1 аллокация кадра и 40 запрашиваемых байт на чтение (frame free 1/чтение, caller ramp+32); request/buffer/adapter/libuv internals и unattributed в окнах — 0 аллокаций / 0 байт **в пределах перехвата** (не доказательство отсутствия вне него); общий итог считается один раз без двойного счёта (frame 1/40 на чтение; остальные категории 0). Evidence: do-report-step20.md; observation-step20.md; check-report-step20-accepted.md (sha256 {acc}); check-independence-actual-runs-step20.md (отдельно); логи runs 001–003 (+first-failed)/verify/probe-semantics (+first-failed)/compat; сырые трейсы build/run-001..003/trace.bin. Ограничения: не-PLT выделения (glibc-internal/pthread/ld/mmap), TID потока pread, другие конфигурации/параллельность/пути ошибок не установлены; встроенные request/buffer отделены от аллокаций. Ретроспектива припинована дословно (step20/retrospective-step20.md, sha256 {retro}; сигнал: ретроспектива готова) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 20 выполняется сразу после closure-записи узким манифестом, включающим исходники host/interposer, наблюдение/do-report, канонические IR/объект run-001, сырые трейсы/analysis всех прогонов и воспроизводимый рецепт со свидетельствами (скрипты, отчёты CHECK/независимости/receipt+packet, логи, retrospective), plan и checkpoint-логи boundary/freeze, этот status — не status в одиночку; сгенерированные executable/библиотеки (host20, alloctrace.so), дубли run-002/003 IR/объектов, probes-бинарники, core dumps, секреты и посторонние пути в манифест не входят (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает; исходящие счётчики N=20/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step20/retrospective-step20.md (дословный оригинал ses_d47e38777ffeGEqidf5dXwKeoX — сессия CHECK; пакет: retrospective-step20-ready.md sha256 {pkt}). Уроки: (1) измерительный инструмент — перед серийными прогонами коротко проверять всю цепочку (интерпозер собран и загружен, трасса появилась, парсер распознал контрольное событие); успешный выход хоста сам по себе не подтверждает, что замер состоялся; (2) атрибуция — на сгенерированном коде с неполным unwind проверять прямой адрес возврата вместе с указателем на кадр, не полагаться только на backtrace(); (3) границы измерения — хранить сырые счётчики и отдельно обозначать измеренный ноль, исключённые фазы и ненаблюдаемые события; отсутствие событий worker threads относится только к охвату перехвата, TID потока pread не измерялся. Категории: измерительный инструмент, атрибуция, границы измерения. Пределы: выводы — только последовательное успешное чтение O0/direct/small на этом стенде, не другие конфигурации или полная стоимость процесса; новых проверок в ретроспективе не было. Сигнал завершения: ретроспектива готова.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step20/retrospective-step20.md → припиненная дословно ретроспектива шага 20 (ses_d47e38777ffeGEqidf5dXwKeoX; сигнал: ретроспектива готова; sha256 {retro})
- .pdca/issue-104-105/rv1/step20/{{close_act_status20.py, commit_local20.py}} → closure-запись ACT + локальный автокоммит принятого шага 20 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 20 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step20-boundary.md + boundary/freeze checkpoint логи из rv1/logs + step20/пути шага 20 (исходники host20/interposer + probes/worker_probe.cpp; наблюдение/do-report; канонические build/run-001 IR/объект; сырые трейсы и analysis всех прогонов; скрипты run/verify/probe/compat/open/freeze/packet/receipt/retro/close/commit, отчёты CHECK/независимости/ретроспектива, логи) несмотря на /.pdca/* в .gitignore; provisioning log и принятые входы шагов 9/10/15/17/18/19 только hash-check'ятся и повторно не добавляются; сгенерированные executable/библиотеки (host20, alloctrace.so в build и probes), дубли run-002/003 IR/объектов, core dumps, секреты и посторонние пути исключены. Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d47e38777ffeGEqidf5dXwKeoX; signal: retrospective ready); Step 20 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; outgoing counters N=20/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 20 authorized and executed immediately after this write with narrow explicit manifest incl. host20/interposer sources + observation/do-report + canonical run-001 IR/object + raw traces/analysis of all runs + reproducible recipe/scripts/logs/reports + plan/checkpoint refs (status in commit = this snapshot; generated executables/libraries/duplicate run-002/003 IR-objects/probe binaries/core/secrets and prior accepted inputs excluded; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | step20/retrospective-step20.md (sha256 {retro}); step20/check-report-step20-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"ACT closed step20 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
