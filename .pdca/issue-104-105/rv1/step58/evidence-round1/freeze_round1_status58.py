#!/usr/bin/env python3
"""Step 58 evidence-round1 sole-writer status update: pin literal CHECK
(not accepted, ses_d455bc17fffeN9NfYz56q6xR8H, corrected phrase with «и»),
append evidence-only round-1 result to DO/CHECK records + progress rows.
Candidate artifacts and counters unchanged (N=58/r=1/n=1/3). After this
write: external checkpoint copy only, then status unchanged."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EV = WT + "/.pdca/issue-104-105/rv1/step58/evidence-round1"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
FREEZE_SHA = "e7a9f8ecb800181240c12a482febfe0d88ffc80d3f0053e5657e26923f7eb183"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
EVREP = sha(EV + "/evidence-report-step58-round1.md")
DIAGLOG = sha(EV + "/runs/run-diag-seed41-badmessage.log")
SUMMARY = sha(EV + "/logs/diag-summary.log")
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert top == WT and head == HEAD and SES.startswith("ses_"), (top, head, SES)
assert sha(STATUS) == FREEZE_SHA, sha(STATUS)
t = open(STATUS, encoding="utf-8").read()
assert "### Step 58\n" in t
def rep(old, new, cnt=1):
    global t
    assert t.count(old) == cnt, (t.count(old), old[:200])
    t = t.replace(old, new, cnt)

append_do = ("конкурентное освобождение, ABA, cleanup под forced GC, статические гарантии владения. #105 не завершён. Вердикт принадлежит CHECK.",
             "конкурентное освобождение, ABA, cleanup под forced GC, статические гарантии владения. #105 не завершён. Вердикт принадлежит CHECK.\n\n"
             f"Evidence round 1 (`step58-callback-fault-diagnostic`, evidence-only; кандидат и счётчики N=58/r=1/n=1/3 не изменены; уже доказанные Format/InvalidOperation запуски не повторялись): выполнен ровно один изолированный диагностический запуск на неизменных generated adapter (`build/generated-out/UnifiedFaultGenerated.dll` sha256 `19aa7d2b…`) и native-библиотеке (`libunifiedfault.so` sha256 `499d408d…`), привязки 17 кандидатных артефактов до/после равны (bindings unchanged). Evidence-only callback на seed 41 выбросил обычное исключение с переопределённым `Message`, чтение которого выбросило второе различимое обычное исключение. Фактическая трасса (`evidence-round1/runs/run-diag-seed41-badmessage.log` sha256 {DIAGLOG}): `CALLBACK_ADAPTER_ENTER` → `DIAG_FIXTURE_THROW` (BadMessageException) → `DIAG_MESSAGE_GETTER_ATTEMPT` → процесс завершён SIGABRT (exit=-6), stderr `Unhandled exception` со стеком get_Message → `ContainedAdjust` (generated ManagedCaller.cs:89); штатный возврат native с outcome 1, stages 12/13, LINK5, caller fault и cleanup в этом запуске отсутствуют (маркеры 0). Исход различен трассой и стеком, не exit code одним; вердикт recheck принадлежит CHECK. Отчёт: `evidence-round1/evidence-report-step58-round1.md` sha256 {EVREP}; summary `logs/diag-summary.log` sha256 {SUMMARY}.")
rep(*append_do)

def rep_in_step58(old, new):
    global t
    i = t.index("### Step 58\n")
    j = t.index(old, i)
    t = t[:j] + new + t[j + len(old):]

rep_in_step58("not run: DO not finished (candidate freeze pending)",
    f"round 1 at n=1: not accepted (CHECK ses_d455bc17fffeN9NfYz56q6xR8H; `105-SYNC-CONTAIN-1` met, `105-SYNC-CONTAIN-2` unverified blocking — виртуальный `Exception.get_Message` внутри обработчика до возврата 1, фактический исход не наблюдался; `105-SYNC-CONTAIN-3` met; привязка одной сборке зафиксирована в `logs/unifiedfault-summary.log` и `logs/verify-step58.log:139–149`; совместимость подтверждена) → маршрут CHECK → DO только сбор свидетельства; evidence-only DO round 1 выполнен на неизменных adapter/library (см. DO result выше; прерывание конверсии при чтении Message, SIGABRT exit=-6) → recheck CHECK pending; счётчики N=58/r=1/n=1/3 неизменны, замороженный кандидат неизменен (bindings до/после равны), #105 остаётся открытым")

old_tail = "build/unifiedfault.ll+unifiedfault-capability.json+generated/ManagedCaller.cs+UnifiedFaultGenerated.csproj+unifiedfault.o+libunifiedfault.so+metadata-descriptor*.json+*-out; runs/run-registered-*.log+run-missing-*.log+run-usage-*.log; logs/* (env/build/compiler/probes/inspector/il/nm/verify/compat/first-pass)"
rep(old_tail, old_tail + "\n"
    "- .pdca/issue-104-105/rv1/step58/evidence-round1/ → evidence-only диагностика раунда 1 (step58-callback-fault-diagnostic): evidence-report-step58-round1.md; diag/DiagProbe.cs (BadMessageException с бросающим Message getter, seed 41); host/Program.cs (diag-host на неизменных candidate adapter/library); run_diag58.py/freeze_round1_status58.py/copy_checkpoint_freeze58_round1.py; runs/run-diag-seed41-badmessage.log; logs/* (env/bindings-before/bindings-after/builds/inspector/diag-summary); build/* (diag/host выходы)")

row1 = (f"{NOW} | DO | r1 | n=1 | evidence-only round 1 recorded (step58-callback-fault-diagnostic; literal CHECK pinned: ses_d455bc17fffeN9NfYz56q6xR8H not accepted at N=58/r=1/n=1/3 — 105-SYNC-CONTAIN-1 met, -2 unverified blocking, -3 met; corrected phrase pinned exactly: привязка к одной сборке зафиксирована в `logs/unifiedfault-summary.log` и `logs/verify-step58.log:139–149`); candidate/counters unchanged (N=58/r=1/n=1/3, HEAD {HEAD}, no commit before acceptance), already-proven Format/InvalidOperation runs NOT repeated; ONE isolated diagnostic run on unchanged generated adapter (build/generated-out/UnifiedFaultGenerated.dll sha256 19aa7d2b…) and native library (libunifiedfault.so sha256 499d408d…), bindings of 17 candidate artifacts before/after identical (logs/bindings-before.log vs bindings-after.log, summary candidate_bindings_unchanged=True), diag host references frozen candidate DLL directly (copy hash matches), versions dotnet 10.0.401/python 3.10.12/target x86_64-pc-linux-gnu in env logs, exact argv/LD_LIBRARY_PATH preserved in run log; evidence-only callback seed 41 threw ordinary BadMessageException whose overridden Message getter threw second ordinary InvalidOperationException when read: trace HANDLE_ACQUIRED/CALLBACK_REGISTERED -> LINK1 -> stages 1/10 -> CALLBACK_ADAPTER_ENTER -> DIAG_FIXTURE_THROW -> DIAG_MESSAGE_GETTER_ATTEMPT -> process terminated SIGABRT exit=-6 with stderr Unhandled exception stack get_Message (DiagProbe.cs:29) at ContainedAdjust (generated ManagedCaller.cs:89); normal native return with fault outcome 1, stages 12/13, LINK5, exactly-one caller refusal, RESULT and cleanup markers all absent (counts 0) — conversion interrupted while reading Message before any C-ABI return, distinguished by trace+stack not exit code alone, no containment claimed from exit code; verdict belongs to recheck CHECK | step58/evidence-round1/evidence-report-step58-round1.md (sha256 {EVREP}); step58/evidence-round1/runs/run-diag-seed41-badmessage.log (sha256 {DIAGLOG}); step58/evidence-round1/logs/diag-summary.log (sha256 {SUMMARY}); logs/bindings-before.log; logs/bindings-after.log\n")
row2 = (f"{NOW} | DO | r1 | n=1 | Step 58 evidence-round1 FROZEN pending fresh primary attestation before recheck (evidence report sha256 {EVREP}; diag run sha256 {DIAGLOG} exit=-6 SIGABRT conversion interrupted at Message read, no native return/caller refusal in this diagnostic run; candidate bindings unchanged, counters N=58/r=1/n=1/3 unchanged); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; CHECK recheck not run in this dispatch; no commit/push/PR/fetch/provisioning/publication | step58/evidence-round1/evidence-report-step58-round1.md; step58/evidence-round1/logs/external-checkpoint-copy-freeze58-round1.log (written at copy)\n")
if not t.endswith("\n"):
    t += "\n"
t = t + row1 + row2
open(STATUS, "w", encoding="utf-8").write(t)
print(f"froze step58 round1 utc={NOW} evrep={EVREP} diaglog={DIAGLOG} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
