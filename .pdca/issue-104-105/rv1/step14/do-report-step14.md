# DO report — Step 14 (104-NATIVE-CANCEL-1..3), candidate frozen pending attestation

Исполнитель: fresh sole writer `ses_d486da10fffei97z2Ae5V4T5d1` (DO, cheap tier),
manual, без elected adapters. Цикл: **N=14/r=1/n=1/3**, contract rv1.
Pre-write подтверждение: `git rev-parse --show-toplevel` =
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD
`7c7e49ae8640cb577481efbc0d816bb303047769` (принятый шаг 13 закрыт
N=13/r=1/n=1/3), дерево — только модифицированный status (boundary шага 14).
Открыто против primary-attested boundary-пара sha256
`71c1b90665edebd8a0401f7009dce69423640dab88315cf7bf7b3394526d4dea`
(cmp exit 0, 486072/486072; лог
`../logs/external-checkpoint-copy-boundary-step14.log`). ACT-авторизация
N=13→N=14 уже записана исходящим writer'ом; этот dispatch открыл только
шаг 14 (N=14/r=1/n=1).

## Замороженный кандидат

- `step14/src/host.cpp` sha256
  `93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b` —
  successor принятого host шага 13 (шаг 13 host не редактировался):
  определения семи внешних `adapter_*` принятого объекта шага 10 поверх
  реального libuv; пути success (шаг 11), injected immediate
  submit-reject (шаг 12) и реальной async callback-ошибки (шаг 13)
  сохранены в том же бинаре как контроли. Новый cancel-режим
  (`--cancel-accepted-read`, runner передаёт обычный файл и
  `UV_THREADPOOL_SIZE=1`): принятый триггер standalone шага 5
  переиспользуется на границе `adapter_submit_read` — blocker
  `uv_queue_work` занимает единственный поток пула, настоящий
  `uv_fs_read` принимается (rc=0, LIBUV) и стоит в очереди
  not-started внутри сгенерированного ramp; ramp приостанавливается и
  возвращает handle хосту ДО callback; только затем хост на
  loop-потоке вызывает `uv_cancel` того же запроса и получает
  принятие (rc=0; принятие ≠ завершение: в этой точке нет cleanup,
  переиспользования буфера и close). После отпускания blocker один
  callback того же запроса доставляет `UV_ECANCELED` (-125); адаптер
  после exactly-once cleanup публикует `tag=2`/`error_rc=-125` через
  существующий `adapter_outcome_*` канал (без нового ABI; сгенерированный
  код неизменен и проверяет лишь `tag==1`) и резюмирует тот же кадр
  ровно один раз; внутри resume сгенерированная ветвь
  `validate.failure` читает tag=2 и store-ит false (наблюдаемое действие
  после resume, seq-привязанное к ECANCELED; геттеры count/first не
  вызываются), затем финальный suspend. Frame/request/buffer
  сохраняются до фактического завершения; reuse-точка буфера — только
  после callback+cleanup+publish+resume; destroy/cleanup/close ровно
  по разу, loop чисто, ровно один терминальный неуспех без успешного
  результата.
- `step14/build/run-001|002|003/host` — 47912 bytes каждый, sha256
  `b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8`
  (байт-идентичны; линковка `g++ -std=c++20 -O2 -Wall -Wextra -Werror`
  с принятым `step10/obj/suspend_read_104.o` и `-luv`) + fixture
  `input.txt` (`libuv-host-step2-ok\n`, 20 bytes, seed=67) и каталог
  `inputdir/` каждого прогона.
- `observation-step14.md` sha256
  `0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64` —
  кандидат-связанное наблюдение: трасса cancel с seq-привязкой
  submit → return → принятие отмены → callback(UV_ECANCELED) →
  cleanup → publish → resume → сгенерированное действие неуспеха,
  lifetime/cleanup (принятие ≠ завершение), разделение реального
  cancel vs INJECTED vs async-error vs success, все три контроля.

## Выполненные действия и свидетельства (exit + числа + логи)

- Context7 (`/libuv/libuv`) перед кодом шага: `uv_cancel` отменяет
  pending `uv_fs_t` запрос (не начавшийся/не завершённый), callback
  приходит в будущем с `req->result=UV_ECANCELED`, освобождать запрос
  до callback небезопасно. Триггер queued-not-started — принятый
  standalone-способ шага 5 (blocker на единственном потоке пула).
