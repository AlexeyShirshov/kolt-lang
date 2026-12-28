#!/usr/bin/env python3
"""Step 45 sole writer ACT opening: pin accepted CHECK verdict + independence,
align Step 45 phase DO->ACT, record stays OPEN pending retrospective."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step45"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "b0e56ada0a60f536feee31d1c1eaeedc534a9bf2"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC = sha(STEP + "/check-report-step45-accepted.md"); IND = sha(STEP + "/check-independence-actual-runs-step45.md"); PKT = sha(STEP + "/retrospective-step45-ready.md")
assert PKT == "bcce8d96dc35c54fda624c38d2b8ef9e740041553daec2d5e4347d8e5dda5f26", PKT
assert ACC == "a98cb165260aeb94329755b1eef8804719e9905048d4a4e4383df64411e6d965", ACC
assert IND == "f5098764154241fe76de9eabd0976dcba1d04c9c3a64af36330b94fdbbc85889", IND
pre = sha(STATUS)
assert pre == "adfa6574f6ac2be747c9cd5d99c75ec0a4cee6c10dd22f688bff5cfe6d027d12", pre
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert head == HEAD and top == WT and br == "experiment/104-105-native-async", (head, top, br)
assert open(STEP + "/retrospective-step45-ready.md", encoding="utf-8").read().splitlines()[-1] == "<!-- end CHECK handoff -->"
t = open(STATUS, encoding="utf-8").read()
i = t.index("\n### Step 45\n"); j = t.index("\n#### Changed files", i)
seg = t[i:j]
old_phase = "- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase) == 1, seg.count(old_phase)
seg = seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`", 1)
anchor_act = "\n#### ACT record\n"
assert seg.count(anchor_act) == 1
accepted_text = ("\nCHECK финальный выполнен на первом CHECK (ses_d46034f82ffe83QMOURp78lfFm; припинен accepted verdict: .pdca/issue-104-105/rv1/step45/check-report-step45-accepted.md, sha256 " + ACC + "): вердикт `accepted` при N=45/r=1/n=1/3 — принят только замороженный результат batch crossover; точка смены преимущества не установлена ни с принудительной blocking GC, ни без неё, различимый знак только на контрольном batch 0; 105-CROSSOVER-1 met (verify-прогоны exit 0: IL/native == модель, контрольные точки совпадают; ordinary P/Invoke без SuppressGCTransition по метаданным обеих сборок; alloc-дельта измеряемого managed-потока 0 в 2928 интервалах серии A, вызовов в теле native-ядра нет; отличия от #62 задокументированы), 105-CROSSOVER-2 met (серия A forced: 3298/3306 пар SuspendEEStop == forcedCalls; серия B 60 трасс: пересечение по интервалу конкретного batch относительно inner/outer окон; uncertain не наблюдалось при ширинах событий ≤1752 нс и native-часов ≤41 нс; в control подтверждённых окон внутри измеряемых интервалов нет — не утверждение об отсутствии обычной GC), 105-CROSSOVER-3 met (verify45 exit 0, 35/35; все 12 сочетаний размер×режим по 122 rep; batch0 +6.197 [+6.053, +6.300] нс/batch без forced GC и +8.010 [+7.698, +8.339] с forced GC; все десять ненулевых первичных интервалов включают ноль; batch0 — контроль вызова, не замер на итерацию; интерполяции нет), backward-compatible met (diffs vs HEAD/task-start exit 0 только .pdca/, baseline 32 passed не full gate); одно неблокирующее подтверждённое замечание по 105-CROSSOVER-3: формулировка paired/bootstrap объединяет разные результаты (при forced GC парная квартильная оценка даёт различимый минус только на 65536, bootstrap — начиная с 4096; чувствительность к методу, не основание заявлять crossover; первичный вывод верен); высокая уверенность ограничена хостом/runtime/сборкой, серия A меряет полные пути, серия B только классифицирует, отсутствие crossover не доказано; маршрут CHECK→ACT; локальный автокоммит после retrospective closure, без публикации. Независимость actual-run (отдельно, literal primary attestation из host DB): step45/check-independence-actual-runs-step45.md (sha256 " + IND + "; DO ses_d460e5d8cffelGdlR1wV4Tp6fq opencode-go/muse-ember-1.1#max 83 записи 0 ошибок, CHECK ses_d46034f82ffe83QMOURp78lfFm openai/gpt-6.2-sol#high 14 записей 0 ошибок — разные модели на фактических прогонах).\n")
seg = seg.replace(anchor_act, accepted_text + anchor_act, 1)
old_act = "\n#### ACT record\n\npending\n"
assert seg.count(old_act) == 1, seg.count(old_act)
seg = seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 46 не открыт.\n", 1)
t = t[:i] + seg + t[j:]
row = f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 45 (accepted batch-crossover scope recorded: 105-CROSSOVER-1..3 met at n=1/3 on first CHECK — crossover point NOT established with or without forced blocking GC, distinguishable sign only at control batch0 (+6.197ns/batch [+6.053,+6.300] control, +8.010 [+7.698,+8.339] forced), all ten non-zero primary intervals include zero/inconclusive-not-zero, batch0 is a call control, no interpolation; forced series A traces 3298/3306 suspend pairs==forcedCalls, series B 60 traces per-batch inner/outer classification with uncertain=0 observed at widths <=1752ns/<=41ns, control no confirmed windows inside measured intervals (not a no-ordinary-GC claim); one non-blocking confirmed remark on paired/bootstrap wording (forced paired quartile resolves only 65536, bootstrap from 4096 — method sensitivity not claimed), primary conclusion stands; full 105-S2, lend/lend mutable, eligibility, failure-path containment, concurrent ABA, cleanup under forced GC remain uncredited/open, absence of crossover not proven, #105 remains open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 45 phase field aligned DO->ACT at the actual transition; retrospective packet ready (only act.md Retrospective section verbatim + exact Step 45 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 46 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/sources (timing+classify hosts, kernels, inspector, calibrator)/scripts/logs incl. first-failed constructions and diag/inspect logs, pending packet + ready receipt, CHECK accepted report, independence pinned (retrospective verdict pinned at closure), plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step45/retrospective-step45-ready.md (sha256 {PKT}); step45/check-report-step45-accepted.md (sha256 {ACC}); step45/check-independence-actual-runs-step45.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 45)\n"
assert t.endswith("\n")
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"ACT opened step45 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
