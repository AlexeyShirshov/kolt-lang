# #34

## Campaign state

Status: completed/accepted whole-goal  
Form: incremental · Overlay: pdca-dotnet  
Goal / Global acceptance / Recipe: [неизменяемая подготовка](../issue-34/rv1/preparation-r1.md) и её точные ссылки.  
Allowed surface: изолированные зонды для первого шага, `docs/kolt/experiments` на разрешённых последующих шагах.  
Increment unit: независимо принятое наблюдение, обосновывающее следующее решение, или принятый результат. Floor: —. Target: обоснованный GO/NO-GO в границах PLAN.  
Preparation ref: preparation_ref@r1  
Commit policy: auto (явное `автокомит`; только принятый продукт).  
Constraints / Protected/foreign: см. preparation_ref; baseline без правок продукта.  
Effort accounting: без отсечки; оценка не задана.  
Baseline evidence: принят по [CHECK r2](../issue-34/rv2/check-accepted-n1-r2.md), ACT завершён.  
Evidence root: `.pdca/issue-34/step-4/rv1/` (закрытая запись); `.pdca/issue-34/step-3/rv1/`, `.pdca/issue-34/step-2/rv1/`, `.pdca/issue-34/rv1/`, `.pdca/issue-34/rv2/` (история).  
Steps: 1 → `accepted`; 2 → `accepted`; 3 → `accepted`; 4 → `accepted` (`e5e8bfcef`); 5 → `accepted`; 6 → `accepted` в r2 после r1 blocked (`N=6/r=2`); 7 → `accepted`; 8 → `accepted` в r3 после r1 spent и rv2-диагностики; 9 → `accepted` whole-goal.  
Current step: none/closed  
Next-step seed: отсутствует, кампания завершена.  
Accepted knowledge: B1 штатная линия; B2 идентичность runtime, различие режимов загрузки и статические ветви helper; точное дерево не установлено в проверенных пределах. Шаг 5: сигнал конца владения сам по себе не исключает алиас. Шаг 6: достижимая точка T′ и контрфактическая дельта (release без трассировки). Шаг 7: исполняемая ветка gc-v5 построена без выполнения перехода. Шаг 8: фактический release→reuse в scratch (cards commit + clearp=TRUE, dirty=0). Шаг 9: I5 серии 58/60 same-range, отчёт D1/D2 (GO scratch / NO-GO production).  
Assumptions and unknowns: точная доступная ревизия standalone GC, загрузка на фактическом бинарнике и гарантии освобождения не подтверждены (B2).  
Rejected approaches: нет.  
Deferred: нет (I4/I5 в границах кампании закрыты доказательствами шагов 6-9).  
Blockers: production-интеграция запрещена вердиктом (пределы: scratch-only, bookkeeping_sizes не обновляется, GCInfo нет, native-граница, layout-зависимость cards) — не блокер кампании, а граница вердикта GO scratch / NO-GO production.  
Decisions: исходная ветка и путь закреплены A1/A2.  
Defect history: none.  
Checkpoint: см. единственный текущий `## Checkpoint` ниже.

## Original task

`pdca 34 автономно автокомит`

`а отдельной ветке`; `обновил агенты`; `Я бы вынес его на уровень выше:` / `В build/ хранить worktree особенно нежелательно — очистка каталога сборки может уничтожить незакоммиченные изменения.`

## Preparation record

`preparation_state: ready` · `preparation_ref@r1` → [подготовка](../issue-34/rv1/preparation-r1.md).

## Baseline record

Baseline: accepted по [CHECK r2](../issue-34/rv2/check-accepted-n1-r2.md), N=1/r=2/n=1/3, `preparation_ref@r1`. HEAD `933537dd8ff69958d6f922f71699c9767766869b`. Ubuntu x64, .NET 10.0.12 (`10.0.1226.42308`, `@Commit: 95017c711e6afc1085133d440e42b4bd78155701`). [B1](../issue-34/rv1/do-report.md): две серии по 512 сортировок `int[4096]`, штатное окончание владения и контроль внешнего удержания после gen2 GC. B2: [загрузка](../issue-34/rv1/B2-evidence-round1.md) и [ветви helper](../issue-34/rv1/B2-evidence-round2.md). Выбранная ветвь конкретного `newarr` не наблюдалась, точное дерево не установлено, безопасное освобождение не доказано; I1 неизменён для экспериментальной сборки.

## Checkpoint

Disposition: closed accepted; whole-goal вердикт: GO для экспериментальной возможности в scratch-границах / NO-GO для немедленной production-интеграции. ACT по шагам завершён, финальная ретроспектива кампании записана в шаге 9. Прежние маршруты — только исторические записи ниже, не действующие указания.

## Step records

### Step 1

#### Current state

- `issue-34` · incremental · pdca-dotnet · autonomous
- `N=1` · `r=2` · `n=1/3`
- baseline B1/B2 · `.pdca/status/issue-34.md`
- phase: ACT · record: completed · outcome: accepted
- цель и глобальные критерии: PLAN r1, исходная база уточнена A1/A2; baseline: B1 без изменений, B2 по PLAN r2.

#### Original task

См. `## Original task`.

#### PLAN record

##### r1

[Оригинал PLAN](../issue-34/rv1/plan.md) · [A1](../issue-34/rv1/plan-addendum-a1.md) · [A2](../issue-34/rv1/plan-addendum-a2.md).

##### r2

[Оригинал PLAN r2](../issue-34/rv2/plan-r2.md).

#### Approval record

not applicable: autonomous mode.

#### DO result

[Оригинал DO](../issue-34/rv1/do-report.md), [CHECK handoff](../issue-34/rv1/check-ready-n1-r1-n1.md). B1 done: `run.log`, exit 0, 512 + 512 измеренных сортировок и один внешний контроль. B2 done как срез знаний: `runtime-version.log`, `runtime-tag-confirmation.log`, exit 0; соответствие доступной ревизии не подтверждено и отделено от проверенных фактов. Таблица запусков и ограничения в оригинале DO.

