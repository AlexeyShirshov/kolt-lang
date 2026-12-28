#!/usr/bin/env python3
"""Step 46 sole writer ACT opening: pin accepted CHECK verdict + independence,
align Step 46 phase DO->ACT, record stays OPEN pending retrospective."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step46"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "3d3bd3a5c9374cef69a9064e598bd59b0e039f22"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC = sha(STEP + "/check-report-step46-accepted.md"); IND = sha(STEP + "/check-independence-actual-runs-step46.md"); PKT = sha(STEP + "/retrospective-step46-ready.md")
assert PKT == "af2471f1a6d2239a05cdef78016e14db213e5a2171396741413455460d68db4d", PKT
assert ACC == "6119ed69139929decfb5a6fe4c1d981c87ddb0673b8fd5f3bb2decfdf7eefc65", ACC
assert IND == "ffd599b74d752ff39fba1ca9efbfab9050afafe92e768abcf3d94f47d9e6e2d3", IND
pre = sha(STATUS)
assert pre == "2a61af33ff0cf226cbb2548e8737e60606045228b2b8a0f742b6bc3a9af6c12a", pre
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert head == HEAD and top == WT and br == "experiment/104-105-native-async", (head, top, br)
assert open(STEP + "/retrospective-step46-ready.md", encoding="utf-8").read().splitlines()[-1] == "<!-- end CHECK handoff -->"
t = open(STATUS, encoding="utf-8").read()
i = t.index("\n### Step 46\n"); j = t.index("\n#### Changed files", i)
seg = t[i:j]
old_phase = "- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase) == 1, seg.count(old_phase)
seg = seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`", 1)
anchor_act = "\n#### ACT record\n"
assert seg.count(anchor_act) == 1
accepted_text = ("\nCHECK финальный выполнен на первом CHECK (ses_d45f562ecffe1oOSDYqubm52xC; припинен accepted verdict: .pdca/issue-104-105/rv1/step46/check-report-step46-accepted.md, sha256 " + ACC + "): вердикт `accepted` при N=46/r=1/n=1/3 — принят только замороженный исполняемый срез 105-S3 (scoped lend / lend mutable над одним стабильным unmanaged-буфером); #105 целиком не принят; 105-LEND-1 met (shared-вызов вернул 360, снимок по исходному адресу не изменился в обоих запусках; запись с активным shared-токеном −12 shared-token, mutable-заимствование 0 borrow-active — наблюдаемые отказы; сгенерированный IL), 105-LEND-2 met (при активном mutable-токене отклонены shared и второй mutable acquire; ядро вернуло только число обработанных элементов 8, память владельца по тому же адресу изменилась на +7; mutableCaller(+100) → +107 у владельца, следующий shared прочитал 1216), 105-LEND-3 met (после закрытия токена чтение/запись −11/−12 not-active-token пока буфер ещё выделен, снимки неизменны; затем владелец записал/прочитал sentinel по тому же адресу и освободил буфер; observation §5–7 отделяет runtime-наблюдения от статических гарантий), backward-compatible met (diffs vs HEAD/task-start exit 0 только .pdca/, baseline 32 passed не full gate; штатная сборка/production/тестовые контракты не изменены); два запуска LendHost exit 0 по 24/24, opt -passes=verify exit 0, verify46 exit 0 59/59; подтверждённых дефектов кандидата нет; высокая уверенность ограничена однопоточным Linux x64 LLVM14/.NET10 сценарием; статическое владение, concurrent ABA, containment, полная eligibility и cleanup под forced GC не доказаны и не засчитываются, managed-ссылки через ABI не передаются; маршрут CHECK→ACT; локальный автокоммит после retrospective closure, без публикации. Независимость actual-run (отдельно, literal primary attestation из host DB): step46/check-independence-actual-runs-step46.md (sha256 " + IND + "; DO ses_d45fb3529ffeSalawUMRsYliVU opencode-go/muse-ember-1.1#max 68 записей 0 ошибок, CHECK ses_d45f562ecffe1oOSDYqubm52xC openai/gpt-6.2-sol#high 14 записей 0 ошибок — разные модели на фактических прогонах).\n")
seg = seg.replace(anchor_act, accepted_text + anchor_act, 1)
old_act = "\n#### ACT record\n\npending\n"
assert seg.count(old_act) == 1, seg.count(old_act)
seg = seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 47 не открыт.\n", 1)
t = t[:i] + seg + t[j:]
row = f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 46 (accepted lend scope recorded: 105-LEND-1..3 met at n=1/3 on first CHECK — sharedCaller sum 360 with snapshot unchanged at same address in both runs, write via active shared token denied -12 shared-token and mutable acquire during shared denied 0 borrow-active (observed refusals, not mere absence of conflict); under held mutable token shared and second mutable acquires denied, kernel returned only count 8 while owner memory at same address changed +7, mutableCaller(+100) owner-visible +107, next shared read 1216; after token closure stale read/write denied -11/-12 not-active-token while buffer still allocated (no freed-memory access), then owner reuse sentinel at same address and free last; backward-compatible met (HEAD/task-start diffs exit 0 confined to .pdca/); two LendHost runs exit 0 24/24 each, opt verify exit 0, verify46 exit 0 59/59, no confirmed candidate defects, high confidence limited to the single-threaded Linux x64 LLVM14/.NET10 scenario; static ownership, concurrent ABA, exception containment, full eligibility and forced-GC cleanup remain uncredited/open, no managed references cross the ABI in this slice, #105 remains open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 46 phase field aligned DO->ACT at the actual transition; retrospective packet ready (only act.md Retrospective section verbatim + exact Step 46 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 47 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/sources (compiler, samples incl. probes, guard, host, inspector)/scripts/logs incl. first-failed constructions and diag/inspect logs, pending packet + ready receipt, CHECK accepted report, independence pinned (retrospective verdict pinned at closure), plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step46/retrospective-step46-ready.md (sha256 {PKT}); step46/check-report-step46-accepted.md (sha256 {ACC}); step46/check-independence-actual-runs-step46.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 46)\n"
assert t.endswith("\n")
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"ACT opened step46 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