- Формальные прогоны `run_host.py` (каждый: свежая линковка принятого
  объекта + ЧЕТЫРЕ вызова того же бинаря, timeout 30s):
  - `logs/run-step14-run-001.log` sha256
    `0a7f0161603b2dc4147825ac7bf7967eb35f4099b91bffdfdeb1c33005b4a093` —
    build exit 0; cancel exit 1 expected-negative
    (`FAIL_READ_CANCELLED_FROM_GENERATED`, blocker до submit,
    submit rc=0 LIBUV, return-before-callback done=0, cancel после
    yield rc=0 принят, callback result=-125 UV_ECANCELED того же
    запроса, cleanup только после callback, publish
    tag=2/error_rc=-125, resume 1 того же handle, tag-call value=2 →
    store false внутри resume, геттеры 1/0/0, destroy 1, loop clean);
    success exit 0 `RESULT=OK`; reject exit 1 expected-negative;
    async exit 1 expected-negative; checks 54/54 PASS.
  - `logs/run-step14-run-002.log` sha256
    `e114d62fbd3f3749cc1b0a21bd1870f3bb20d8c51d60f80fc059ae790c354620` — те же exit/counts, 54/54 PASS.
  - `logs/run-step14-run-003.log` sha256
    `14d454ff0c881d952befebb9e8f610d87c449563744c2938cfa03405d3f7f474` — те же exit/counts, 54/54 PASS.
- `probe_asan.py` → `logs/probe-asan-step14.log` sha256
  `64b82b60a49b72036503f96630cd7492b1fa4b27328af5de89d4f8f2096c235b`:
  ASan+UBSan, все четыре режима одного бинаря — cancel exit 1 /
  success exit 0 / reject exit 1 / async exit 1, 13/13 PASS, диагностик
  нет (включая resume + validate.failure + destroy кадра на
  cancel-пути и blocker_after). Проба вне кандидата; принятый объект
  целиком не инструментируется.
- `verify_step14.py` → `logs/verify-step14.log` sha256
  `5898c151c52f011f552c2f9250e526b75eb2bb4799cfe33f66ae48aec257864f`:
  exit 0, 103/103 PASS (хеши входов incl. неизменные accepted host
  шага 13 / standalone host шага 5 / объект шага 10 / генератор+IR
  шага 9, якоря единственного `uv_cancel` после yield и единственной
  публикации tag=2 в исходнике, `validate.failure` ветви post IR,
  перепарсинг всех четырёх режимов всех трёх логов,
  executable/fixture/inputdir проверки, ASan/compat привязки).
  Первая попытка верификатора 102/103 FAIL (один якорь верификатора,
  кандидат не менялся) сохранена как
  `logs/verify-step14-first-failed.log` sha256
  `3e21891ddf521850246b1c0de5ce46f9d270ab87967c41322bb91e8729f81911`.
- Совместимость (backward-compatible, baseline task-start
  `a35bd10c25993937e578e981adc92c2c908fc7a4`):
  `logs/compat-step14.log` sha256
  `0391aa245a22cc837da8d742d940cff33f770fa1ecedf6116ac2021fca848a43`
  exit 0 PASS vs HEAD `7c7e49ae…` (только status; accepted шаги 1–13 и
  их продукты, включая host шага 13, объект шага 10 и генератор/IR
  шага 9, без диффов);
  `logs/task-start-compat-step14.log` sha256
  `ce03814478ed3d0bdd722bf7c57a3e82fe5b699f70833063f62ccf711ddc776c`
  exit 0 PASS cumulative (13 коммитов, 512 tracked-путей только под
  `.pdca/`, незакоммичен только status, ignored входы step14 на момент
  записи — 20). Существующие тесты не менялись и не запускались
  (JDK/full gate не заявляется); production/normal-build не тронуты.

## Граница и неизменяемость кандидата

Кандидат заморожен этой записью: после неё host/executable/fixtures не
пересобирались и не перезапускались (хеши перепроверены верификатором при
упаковке). CHECK в этом dispatch не запускался; вердикт принадлежит CHECK.
Коммита до независимого CHECK нет; push/PR/merge/fetch/remote/tracking
изменений нет, публикаций нет. Поздний отказ в отмене через
сгенерированную корутину, гонки, оба порядка handoff, cross-thread
resume, статическая гарантия владения, замеры O0/O2, sync baseline #62,
полный гейт, остаток #104 и весь #105 шагом 14 не заявляются и не
открываются.

CHECK-пакет: `check-packet-step14-pending-attestation.md` (pending attestation;
ready receipt — только после свежей primary attestation freeze-пары).