[Дополнение DO, B2 evidence-only](../issue-34/rv1/B2-evidence-round1.md): `B2-runtime-source-match` раунд 1 — подтверждена встроенная метка, доступное дерево не найдено; `B2-runner-boundaries` раунд 1 — подтверждена загрузка поставляемого standalone и наблюдаемость helper, ветка внутри helper не измерена. [Команды/коды/логи](../issue-34/rv1/b2-r1/runs.jsonl). [Обновлённый пакет CHECK](../issue-34/rv1/check-ready-n1-r1-n1-b2r1.md).

[DO round 2](../issue-34/rv1/B2-evidence-round2.md): `B2-runtime-source-match` раунд 2 — HEAD точного публичного архива 404, контроль тега 200, соответствующее дерево остаётся открытым; `B2-runner-boundaries` раунд 2 — символы и нативные ветви привязаны к ELF Build ID, динамическая атрибуция отдельного `newarr` не выполнялась. Кандидат и счётчики не изменены. [Логи и команды](../issue-34/rv1/b2-r2/runs.jsonl).

r2: без новых прогонов и без изменений кандидата; исходные B1/B2 evidence в rv1 переиспользованы по неизменности входов и scope; третий сбор по прежним действиям не открывался.

#### CHECK record

[Оригинал CHECK](../issue-34/rv1/check-verdict-n1-r1-n1.md) · `not accepted` · [аттестация независимости](../issue-34/rv1/host-independence-n1-r1-n1.md). B2 unverified, не дефект. CHECK → DO, `B2-runtime-source-match` и `B2-runner-boundaries`, раунд 1 каждого.

Для recheck B2 round 1 получена [аттестация фактических запусков](../issue-34/rv1/host-independence-n1-r1-n1-b2r1.md), закрывающая недостающий ресурс по данным primary. Новый вердикт не получен.

[Оригинал CHECK после раунда 1](../issue-34/rv1/check-verdict-n1-r1-n1-b2r1.md): `not accepted`, B1 met, B2 unverified, дефекта нет. CHECK → DO: второй раунд обоих действий, без изменения кандидата.

[Аттестация primary для B2 round 2](../issue-34/rv1/host-independence-n1-r1-n1-b2r2.md) записана; на момент аттестации CHECK раунда 2 ещё не запускался.

[Исходящий CHECK r1 после раунда 2](../issue-34/rv2/check-verdict-n1-r1-n1-b2r2.md): `not accepted`, B1 met, B2 unverified; два действия использовали по 2/2 сбора. CHECK → PLAN. Для r2: not run, [handoff](../issue-34/rv2/check-ready-n1-r2.md) готов.

r2: [аттестация primary](../issue-34/rv2/host-independence-n1-r2.md) закреплена; [новый пакет](../issue-34/rv2/check-ready-n1-r2-host.md), вердикта r2 пока нет.

[Оригинал принятия CHECK r2](../issue-34/rv2/check-accepted-n1-r2.md): `accepted`, B1/B2 `met`; основание независимости — [аттестация primary](../issue-34/rv2/host-independence-n1-r2.md). История непринятия r1 и обоих сборов 2/2 сохранена.

#### ACT record

Record: completed; outcome: accepted. Только baseline Step 1; основа, наблюдения и границы — `## Baseline record` и оригинал CHECK r2. Продуктовый ledger пуст; no commit: продуктовых изменений нет; публикации не было. Не повторять B1 и не открывать третий сбор. Ретроспектива записана по точной ссылке ниже; дальнейший маршрут — PLAN на границе. Кампания не закрыта.

#### Lessons learned

[Оригинал отчёта pdca-check и сигнал завершения](../issue-34/rv2/retrospective-report-n1-r2.md).

#### Revision history

2026-12-26T04:08:46Z | r1 → r2 | исходящая попытка N=1/r=1/n=1/3 сохранена: [CHECK](../issue-34/rv2/check-verdict-n1-r1-n1-b2r2.md). Содержательная ревизия критерия зачёта B2 по [PLAN](../issue-34/rv2/plan-r2.md); I1 неизменён. N=1, новая ревизия начинает n=1/3; подтверждённых дефектов продукта нет, история сборов сохранена.

#### Defect history

none.

#### Changed files

Нет изменений продукта; только локальные статус и evidence.

#### Git state

Ветка `experiment/34-noescape-gc`, HEAD и база `933537dd8ff69958d6f922f71699c9767766869b`; чистый status пройден. Статус создан локально, не отслеживается. Baseline не коммитить.

#### Progress log

См. общий `## Progress log`, #34 / N=1 / Step 1.

### Step 2

#### Current state

- `issue-34` · incremental · pdca-dotnet · autonomous
- `N=2` · `r=1` · `n=1/3`: новый шаг на принятой границе, первая ревизия и первая попытка; история N=1 сохранена.
- scope: согласованная сборка и штатный контроль · `.pdca/status/issue-34.md`
- phase: ACT · record: completed · outcome: accepted.
- criteria: E2.1–E2.4, точный текст в PLAN r1.

#### Original task

См. `## Original task` и неизменный исходный PLAN Step 1.

#### PLAN record

##### r1

[Оригинал PLAN](../issue-34/step-2/rv1/plan.md).

#### Approval record

not applicable: autonomous mode.

#### DO result

[Полный оригинал DO](../issue-34/step-2/rv1/do-report.md) · [пакет, ожидающий аттестации](../issue-34/step-2/rv1/check-ready-n2-r1-n1-pending-attestation.md). E2.1: согласованная пара, configure/build exit 0; E2.2/E2.3: оба запуска exit 0, по 33 массива и gen2 Δ=1; E2.4: документация и зонд закреплены по хешам. Продуктовые работы DO закончены; выводы CHECK не предрешены.

