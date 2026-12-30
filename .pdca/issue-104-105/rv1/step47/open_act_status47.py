#!/usr/bin/env python3
"""Step 47 sole writer ACT opening: pin accepted CHECK verdict + independence,
align Step 47 phase DO->ACT, record stays OPEN pending retrospective."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step47"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "00642baf0b5dedd0f98350fd99bdc1575273cd77"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC = sha(STEP + "/check-report-step47-accepted.md"); IND = sha(STEP + "/check-independence-actual-runs-step47.md"); PKT = sha(STEP + "/retrospective-step47-ready.md")
assert PKT == "618e69d96115156a055444b0c5dc0ea443e4c113ae2199dab178784e4ad036c0", PKT
pre = sha(STATUS)
assert pre == "123a0acb84346554a9aad3dd5ac6d47bc3a4b2283fb7ff48ca7e583be9f2f6b1", pre
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert head == HEAD and top == WT and br == "experiment/104-105-native-async", (head, top, br)
assert open(STEP + "/retrospective-step47-ready.md", encoding="utf-8").read().splitlines()[-1] == "<!-- end CHECK handoff -->"
t = open(STATUS, encoding="utf-8").read()
i = t.index("\n### Step 47\n"); j = t.index("\n#### Changed files", i)
seg = t[i:j]
old_phase = "- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase) == 1, seg.count(old_phase)
seg = seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`", 1)
anchor_act = "\n#### ACT record\n"
assert seg.count(anchor_act) == 1
accepted_text = ("\nCHECK финальный выполнен на первом CHECK (ses_d45e69971fferHHDEk5f3zH9vk; припинен accepted verdict: .pdca/issue-104-105/rv1/step47/check-report-step47-accepted.md, sha256 " + ACC + "): вердикт `accepted` при N=47/r=1/n=1/3 — принят один воспроизводимый сценарий (сгенерированный reverse P/Invoke-адаптер перехватил исключение на стороне CLR, native-код вернул явный ABI-исход ошибки, managed-вызывающий получил ровно один отказ после возврата из native); #105 целиком не принят; 105-SYNC-FAULT-1 met (compile exit 0; IL/дизассемблирование связывают generated caller, Cdecl P/Invoke, native kernel и косвенный вызов зарегистрированного callback; fault-трасса строки 10–21 — один вход в fixture и реальный InvalidOperationException invocation=1 arg=13), 105-SYNC-FAULT-2 met (строки 20–37: THROW→CATCH→native12→native13→LINK5 error→один MixedFaultException; код -2147483647 на всём пути; ветвь ошибки возвращается до арифметики, стадий 11/2/3 и успешного возврата нет; именно продолжение native после CATCH, а не exit 0, доказывает отсутствие unwinding через C ABI для этого вызова; stderr пуст), 105-SYNC-FAULT-3 met (IL хоста GCHandle.Alloc/Free + setter; корень создан до регистрации, регистрация очищена после последнего использования, handle освобождён ровно один раз до выхода; тот же порядок в двух успешных запусках; scoped lend не используется), backward-compatible met (успехи 7→49 и 1000→6007 exit 0; verify47 67/67 exit 0; HEAD/task-start сравнения без изменений production/штатной сборки/существующих тестов, пины шага 46 совпали; стартовые 32 passed не новый прогон и не full gate); блокирующих дефектов нет; для seed 13 опровергнуты альтернативы «callback отсутствовал», «ошибку подставил хост», «native прошёл успешную ветвь»; высокая уверенность ограничена этим вызовом на зафиксированной сборке; containment других исключений, коллизия сентинеля на всём Int, cleanup под forced GC и полная приёмка #105 не доказаны; маршрут CHECK→ACT; локальный автокоммит после retrospective closure, без публикации. Независимость actual-run (отдельно, literal primary attestation из host DB): step47/check-independence-actual-runs-step47.md (sha256 " + IND + "; DO ses_d45ee0a58ffeRttJZlVzrjVa5U opencode-go/muse-ember-1.1#max 123 записи 0 ошибок, CHECK ses_d45e69971fferHHDEk5f3zH9vk openai/gpt-6.2-sol#high 12 записей 0 ошибок — разные модели на фактических прогонах).\n")
seg = seg.replace(anchor_act, accepted_text + anchor_act, 1)
old_act = "\n#### ACT record\n\npending\n"
assert seg.count(old_act) == 1, seg.count(old_act)
seg = seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 48 не открыт.\n", 1)
t = t[:i] + seg + t[j:]
row = f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 47 (accepted fault scope recorded: 105-SYNC-FAULT-1..3 met at n=1/3 on first CHECK — generated reverse-P/Invoke adapter caught the controlled InvalidOperationException on the CLR side (fixture THROW invocation=1 arg=13), native stub/kernel returned explicit ABI sentinel -2147483647 via stages 12/13 with no success branch (no stages 11/2/3, would-be 85 not delivered), generated caller threw exactly one MixedFaultException after native return (LINK5 nativeReturned=true), post-CATCH native continuation proves no unwinding through the C ABI for this call, stderr empty; rooted handle acquired before registration, cleared after last use, freed exactly once before exit, same order in both success runs; scoped lend not used in this slice; backward-compatible met (successes 7->49, 1000->6007 exit 0; verify47 67/67 exit 0; HEAD/task-start diffs exit 0 confined to .pdca/, step-46 pins match, starting 32 passed not a new run/full gate); no blocking candidate defects, alternatives missing-callback/host-substituted-code/success-branch refuted for seed 13, high confidence limited to this call on the frozen build; containment of other exceptions, ABI sentinel collision-freedom over whole Int range, forced-GC cleanup and full #105 acceptance remain uncredited/open, #105 remains open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 47 phase field aligned DO->ACT at the actual transition; retrospective packet ready (only act.md Retrospective section verbatim + exact Step 47 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 48 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/sources (compiler, samples incl. probes, fixture, bridge, host, inspector)/scripts/logs incl. first-failed constructions and inspect logs, pending packet + ready receipt, CHECK accepted report, independence pinned (retrospective verdict pinned at closure), plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step47/retrospective-step47-ready.md (sha256 {PKT}); step47/check-report-step47-accepted.md (sha256 {ACC}); step47/check-independence-actual-runs-step47.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 47)\n"
assert t.endswith("\n")
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"ACT opened step47 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
