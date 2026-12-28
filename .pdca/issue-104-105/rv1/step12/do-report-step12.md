# DO report — Step 12 (104-NATIVE-REJECT-1..3), candidate frozen pending attestation

Исполнитель: fresh sole writer `ses_d488a04f1ffezWpcbB9vfUwBCN` (DO, cheap tier),
manual, без elected adapters. Цикл: **N=12/r=1/n=1/3**, contract rv1.
Pre-write подтверждение: `git rev-parse --show-toplevel` =
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD
`f6abf62f592da1db4dcd8d1cca9b652aaf845290` (принятый шаг 11 закрыт
N=11/r=1/n=1/3), дерево — только модифицированный status (boundary шага 12).
Открыто против primary-attested boundary-пара sha256
`b31a1192eec33ab9baa88a34c0135f8f8f3d2d194bc2704354224010ee56688e`
(cmp exit 0, 402216/402216; лог
`../logs/external-checkpoint-copy-boundary-step12.log`). ACT-авторизация
N=11→N=12 уже записана исходящим writer'ом; этот dispatch открыл только
шаг 12 (N=12/r=1/n=1).

## Замороженный кандидат

- `step12/src/host.cpp` sha256
  `2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c` —
  successor принятого host шага 11 (шаг 11 host не редактировался):
  определения семи внешних `adapter_*` принятого объекта шага 10 поверх
  реального libuv + единственная точка инъекции в `adapter_submit_read`.
  В reject-режиме (`--inject-read-submit-failure`) адаптер возвращает
  `UV_EINVAL` (-22) **без вызова `uv_fs_read`**; статус помечается
  `source=INJECTED`, `libuv_called=0`, сводка `LIBUV_RC=NOT_CALLED` —
  инъекция нигде не выдаётся за ошибку, возвращённую libuv. Сгенерированная
  ветвь `submit.rejected` принятого объекта исполняет cleanup ровно один,
  publish rejected и store false внутри ramp, затем финальный suspend.
- `step12/build/run-001|002|003/host` — 34800 bytes каждый, sha256
  `45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9`
  (байт-идентичны; линковка `g++ -std=c++20 -O2 -Wall -Wextra -Werror`
  с принятым `step10/obj/suspend_read_104.o` и `-luv`) + fixture `input.txt`
  каждого прогона (`libuv-host-step2-ok\n`, 20 bytes, seed=67).
- `observation-step12.md` sha256
  `657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7` —
  candidate-bound наблюдение: трасса reject с seq-привязкой к post IR,
  lifetime/cleanup, точное разделение INJECTED vs LIBUV, success-контроль.

## Выполненные действия и свидетельства (exit + числа + логи)

- Context7 (`/libuv/libuv`, `/websites/libuv_en`) перед кодом шага:
  отрицательный возврат callback-функции ⇒ callback никогда не вызывается;
  `uv_fs_req_cleanup` обязателен после завершения запроса.
- Формальные прогоны `run_host.py` (каждый: свежая линковка принятого
  объекта + reject-вызов + success-контроль тем же бинарём, timeout 30s):
  - `logs/run-step12-run-001.log` sha256
    `39659b5a1a37fa55e98f9dbcb323f49d5cae89809dddcdc1c0ab3bd457068b07` —
    build exit 0; reject exit 1 expected-negative
    (`FAIL_SUBMIT_REJECTED_FROM_GENERATED`, rc=-22 INJECTED, done=1 at ramp
    return, callback 0, resume 0, getters 0, cleanup/destroy по одному);
    success exit 0 `RESULT=OK`; checks 38/38 PASS.
  - `logs/run-step12-run-002.log` sha256
    `ef864b6bdaf95795d11aefe3ed4ed2dd6d42f344a5bd148b7678c62bb4092ea5` — те же exit/counts, 38/38 PASS.
  - `logs/run-step12-run-003.log` sha256
    `3b065f3bd221bec1f5269adb43071a3b1a8ec41c4fb3a34e4d6b8b5f0977be57` — те же exit/counts, 38/38 PASS.
  - Первые запуски тех же runner'ов (37/38, единственный FAIL — парсер
    runner'а считал подстроку `RESULT=` в `READ_CALLBACK_RESULT=`, трассы
    хоста были верны) сохранены как
    `logs/run-step12-run-001-first-failed.log` (sha256
    `fad834f77307e29a56c8b959b218b5da9cf749ac54ffd76312e9411855f804ee`),
    `-002-first-failed.log` (`e9c59c80…082a154`),
    `-003-first-failed.log` (`416853c5…30664`); кандидат при этом не менялся.
- `probe_asan.py` → `logs/probe-asan-step12.log` sha256
  `bd7cf4212ec704c8085147a6757b0f9c159fe6b52bf43ee6db1b3ad56d46e525`:
  ASan+UBSan, оба режима одного бинаря — reject exit 1 / success exit 0,
  7/7 PASS, диагностик нет (включая cleanup не-поданного запроса и destroy
  финальной frame на reject-пути). Проба вне кандидата.
- `verify_step12.py` → `logs/verify-step12.log` sha256
  `f147a7b921c68e2eb8f2c7e9e74956613dbb9781271ca2f91d13fea75e970c04`:
  exit 0, 77/77 PASS (хеши входов incl. неизменные accepted host шага 11 /
  объект шага 10 / генератор+IR шага 9, якоря reject-ветви post IR и
  единственной инъекции в исходнике, перепарсинг обоих режимов всех трёх
  логов, executable/fixture хеши, first-failed свидетельства, ASan/compat).
  Первый запуск верификатора 75/76 (якорь-подстрока в самом верификаторе)
  сохранён как `logs/verify-step12-first-failed.log` sha256
  `8a46bc66647046c59bceb79f093a0e8c960ba215df5bb59079997a704b39b23d`.
- Совместимость (backward-compatible, baseline task-start
  `a35bd10c25993937e578e981adc92c2c908fc7a4`):
  `logs/compat-step12.log` sha256
  `b0f95beb55ebbb06ac97ccddccdcb7eeaaeaeeb1bdc5d040437f740c37a9f033`
  exit 0 PASS vs HEAD `f6abf62f…` (только status; accepted шаги 1–11 и их
  продукты, включая host шага 11, объект шага 10 и генератор/IR шага 9,
  без диффов);
  `logs/task-start-compat-step12.log` sha256
  `afc465f0a3be91566f3371b0f612790ad3a19b7336f18e97cb441925180e774a`
  exit 0 PASS cumulative (11 коммитов, 438 tracked-путей только под
  `.pdca/`, незакоммичен только status, ignored входы step12 на момент
  записи — 23). Существующие тесты не менялись и не запускались (JDK/full
  gate не заявляется); production/normal-build не тронуты.

## Граница и неизменяемость кандидата

Кандидат заморожен этой записью: после неё host/executable/fixtures не
пересобирались и не перезапускались (хеши перепроверены верификатором при
упаковке). CHECK в этом dispatch не запускался; вердикт принадлежит CHECK.
Коммита до независимого CHECK нет; push/PR/merge/fetch/remote/tracking
изменений нет, публикаций нет. Adjacent async-error/cancel/handoff через
сгенерированную корутину, реальный (не инъекционный) libuv submit-reject,
оба порядка handoff, замеры/O0-O2, sync baseline #62, полный гейт, остаток
#104 и весь #105 шагом 12 не заявляются и не открываются.

CHECK-пакет: `check-packet-step12-pending-attestation.md` (pending attestation;
ready receipt — только после свежей primary attestation freeze-пары).