#### CHECK record

CHECK начал работу; до вердикта ожидал аттестацию фактического хода. Закреплены дословно [DO `low`](../issue-34/step-2/rv1/host-independence-n2-r1.md) и [CHECK `medium`](../issue-34/step-2/rv1/host-independence-check-n2-r1.md) на `openai/gpt-6.2-sol`. [Пакет продолжения](../issue-34/step-2/rv1/check-ready-n2-r1-n1-host.md).

[Оригинал CHECK](../issue-34/step-2/rv1/check-accepted-n2-r1.md): E2.1–E2.4 `met`, подтверждённых дефектов нет. Источник независимого наблюдения E2.2–E2.4 — scout `ses_d4f031181ffe9IczPrmwnOpi0p`; дословный отчёт был передан driver→CHECK, исполнителю не предоставлен. Из аттестации сообщены `openai/gpt-6-luna#default`, 8 сообщений / 6 записей assistant, без retry/model-switched/failover. Дословная запись основания доступна в самом вердикте; отдельный полный оригинал аттестации исполнителю не предоставлен.

При закрытии получены и дословно закреплены [оригинал scout](../issue-34/step-2/rv1/scout-report-n2-r1.md) и [оригинал аттестации](../issue-34/step-2/rv1/host-independence-scout-n2-r1.md); это не меняет вердикт.

#### ACT record

Record: completed; outcome: accepted только Step 2, E2.1–E2.4 по [CHECK](../issue-34/step-2/rv1/check-accepted-n2-r1.md). Согласованная пара и обычный GC-путь приняты; ветвь конкретного `newarr`, NoEscape и безопасность раннего освобождения остаются открыты. Локальный коммит только трёх принятых файлов выполнен; после тайм-аута сверены существующий SHA, parent и состав, повторного коммита нет. Публикации нет; кампания открыта, далее PLAN на границе.

#### Lessons learned

[Оригинал ретроспективы pdca-check и сигнал завершения](../issue-34/step-2/rv1/retrospective-report-n2-r1.md).

#### Revision history

none.

#### Defect history

none.

#### Changed files

Новые экспериментальные `docs/kolt/experiments/issue-34-standalone-gc/{Probe.csproj,Program.cs,README.md}`.

#### Git state

Ветка `experiment/34-noescape-gc`: локальный автокоммит и HEAD `bd718a88931640619b0ca63ddbc7d30cf126ae48`, parent `933537dd8ff69958d6f922f71699c9767766869b`. Закоммичены только `README.md`, `Probe.csproj`, `Program.cs` из каталога эксперимента. [Коммит exit 0](../issue-34/step-2/rv1/act-commit.log), [SHA и parent](../issue-34/step-2/rv1/act-git-identity.log), [файлы](../issue-34/step-2/rv1/act-git-files.log), [после коммита](../issue-34/step-2/rv1/act-git-status.log) только `.pdca/status/issue-34.md` untracked. Без push.

#### Progress log

См. общий `## Progress log`, #34 / N=2 / Step 2.

### Step 3

#### Current state

- `issue-34` · incremental · pdca-dotnet · autonomous · backward-compatible
- `N=3/r=1/n=1/3`; исходящий Step 2 `N=2/r=1/n=1/3` без изменений.
- scope: наблюдение одного `newarr` и обычный контроль · `.pdca/status/issue-34.md`
- phase: ACT · record: completed · outcome: accepted.
- criteria: E3.1–E3.4, точный текст PLAN r1.

#### Original task

См. `## Original task` и неизменную подготовку.

#### PLAN record

##### r1

[Оригинал PLAN](../issue-34/step-3/rv1/plan.md), восстановлен дословно драйвером после ECONNRESET.

#### Approval record

not applicable: autonomous mode.

#### DO result

[Полный оригинал DO](../issue-34/step-3/rv1/do-report.md) · [пакет первого CHECK](../issue-34/step-3/rv1/check-ready-n3-r1-n1-pending-attestation.md). E3.1/E3.2: один прямой динамический след до `WKS::GCHeap::Alloc` с одинаковым возвращаемым объектом и четырьмя метками, GDB exit 0, `trace-final.log`. E3.3: 189 файлов framework, 190 сравнений с Step 2 (включая GC), 1 retained-контроль, forced gen2 Δ=1, `accepted-match.log`, `trace-final.log`. E3.4: 5 файлов, ledger и сверка exit 0, `product-verify.log`; полный реестр прогонов `final-runs.log` под evidence root. Изменения кандидата закончены; оценка не предрешена.

#### CHECK record

not run: [оригинал аттестации primary](../issue-34/step-3/rv1/host-independence-n3-r1.md) закреплён (фактический DO `low`, настройка свежего CHECK `high`); [пакет CHECK](../issue-34/step-3/rv1/check-ready-n3-r1-n1.md) готов к отправке. Фактический binding CHECK ещё не подтверждён запуском.

Текущее состояние: CHECK запущен, вердикт не предоставлен. [Аттестация фактического CHECK](../issue-34/step-3/rv1/host-independence-check-n3-r1.md) подтверждает эффективный `high` при DO `low` на той же модели. [Пакет с обеими аттестациями](../issue-34/step-3/rv1/check-ready-n3-r1-n1-host.md).

[Оригинал вердикта CHECK](../issue-34/step-3/rv1/check-accepted-n3-r1.md): `accepted`, E3.1–E3.4 `met`, дефектов нет. E3.4, раунд 1 без изменений кандидата: [оригинал scout](../issue-34/step-3/rv1/scout-report-n3-r1.md), [оригинал аттестации scout](../issue-34/step-3/rv1/host-independence-scout-n3-r1.md).

