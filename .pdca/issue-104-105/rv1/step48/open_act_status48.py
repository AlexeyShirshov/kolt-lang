#!/usr/bin/env python3
"""Step 48 sole writer ACT opening: pin accepted CHECK verdict + independence,
align Step 48 phase DO->ACT, record stays OPEN pending retrospective."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step48"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "0a037f52365105c1b3b04a0af43b33bde6cb8e41"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC = sha(STEP + "/check-report-step48-accepted.md"); IND = sha(STEP + "/check-independence-actual-runs-step48.md"); PKT = sha(STEP + "/retrospective-step48-ready.md")
assert PKT == "25fec45ef5e0b49291437c3f0a80b8db78d037f1aa92d436350df79ec54aed7d", PKT
pre = sha(STATUS)
assert pre == "13baead64713e863b153376d5728a7e453add8be521edc655fb346c2808017f1", pre
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert head == HEAD and top == WT and br == "experiment/104-105-native-async", (head, top, br)
assert open(STEP + "/retrospective-step48-ready.md", encoding="utf-8").read().splitlines()[-1] == "<!-- end CHECK handoff -->"
t = open(STATUS, encoding="utf-8").read()
i = t.index("\n### Step 48\n"); j = t.index("\n#### Changed files", i)
seg = t[i:j]
old_phase = "- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase) == 1, seg.count(old_phase)
seg = seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`", 1)
anchor_act = "\n#### ACT record\n"
assert seg.count(anchor_act) == 1
accepted_text = ("\nCHECK финальный выполнен на первом CHECK (ses_d45d8bf22ffeu77ucwdjaGbCav; припинен accepted verdict: .pdca/issue-104-105/rv1/step48/check-report-step48-accepted.md, sha256 " + ACC + "): вердикт `accepted` при N=48/r=1/n=1/3 — принято документированное правило допуска 105-S4 для изолированного синхронного прототипа; #105 и кампания остаются открыты; 105-ELIGIBILITY-1 met (правило определяет допустимые типы, операции и границы вызовов; компиляция исходного образца и смыслового варианта exit 0; решения выделяют ADAPTER_ROUTE отдельно от нативного кода, IR варианта отражает seed+2, вызов scaleHelper и другую арифметику — применение правила, а не неизменный шаблон), 105-ELIGIBILITY-2 met (метаданные fixture различают точную Adjust(int):int и однотипную Triple; IL подтверждает generated ordinary Cdecl P/Invoke; четыре запуска EligibilityHost exit 0 через generated stub+адаптер, возвращённое Adjust-значение поступает в нативное продолжение: 7→49, 0→7, 5→82, 10→142; подменённый/отсутствующий дескрипторы отклонены до генерации), 105-ELIGIBILITY-3 met (rejected-triple exit 1 ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter — отказ на границе допуска, не парсер и не runtime missing-callback; IR/capability/managed не созданы; все 9 проб exit 1 без выходов), backward-compatible met (сравнения с HEAD и стартовой базой exit 0, изменения только .pdca/, production/штатная сборка/существующие тесты не изменены; verify48 182/182 exit 0; стартовые 32 passed не новый прогон и не full gate); блокирующих дефектов не подтверждено; первый неуспешный запуск варианта сохранён (результат 82 верен, учёт счётчика не знал два события scaleHelper; итоговые трассы проверяют оба отдельно); высокая уверенность для проверенных синхронных входов на зафиксированной среде x86-64/LLVM 14/.NET 10.0.401; произвольное разбиение программы, другие адаптеры, containment вне случая шага 47, missing-callback/acquire-denied, ABA и cleanup под forced GC не установлены; маршрут CHECK→ACT; локальный автокоммит после retrospective closure, без публикации. Независимость actual-run (отдельно, literal primary attestation из host DB): step48/check-independence-actual-runs-step48.md (sha256 " + IND + "; DO ses_d45df03d5ffeIlidkuTcKNWwIc opencode-go/muse-ember-1.1#max 86 записей 0 ошибок, CHECK ses_d45d8bf22ffeu77ucwdjaGbCav openai/gpt-6.2-sol#high 16 записей 0 ошибок — разные модели на фактических прогонах).\n")
seg = seg.replace(anchor_act, accepted_text + anchor_act, 1)
old_act = "\n#### ACT record\n\npending\n"
assert seg.count(old_act) == 1, seg.count(old_act)
seg = seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 49 не открыт.\n", 1)
t = t[:i] + seg + t[j:]
row = f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 48 (accepted eligibility scope recorded: 105-ELIGIBILITY-1..3 met at n=1/3 on first CHECK — documented rule 105-S4 defines permitted types/operations/call boundaries and is compiler-applied to the original Kolt sample (byte-identical Step 40, seeds 7->49/0->7) and a semantic variant (variantKernel/scaleHelper, Adjust(seed+2), helper(mid)-7; seeds 5->82/10->142), whose IR reflects the changed argument/helper/arithmetic, distinguishing rule application from one-file/template recognition; the permitted managed call passes only through the explicitly labelled ADAPTER_ROUTE bound to the exact verified InteropProbe.SyncProbe.Adjust(int):int (blob 00010808) via generated stub+adapter, with executed traces showing the returned mid entering the native continuation (stage2) in all 4 runs; the unsupported SyncProbe.Triple operation (real unbound fixture declaration) is rejected at the eligibility boundary with ELIGIBILITY_REJECT/no-applicable-adapter reached (not parser failure or runtime missing-callback) and zero IR/capability/generated outputs, so no native path bypasses the rule; backward-compatible met (HEAD/task-start diffs exit 0 confined to .pdca/, verify48 182/182 exit 0, starting 32 passed not a new run/full gate); no blocking candidate defects, first failed variant run preserved (correct result 82, counter check missed two scaleHelper events), high confidence limited to the checked synchronous inputs on the frozen x86-64/LLVM14/.NET 10.0.401 build; arbitrary program partitioning, other adapters, containment beyond Step 47 case, missing-callback/acquire-denied execution, concurrent ABA and forced-GC cleanup remain uncredited/open, #105 remains open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 48 phase field aligned DO->ACT at the actual transition; retrospective packet ready (only act.md Retrospective section verbatim + exact Step 48 scope inputs; no check contract/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 49 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/eligibility-rule/sources (compiler, samples incl. probes, fixture, bridge, host, inspector)/scripts/logs incl. first-failed constructions and inspect logs, pending packet + ready receipt, CHECK accepted report, independence pinned (retrospective verdict pinned at closure), plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step48/retrospective-step48-ready.md (sha256 {PKT}); step48/check-report-step48-accepted.md (sha256 {ACC}); step48/check-independence-actual-runs-step48.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 48)\n"
assert t.endswith("\n")
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"ACT opened step48 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
