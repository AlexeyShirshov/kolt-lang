# Evidence round 1 — `step36-ownership-record-lifetime` (step 36, N=36/r=1/n=1/3)

Статус: evidence-only раунд DO после CHECK r1 `not accepted`
(`105-TEARDOWN-RACE-1` met, `105-TEARDOWN-RACE-2` met,
`105-TEARDOWN-RACE-3` unverified — не раскрыто, удерживает ли
сохраняемая ownership-запись ресурс операции; дефект реализации не
подтверждён). Кандидат, счётчики и defect history не изменены; новых
сборок/прогонов/тестов нет — только привязка уже записанных
свидетельств к замороженным источникам. Вердикт принадлежит recheck CHECK.

Припинены дословно: CHECK r1 (`check-report-step36-r1.md`, сессия
`ses_d46bb17eeffekpW2znXS7KP72q`) и scout-наблюдение
(`scout-step36-ownership-record-lifetime.md`, сессия
`ses_d46b995daffenkZlvZM2BKJN1e`). Binding-лог:
`logs/round1-binding-step36.log` (sha256
`264b0d44e18aa75abaf1537c22cfa4cad14132df4c80260d7100ba1698245b66`).

## Независимая привязка к freeze (пересчитано executor'ом)

Все пины совпали с замороженным пакетом (`check-packet-step36-pending-attestation.md`
sha256 `efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957`)
и с attested freeze-парой статуса `a059b0b193153b5e0470aeea092ee650ea63993a1f9bb99a2ec25cb79b439711`:

- `bridge/bridge.c` sha256 `b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490`
- `host/Program.cs` sha256 `1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7`
- `compiler/kolt_own_native.py` sha256 `7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d`
- `observation-step36.md` sha256 `3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73`, `logs/verify-step36.log` sha256 `c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733` (293/293).

## Где размещается ownership-запись и что она удерживает

- `struct KoltOwnershipRecord { void *token; int state; }`
  (`bridge/bridge.c:170–176`, binding-лог подтверждает ровно эти поля).
  Массив — `static struct KoltOwnershipRecord g_ownership[KOLT_TOKEN_REGISTRY_MAX]`
  (`bridge/bridge.c:174`, capacity define :146), т.е. заранее
  выделенное статическое хранилище процесса, не heap-объект операции:
  регистрация в `kolt_token_registry_add_live` пишет только значение
  указателя и состояние `OPEN` в этот массив (binding: строка
  `g_ownership[g_ownership_count].token` — :239; malloc/calloc в
  регионе регистрации нет).
- Запись удерживает: значение указателя token (16-байтная запись с
  padding: pointer + int state) и протокольный state
  (`OPEN/RESUME_HELD/TEARDOWN_CLOSED/RESUME_DONE`); глобально —
  `g_ownership_count`/`g_ownership_seq`. Полей для `GCHandle`, Task,
  continuation-delegate, child/parent frame или любого heap-объекта
  операции в записи нет. Gate принимает решения только lookup'ами по
  значению указателя в реестрах; разыменования token в
  try_resume/refused/state путях нет (verifier §4f + binding).
- Сохранение записи после `free(token)` — проектное: именно она
  позволяет refused-пути отличить `TEARDOWN_CLOSED` без обращения к
  освобождённой памяти. Само по себе оно не является удержанием
  ресурса операции: запись не создаётся на операцию динамически и
  не владеет ничем, кроме скалярных pointer/state значений.

## Отдельно приобретённые ресурсы операции: приобретение и освобождение в обоих режимах

Отличаются от static-записи и наблюдаются в сохранённых трассах до
выхода процесса (строки — финальные логи замороженного прогона):

- **Task root (`GCHandle` Normal + Table-запись):** приобретается
  `GCHandle.Alloc(task, Normal)` (`host/Program.cs:340`) и записью
  той же переменной в `Table` (:341); освобождается
  `Table.Remove` + `Root.Free()` (:748–749).
  - `own-resume` seed7/seed0: generated release path вызывает
    `TASK_RELEASE_CALLBACK ret=1 liveRoots=0 releaseCount=1`
    (`logs/run-own-resume-seed{7,0}.log:95`) — до generic token
    release (:139) и RESULT (:149); повторный handle release
    (`HOST_RELEASE_PROBE second_ret=0`, :146) и RESULT
    `handleRelease` через `releaseCount=1/allocRoots=1` подтверждают
    ровно одно освобождение.
  - `own-teardown` seed7/seed0: `HOST_OWN_HANDLE_RELEASE first=1
    liveRoots=0 releaseCount=1` (`logs/run-own-teardown-seed{7,0}.log:85`)
    на loop-owner A в составе teardown, до `HOST_OWN_OBSERVED` (:99;
    `handleReleaseSecond=0`) и RESULT (:108).
- **Token-аллокация (88 байт):** `calloc` (`bridge/bridge.c:441`),
  освобождение `free(token)` (:703) после retire-снапшота в
  `kolt_clr_token_release` (verifier retire-before-free). Трассы:
  own-resume `HOST_TOKEN_RELEASE first=1 second=0` (:139);
  own-teardown `HOST_OWN_TOKEN_RELEASE first=1` (:84) с
  `tokenReleaseSecond=0` в наблюдении (:99).
- **Coroutine frames:** child/parent уничтожаются ровно по одному на
  loop-owner A в обоих режимах (`destroys=2` в RESULT; own-teardown —
  `HOST_OWN_DESTROY_*` до token release). Ownership-запись ссылок на
  frames не содержит.
- **Task-объект/continuation-замыкание:** Table-запись (сильная ссылка
  `Entry.Task`) снимается при release handle выше; сам объект Task
  остаётся у fixture TCS/`Reader.LastTask` — законного другого
  владельца (как зафиксировано в шагах 34–35, немедленная сборка
  объекта Task не заявляется и ownership-запись его не удерживает:
  полей Task/GCHandle в ней нет).

## Пределы этого свидетельства

- Нет heap-census и нет низкоуровневой трассы CLR handle-таблицы:
  освобождение `GCHandle` установлено исходником (`Root.Free()`
  после `Table.Remove`) и наблюдаемыми счётчиками/событиями трасс
  (`liveRoots=0`, `releaseCount=1`, second=0 до RESULT/выхода), а не
  отдельным инструментом аллокаций.
- Static control/retired/live массивы bridge живут весь процесс по
  устройству прототипа; по операциям они не растут (capacity 128,
  в сценариях по одной операции на процесс). ABA/переиспользование
  адреса token и общая потокобезопасность реестров вне проверенных
  путей, как и прежде, не заявляются: `token_create` при reuse
  сбрасывает записи, и сценарии после release новые token не создают.
- Вывод ограничен двумя замороженными режимами и сохранёнными
  трассами; GC-перекрытие, миграция, concurrent completions,
  измерения/смешанный прототип не заявляются. Полный #105 остаётся
  открытым; вердикт — за recheck CHECK.