#### ACT record

Record: completed; outcome: accepted только Step 3. Подтверждено, что конкретный `newarr` для `int[4096]` вошёл в `WKS::GCHeap::Alloc`; тот же объект вернулся к владельцу, отсортирован и прочитан без раннего освобождения. Ветка внутри GC не классифицирована; NoEscape и безопасность раннего освобождения не доказаны. Пять файлов сверены по хешам и зафиксированы локально в `6a6c35a04b3048a4dc2374eac8bef235b942dd47`; публикации не было. Далее PLAN на границе.

#### Lessons learned

[Полный оригинал ретроспективы и сигнал завершения](../issue-34/step-3/rv1/retrospective-report-n3-r1.md).

#### Revision history

none.

#### Defect history

none.

#### Changed files

Пять новых файлов в `docs/kolt/experiments/issue-34-allocation-path/`: `README.md`, `Probe.csproj`, `Program.cs`, `marker.c`, `trace.py`. [Хеши](../issue-34/step-3/rv1/product.sha256).

#### Git state

Ветка `experiment/34-noescape-gc`, HEAD `bd718a88931640619b0ca63ddbc7d30cf126ae48`, parent `933537dd8ff69958d6f922f71699c9767766869b`; коммит Step 2 затронул только `Probe.csproj`, `Program.cs`, `README.md` из Step 2. Статус untracked. База совместимости — исходный зафиксированный Step 1; существующие тесты и публичные контракты не меняются.

Пять файлов Step 3 untracked, остальное без правок продукта; `.pdca/status/issue-34.md` untracked и не входит в продуктовый ledger. [Фактический Git state](../issue-34/step-3/rv1/git-final.log). Коммита и публикации нет; политика локального коммита после принятия — PLAN Step 3.

При закрытии: HEAD `6a6c35a04b3048a4dc2374eac8bef235b942dd47`, parent `bd718a88931640619b0ca63ddbc7d30cf126ae48`, сообщение `#34 Step 3: Trace one managed array allocation`, ветка `experiment/34-noescape-gc`. [Коммит exit 0](../issue-34/step-3/rv1/act-commit.log), [SHA, parent и сообщение](../issue-34/step-3/rv1/act-git-identity.log), [состав](../issue-34/step-3/rv1/act-git-files.log), [stat](../issue-34/step-3/rv1/act-git-stat.log), [status](../issue-34/step-3/rv1/act-git-status.log) — только untracked `.pdca/status/issue-34.md`.

#### Progress log

См. общий `## Progress log`, #34 / N=3 / Step 3.

### Step 4

#### Current state

- `issue-34` · incremental · pdca-dotnet · autonomous · backward-compatible
- `N=4` · `r=1` · `n=1/3` · phase: ACT · record: completed · outcome: incomplete (`blocked`), Step 4 not accepted
- `.pdca/status/issue-34.md` · HEAD `6a6c35a04b3048a4dc2374eac8bef235b942dd47` · E4.1–E4.4.

#### Original task

См. `## Original task`.

#### PLAN record

##### r1

[PLAN Step 4](../issue-34/step-4/rv1/plan.md), источник `ses_d4f961062ffedfcptrxThqH73r`, блок STEP4 входного брифа.

#### Approval record

not applicable: autonomous mode.

#### DO result

[DO source](../issue-34/step-4/rv1/do-report.md). `gc-build` (E4.1), `placement-and-controls` (E4.2/E4.3) и `reproduction` (E4.4) — done как единицы DO, не как принятые критерии. Итоговая сборка exit 0 [argv](../issue-34/step-4/rv1/attempts/segments/build-runs.log); 4 режима × (1 target + 1 retained), по +1 gen2, exit 0 [argv](../issue-34/step-4/rv1/final/runs.log) [сводка](../issue-34/step-4/rv1/final/verify.log), одно событие `id=1`, 16408 live bytes, собственный сегмент. Материалы: 5 файлов, хеши совпали exit 0; патч forward/reverse exit 0.

#### CHECK record

pending: сессия CHECK `ses_d4e30f5d3ffeFPQMFGmoMMvFG6` аттестована; оригинальный отчёт и verdict не предоставлены. [Пакет](../issue-34/step-4/rv1/check-ready-n4-r1-n1-host.md), [DO low](../issue-34/step-4/rv1/host-independence-n4-r1.md), [actual CHECK high](../issue-34/step-4/rv1/host-independence-check-n4-r1.md).

Evidence-only `E4.4-reproduction-materials`, раунд 1, кандидат и `N=4/r=1/n=1/3` неизменны: [оригинал наблюдения](../issue-34/step-4/rv1/E4.4-reproduction-materials-round1.md), [аттестация scout](../issue-34/step-4/rv1/host-independence-scout-n4-r1-e44-round1.md), [обновлённый пакет для того же CHECK](../issue-34/step-4/rv1/check-ready-n4-r1-n1-e44-round1.md). Продолжить в той же сессии; повторных прогонов нет.

До записи результата CHECK/закрытия и staging ожидается [уточнение E4.3 от того же CHECK](../issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-clarification.md), только по существующим данным. Сообщённое расхождение двух ответов CHECK передано без подмены оригинальных отчётов; критерии, кандидат и счётчики не изменены.

Уходящий `accepted` сохранён как факт истории, засвидетельствованный автором в замещающем отчёте; полный первичный отчёт `accepted` не предоставлен для закрепления, не реконструирован. Действующий [дословный замещающий CHECK](../issue-34/step-4/rv1/check-superseding-n4-r1.md): `not accepted`, E4.3 `unverified`, E4.1/E4.2/E4.4 `met`. Маршрут CHECK → DO только evidence-only, без подтверждённого дефекта; запуск не запрошен. [Запрос метода и раунда к тому же CHECK](../issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-proving-request.md) ожидает ответа. Кандидат заморожен; ACT, staging и прогоны не начаты.

Разрешённый [E4.3-target-live-during-gc, раунд 1](../issue-34/step-4/rv1/E4.3-target-live-during-gc-request.md) завершён без требуемого наблюдения: GDB exit 1 на двух совпадениях call-site, 0 целевых размещений/GC/чтений; 5/5 продуктовых и 189/189 runtime хешей без изменений. [DO](../issue-34/step-4/rv1/E4.3-target-live-during-gc-round1-do.md), [новый пакет](../issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-live-round1-pending-attestation.md) ожидает аттестации хода перед возвратом тому же CHECK. Счётчики прежние, новый раунд не запущен.

[Аттестация фактического хода DO](../issue-34/step-4/rv1/host-independence-do-n4-r1-e43-live-round1.md) получена дословно. [Готовый пакет раунда 1](../issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-live-round1.md) для той же сессии CHECK; результат — сбой зонда, не сбой GC. Повтор только по маршруту CHECK после systematic-debugging.

Восстановление после отказа хоста: прежнее действие не возобновлять. Раунд 1 — неудавшийся сбор, не сбой GC; E4.1/E4.2/E4.4 `met`, E4.3 `unverified`, дефект продукта не подтверждён. Последний оригинальный публичный отчёт CHECK сверх уже закреплённого не доступен по предоставленной точной ссылке; не реконструирован. [Пакет методической сверки](../issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-method-review.md) для той же сессии CHECK, только оценка разрешённого in-process метода. Кандидат, `N=4/r=1/n=1/3` и Git не изменены.

#### ACT record

Record: completed; outcome: `incomplete` (`blocked`), Step 4 `not accepted` по [решению PLAN STOP](../issue-34/step-4/rv1/plan-stop-n4-r1.md), E4.3 `unverified`, E4.1/E4.2/E4.4 `met` по [замещающему CHECK](../issue-34/step-4/rv1/check-superseding-n4-r1.md). Принятие Step 1–3 сохранено; Step 4 не зачтён и не закоммичен. Не подтверждена единая цепочка размещения, GC при живом владельце и чтения той же цели. Это не дефект продукта, не доказательство технической невозможности и не GO/NO-GO по #34.

Глобальный остаток без утверждения о проверке: I4 safety, I5 stock comparison, native Span/callback control S1, финальные D1/D2 и P1–P4 при положительном исходе. Далее [ретроспектива кампании](../issue-34/step-4/rv1/campaign-retrospective-ready.md) отдельным вызовом, только собственный процесс кампании.

#### Lessons learned

[Дословная ретроспектива Step 4](../issue-34/step-4/rv1/retrospective-report-n4-r1.md) закреплена и прочитана обратно; `retrospective complete`. Историческое наблюдение, не инструкция к исполнению.

#### Revision history

none.

#### Defect history

`inactive-standalone-guard` | N=4/r=1/n=1/3 | 1 | [diagnosis](../issue-34/step-4/rv1/attempts/first/diagnosis.log) | standalone POH segment, символ и прохождение armed подтверждены; CHECK отсутствует, повторов нет.  
`python310-file-digest` | N=4/r=1/n=1/3 | 1 | [первое падение](../issue-34/step-4/rv1/attempts/segments/run/verify.log), [replay](../issue-34/step-4/rv1/verify-replay.log) | потоковый SHA на том же входе, полный запуск exit 0; CHECK отсутствует, повторов нет.

#### Changed files

Пять новых файлов `docs/kolt/experiments/issue-34-noescape-placement/`: `README.md`, `collector.patch`, `run.sh`, `trace-placement.py`, `verify.py`. Только scratch collector, доказательства и отчёты вне продуктового ledger.

#### Git state

Статус и пять новых продуктовых файлов untracked; не staged и не committed, HEAD `6a6c35a04b3048a4dc2374eac8bef235b942dd47`. [Git](../issue-34/step-4/rv1/git-status.log), [точный ledger](../issue-34/step-4/rv1/product.sha256).

#### Progress log

См. единый `## Progress log`, Step 4 `N=4/r=1/n=1/3`.

## Campaign outcome

Record: completed; outcome: `blocked` / `incomplete` по [PLAN STOP](../issue-34/step-4/rv1/plan-stop-n4-r1.md). Кампания не прошла итоговую приёмку; GO/NO-GO не установлен. Step 4 не принят: E4.3 `unverified`, E4.1/E4.2/E4.4 `met` только в матрице этого шага. Блокер касается доказательства данного кандидата в разрешённых пределах, а не дефекта продукта или технической невозможности.

Остаток: цепочка E4.3 для одного целевого массива (фактическое экспериментальное размещение → прямой sort → штатная GC при живом владельце → чтение той же цели); отдельный контроль не заменяет её. Не завершены I4 safety, I5 stock comparison, native Span/callback control S1, финальные D1/D2 и P1–P4 при положительном исходе.

Принятые Step 1–3 сохранены: baseline Step 1 на `933537dd8ff69958d6f922f71699c9767766869b` без коммита шага; локальные принятые коммиты Step 2 `bd718a88931640619b0ca63ddbc7d30cf126ae48` и Step 3 `6a6c35a04b3048a4dc2374eac8bef235b942dd47`. Worktree `/home/alex/sources/kolt-lang-worktrees/issue-34`, ветка `experiment/34-noescape-gc`, HEAD `6a6c35a04b3048a4dc2374eac8bef235b942dd47`.

Замороженные untracked-файлы Step 4: `docs/kolt/experiments/issue-34-noescape-placement/README.md`, `docs/kolt/experiments/issue-34-noescape-placement/collector.patch`, `docs/kolt/experiments/issue-34-noescape-placement/run.sh`, `docs/kolt/experiments/issue-34-noescape-placement/trace-placement.py`, `docs/kolt/experiments/issue-34-noescape-placement/verify.py`; [ledger](../issue-34/step-4/rv1/product.sha256). `.pdca/status/issue-34.md` untracked, сохранён локально, не staged и не committed. Step 4 без коммита; публикации, очистки, новых тестов и продуктовых изменений при закрытии не было.

## Lessons learned

[Дословная отдельная ретроспектива кампании](../issue-34/step-4/rv1/campaign-retrospective-report.md) закреплена и прочитана обратно; `retrospective complete`.

## Progress log

2026-12-26T03:45:20Z | #34 | N=1 | Step 1 | PLAN | r=1 | n=1/3 | plan ready | `.pdca/issue-34/rv1/preparation-r1.md`
2026-12-26T03:46:10Z | #34 | N=1 | Step 1 | DO | r=1 | n=1/3 | DO started | `.pdca/issue-34/rv1/`
2026-12-26T03:48:56Z | #34 | N=1 | Step 1 | DO | r=1 | n=1/3 | DO finished | `.pdca/issue-34/rv1/check-ready-n1-r1-n1.md`
2026-12-26T03:52:07Z | #34 | N=1 | Step 1 | CHECK | r=1 | n=1/3 | CHECK resource blocker → attestation recorded; кандидат и счётчики неизменны | `.pdca/issue-34/rv1/check-ready-n1-r1-n1-host.md`
2026-12-26T03:53:28Z | #34 | N=1 | Step 1 | CHECK → DO | r=1 | n=1/3 | B2 evidence-only, раунд 1 обоих действий | `.pdca/issue-34/rv1/check-verdict-n1-r1-n1.md`
2026-12-26T03:56:03Z | #34 | N=1 | Step 1 | DO | r=1 | n=1/3 | B2 evidence-only round 1 recorded; CHECK handoff | `.pdca/issue-34/rv1/check-ready-n1-r1-n1-b2r1.md`
2026-12-26T03:57:49Z | #34 | N=1 | Step 1 | CHECK | r=1 | n=1/3 | B2 round 1 resource blocker → actual-run attestation recorded | `.pdca/issue-34/rv1/check-ready-n1-r1-n1-b2r1-host.md`
2026-12-26T03:59:13Z | #34 | N=1 | Step 1 | CHECK → DO | r=1 | n=1/3 | B2 evidence-only round 2 | `.pdca/issue-34/rv1/check-verdict-n1-r1-n1-b2r1.md`
2026-12-26T04:03:25Z | #34 | N=1 | Step 1 | DO | r=1 | n=1/3 | B2 evidence-only round 2 recorded; CHECK handoff | `.pdca/issue-34/rv1/check-ready-n1-r1-n1-b2r2.md`
2026-12-26T04:04:42Z | #34 | N=1 | Step 1 | CHECK | r=1 | n=1/3 | B2 round 2 host attestation recorded | `.pdca/issue-34/rv1/check-ready-n1-r1-n1-b2r2-host.md`
2026-12-26T04:08:46Z | #34 | N=1 | Step 1 | CHECK → PLAN | r=1 | n=1/3 | исходящий CHECK: not accepted, B2 unverified, оба действия 2/2 | `.pdca/issue-34/rv2/check-verdict-n1-r1-n1-b2r2.md`
2026-12-26T04:08:46Z | #34 | N=1 | Step 1 | PLAN → CHECK | r=2 | n=1/3 | plan ready; кандидат неизменен, доказательства перенесены | `.pdca/issue-34/rv2/check-ready-n1-r2.md`
2026-12-26T04:10:03Z | #34 | N=1 | Step 1 | CHECK | r=2 | n=1/3 | actual-run host attestation recorded | `.pdca/issue-34/rv2/check-ready-n1-r2-host.md`
2026-12-26T04:11:05Z | #34 | N=1 | Step 1 | CHECK → ACT | r=2 | n=1/3 | baseline accepted; ACT open, retrospective pending | `.pdca/issue-34/rv2/check-accepted-n1-r2.md`, `.pdca/issue-34/rv2/retrospective-ready-n1-r2.md`
2026-12-26T04:13:37Z | #34 | N=1 | Step 1 | ACT | r=2 | n=1/3 | ACT completed, baseline accepted, checkpoint open for PLAN boundary | `.pdca/issue-34/rv2/retrospective-report-n1-r2.md`
2026-12-26T04:30:08Z | #34 | N=2 | Step 2 | PLAN | r=1 | n=1/3 | plan ready | `.pdca/issue-34/step-2/rv1/plan.md`
2026-12-26T04:30:08Z | #34 | N=2 | Step 2 | DO | r=1 | n=1/3 | DO started | `.pdca/issue-34/step-2/rv1/`
2026-12-26T04:38:49Z | #34 | N=2 | Step 2 | DO | r=1 | n=1/3 | Найдено дерево VMR по встроенной метке; штатный зонд exit 0; конфигурация GC выполняется | `.pdca/issue-34/step-2/rv1/`
2026-12-26T05:44:15Z | #34 | N=2 | Step 2 | DO | r=1 | n=1/3 | Транспортный тайм-аут закрыт сверкой исходной сессии и конечных выходов; handle недоступен (404), живых работ нет, повторного запуска после восстановления нет | `.pdca/issue-34/step-2/rv1/do-report.md`
2026-12-26T05:44:15Z | #34 | N=2 | Step 2 | DO | r=1 | n=1/3 | DO finished; CHECK pending, нужна аттестация | `.pdca/issue-34/step-2/rv1/check-ready-n2-r1-n1-pending-attestation.md`
2026-12-26T05:52:28Z | #34 | N=2 | Step 2 | DO → CHECK | r=1 | n=1/3 | Аттестация primary закреплена; пакет готов к отправке, CHECK не запускался; кандидат и счётчики неизменны | `.pdca/issue-34/step-2/rv1/check-ready-n2-r1-n1.md`
2026-12-26T06:02:35Z | #34 | N=2 | Step 2 | CHECK | r=1 | n=1/3 | Аттестация фактического CHECK закреплена; HEAD, Git ledger и хеши продукта совпадают; вердикта нет | `.pdca/issue-34/step-2/rv1/check-ready-n2-r1-n1-host.md`
2026-12-26T06:40:55Z | #34 | N=2 | Step 2 | CHECK → ACT | r=1 | n=1/3 | Step 2 accepted, E2.1–E2.4 met; HEAD и три хеша сверены; ACT open, коммит ожидает ретроспективы | `.pdca/issue-34/step-2/rv1/check-accepted-n2-r1.md`, `.pdca/issue-34/step-2/rv1/retrospective-ready-n2-r1.md`
2026-12-26T06:52:43Z | #34 | N=2 | Step 2 | ACT | r=1 | n=1/3 | ACT completed, Step 2 accepted; ретроспектива и оригиналы scout закреплены; локальный коммит exit 0 `bd718a88931640619b0ca63ddbc7d30cf126ae48`; кампания открыта для PLAN на границе | `.pdca/issue-34/step-2/rv1/retrospective-report-n2-r1.md`, `.pdca/issue-34/step-2/rv1/act-git-status.log`
2026-12-26T07:25:37Z | #34 | N=3 | Step 3 | PLAN | r=1 | n=1/3 | plan ready | `.pdca/issue-34/step-3/rv1/plan.md`
2026-12-26T07:25:37Z | #34 | N=3 | Step 3 | DO | r=1 | n=1/3 | DO started | `.pdca/issue-34/step-3/rv1/`
2026-12-26T08:14:25Z | #34 | N=3 | Step 3 | DO | r=1 | n=1/3 | DO finished; кандидат заморожен, handle финального прогона завершён, CHECK pending host attestation | `.pdca/issue-34/step-3/rv1/check-ready-n3-r1-n1-pending-attestation.md`
2026-12-26T08:16:07Z | #34 | N=3 | Step 3 | DO → CHECK | r=1 | n=1/3 | Аттестация primary закреплена, пакет готов к отправке; CHECK не запускался; HEAD, ledger и хеши 5/5 совпали | `.pdca/issue-34/step-3/rv1/check-ready-n3-r1-n1.md`
2026-12-26T08:18:02Z | #34 | N=3 | Step 3 | CHECK | r=1 | n=1/3 | Фактический CHECK аттестован, вердикт не предоставлен; кандидат и счётчики неизменны | `.pdca/issue-34/step-3/rv1/check-ready-n3-r1-n1-host.md`
2026-12-26T08:23:54Z | #34 | N=3 | Step 3 | CHECK → ACT | r=1 | n=1/3 | E3.1–E3.4 приняты; оригиналы CHECK и scout закреплены, HEAD и хеши 5/5 сверены; ACT открыт, коммит отложен | `.pdca/issue-34/step-3/rv1/check-accepted-n3-r1.md`, `.pdca/issue-34/step-3/rv1/retrospective-ready-n3-r1.md`
2026-12-26T08:25:35Z | #34 | N=3 | Step 3 | ACT | r=1 | n=1/3 | ACT completed, ретроспектива закреплена, локальный автокоммит exit 0 `6a6c35a04b3048a4dc2374eac8bef235b942dd47` только пяти принятых файлов; продолжение — PLAN на границе | `.pdca/issue-34/step-3/rv1/retrospective-report-n3-r1.md`, `.pdca/issue-34/step-3/rv1/act-git-status.log`
2026-12-26T08:31:33Z | #34 | N=4 | Step 4 | PLAN | r=1 | n=1/3 | plan ready | `.pdca/issue-34/step-4/rv1/plan.md`
2026-12-26T08:31:33Z | #34 | N=4 | Step 4 | DO | r=1 | n=1/3 | DO started | `.pdca/issue-34/step-4/rv1/`
2026-12-26T10:01:53Z | #34 | N=4 | Step 4 | DO | r=1 | n=1/3 | записан дефект inactive-standalone-guard: build exit 0, armed exit 1 до размещения; один fix, сегментный путь в standalone, rebuild exit 0 | `.pdca/issue-34/step-4/rv1/attempts/first/diagnosis.log`, `.pdca/issue-34/step-4/rv1/attempts/segments/build-runs.log`
2026-12-26T10:01:53Z | #34 | N=4 | Step 4 | DO | r=1 | n=1/3 | записан дефект python310-file-digest: 4 процесса exit 0, verifier exit 1; один fix, replay и полный прогон exit 0 | `.pdca/issue-34/step-4/rv1/attempts/segments/run/runs.log`, `.pdca/issue-34/step-4/rv1/final/runs.log`
2026-12-26T10:01:53Z | #34 | N=4 | Step 4 | DO | r=1 | n=1/3 | заморожены 5 файлов, собран пакет; CHECK не запущен, pending host attestation | `.pdca/issue-34/step-4/rv1/do-report.md`, `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-pending-attestation.md`
2026-12-26T10:03:51Z | #34 | N=4 | Step 4 | DO | r=1 | n=1/3 | аттестация закреплена дословно; HEAD/status без дрейфа, 5/5 хешей совпали, read-back CHECK и overlay prefix cmp exit 0; CHECK ещё не запущен | `.pdca/issue-34/step-4/rv1/host-independence-n4-r1.md`, `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1.md`
2026-12-26T10:05:33Z | #34 | N=4 | Step 4 | DO → CHECK | r=1 | n=1/3 | фактическая сессия CHECK подтверждена; аттестация закреплена дословно, host-пакет сверён, отчёт ожидается; HEAD/status без дрейфа | `.pdca/issue-34/step-4/rv1/host-independence-check-n4-r1.md`, `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-host.md`
2026-12-26T10:11:32Z | #34 | N=4 | Step 4 | CHECK | r=1 | n=1/3 | evidence-only E4.4-reproduction-materials, раунд 1: оригинал и аттестация закреплены, пакет прочитан обратно; прежний кандидат и CHECK, без прогонов | `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-e44-round1.md`
2026-12-26T10:13:37Z | #34 | N=4 | Step 4 | CHECK | r=1 | n=1/3 | пакет уточнения E4.3 для того же CHECK прочитан обратно; без нового сбора, staging и закрытия | `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-clarification.md`
2026-12-26T10:15:19Z | #34 | N=4 | Step 4 | CHECK | r=1 | n=1/3 | прежний accepted заменён на not accepted, E4.3 unverified; маршрут evidence-only CHECK → DO ожидает действия и раунда, кандидат и счётчики прежние; пакет прочитан обратно | `.pdca/issue-34/step-4/rv1/check-superseding-n4-r1.md`, `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-proving-request.md`
2026-12-26T10:17:57Z | #34 | N=4 | Step 4 | CHECK → DO | r=1 | n=1/3 | драйвер разрешил единственный изолированный сбор E4.3-target-live-during-gc round 1; запрос CHECK закреплён, продуктовый attempt не расходуется | `.pdca/issue-34/step-4/rv1/E4.3-target-live-during-gc-request.md`
2026-12-26T10:19:30Z | #34 | N=4 | Step 4 | DO | r=1 | n=1/3 | round 1 завершён: shell sh_2b1dbb36d001Yu6KWnFjdeh0Ja exit 1, call-site неоднозначен, E4.3 остаётся unverified; пакет прочитан обратно, без повторов и изменений кандидата, ожидается аттестация | `.pdca/issue-34/step-4/rv1/attempts/e43-live-round1/runs.log`, `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-live-round1-pending-attestation.md`
2026-12-26T10:20:45Z | #34 | N=4 | Step 4 | DO → CHECK | r=1 | n=1/3 | транспорт результата раунда 1: аттестация закреплена дословно, полная основа пакета и вставка сверены; без прогонов и смены кандидата | `.pdca/issue-34/step-4/rv1/host-independence-do-n4-r1-e43-live-round1.md`, `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-live-round1.md`
2026-12-26T10:24:10Z | #34 | N=4 | Step 4 | CHECK | r=1 | n=1/3 | восстановление после отказа хоста; только оценка разрешённого метода, пакет сверён, исход дополнительного CHECK не закреплён без точной ссылки; без запусков | `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1-e43-method-review.md`
2026-12-26T10:27:22Z | #34 | N=4 | Step 4 | CHECK → ACT | r=1 | n=1/3 | PLAN STOP закреплён дословно; ACT открыт для записи incomplete (blocked), E4.3 unverified, Step 4 не зачтён; ретроспектива ожидается, пакет сверён | `.pdca/issue-34/step-4/rv1/plan-stop-n4-r1.md`, `.pdca/issue-34/step-4/rv1/retrospective-ready-n4-r1.md`
2026-12-26T10:29:25Z | #34 | N=4 | Step 4 | ACT | r=1 | n=1/3 | ACT шага закрыт blocked/not accepted, без зачёта и коммита; дословная ретроспектива закреплена; ACT кампании открыт до отдельной ретроспективы | `.pdca/issue-34/step-4/rv1/retrospective-report-n4-r1.md`, `.pdca/issue-34/step-4/rv1/campaign-retrospective-ready.md`
2026-12-26T10:31:47Z | #34 | N=4 | Campaign | ACT | r=1 | n=1/3 | история прежних checkpoint (не действующие указания): Step 1 — PLAN на границе после baseline; Step 2 — решение PLAN после bd718a88; Step 3 — PLAN на границе после 6a6c35a0; Step 4 — заготовка нового артефакта, pending attestation, передача CHECK и сверка фактической сессии, затем отдельная ретроспектива кампании | `.pdca/issue-34/step-4/rv1/plan.md`, `.pdca/issue-34/step-4/rv1/check-ready-n4-r1-n1.md`, `.pdca/issue-34/step-4/rv1/campaign-retrospective-ready.md`
2026-12-26T10:31:47Z | #34 | N=4 | Campaign | ACT | r=1 | n=1/3 | ACT кампании закрыт blocked/incomplete, Step 4 not accepted; ретроспектива закреплена дословно, единый checkpoint неактивен, следующая отправка не разрешена | `.pdca/issue-34/step-4/rv1/campaign-retrospective-report.md`, `.pdca/status/issue-34.md`

## Final campaign record

Дата финальной актуализации: 2026-12-27T05:51:02Z. Исход: accepted whole-goal — GO для экспериментальной возможности в scratch-границах / NO-GO для немедленной production-интеграции.

Счётчики по шагам: шаг 1 `N=1/r=2` accepted; шаг 2 `N=2/r=1` accepted; шаг 3 `N=3/r=1` accepted; шаг 4 `N=4/r=1/n=1/3` accepted (`e5e8bfcef`); шаг 5 accepted; шаг 6 `N=6/r=2` accepted (r1 blocked/spent); шаг 7 accepted; шаг 8 `N=8/r=3/n=1/3` accepted (r1 `n=3/3` spent, rv2 диагностика принята); шаг 9 `N=9/r=1/n=1/3` accepted whole-goal.

Коммиты: `e5e8bfcef` (шаг 4), `d421ac70c` (docs шагов 5-9). Этот статус-файл коммитится отдельным коммитом driver'а перед влитием в release/0.2.0.
