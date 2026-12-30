# DO report — Step 13 (104-NATIVE-ASYNC-1..3), candidate frozen pending attestation

Исполнитель: fresh sole writer `ses_d487bb17fffeQ94hmZwQWM1D4J` (DO, cheap tier),
manual, без elected adapters. Цикл: **N=13/r=1/n=1/3**, contract rv1.
Pre-write подтверждение: `git rev-parse --show-toplevel` =
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD
`e06c06e0ef79569ed3dea6467b2d25c168ad498a` (принятый шаг 12 закрыт
N=12/r=1/n=1/3), дерево — только модифицированный status (boundary шага 13).
Открыто против primary-attested boundary-пара sha256
`0f6781fd6b0a2b6583378a3d3b90a75d7bfbe940fb439ed2bb40d43cb892f277`
(cmp exit 0, 443048/443048; лог
`../logs/external-checkpoint-copy-boundary-step13.log`). ACT-авторизация
N=12→N=13 уже записана исходящим writer'ом; этот dispatch открыл только
шаг 13 (N=13/r=1/n=1).

## Замороженный кандидат

- `step13/src/host.cpp` sha256
  `7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7` —
  successor принятого host шага 12 (шаг 12 host не редактировался):
  определения семи внешних `adapter_*` принятого объекта шага 10 поверх
  реального libuv; инъекция шага 12 внутри `adapter_submit_read`
  сохранена дословно (INJECTED, без вызова libuv). Новый async-режим
  (`--async-read-error`, runner передаёт каталог): реальный `uv_fs_read`
  принимается (rc=0, LIBUV) внутри сгенерированного ramp, ramp
  приостанавливается и возвращает handle хосту до callback, затем один
  callback того же запроса на loop-потоке доставляет настоящую ошибку
  libuv `UV_EISDIR` (-21); адаптер после exactly-once cleanup публикует
  `tag=2`/`error_rc=-21` через существующий `adapter_outcome_*` канал
  (без нового ABI-формата ошибок; сгенерированный код неизменен и
  проверяет лишь `tag==1`) и резюмирует тот же кадр ровно один раз;
  внутри resume сгенерированная ветвь `validate.failure` читает tag=2
  и store-ит false (наблюдаемое действие после resume, seq-привязанное
  к коду callback; счётчик/первый-байт геттеры не вызываются), затем
  финальный suspend. Хост получает ровно один терминальный неуспех,
  destroy/cleanup/close ровно по разу, loop закрывается чисто.
- `step13/build/run-001|002|003/host` — 34840 bytes каждый, sha256
  `4fdb7c94227696871c5bad93f0ab7072c755866cdc145881f1b631aba3e066ba`
  (байт-идентичны; линковка `g++ -std=c++20 -O2 -Wall -Wextra -Werror`
  с принятым `step10/obj/suspend_read_104.o` и `-luv`) + fixture
  `input.txt` (`libuv-host-step2-ok\n`, 20 bytes, seed=67) и каталог
  `inputdir/` каждого прогона.
- `observation-step13.md` sha256
  `be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238` —
  кандидат-связанное наблюдение:
  трасса async с seq-привязкой к post-IR `validate.failure`,
  lifetime/cleanup, точное разделение LIBUV-callback-error vs INJECTED
  vs success, оба контроля.

## Выполненные действия и свидетельства (exit + числа + логи)

- Context7 (`/libuv/libuv`, `/websites/libuv_en`) перед кодом шага:
  `uv_fs_t.result < 0` означает ошибку в callback; `uv_fs_req_cleanup`
  обязателен после завершения запроса. Триггер каталога — принятый
  standalone-способ шага 4 (open успешен, `pread` даёт EISDIR).
- Формальные прогоны `run_host.py` (каждый: свежая линковка принятого
  объекта + ТРИ вызова того же бинаря, timeout 30s):
  - `logs/run-step13-run-001.log` sha256
    `721c03f1f8f94f1c35273389e2610fa79b269fc9a108079dd538530d6832e71e` —
    build exit 0; async exit 1 expected-negative
    (`FAIL_ASYNC_READ_ERROR_FROM_GENERATED`, submit rc=0 LIBUV,
    return-before-callback done=0, callback result=-21 UV_EISDIR,
    cleanup 1, publish tag=2/error_rc=-21, resume 1 того же handle,
    tag-call value=2 → store false внутри resume, счётчики геттеров
    1/0/0, destroy 1, loop clean); success exit 0 `RESULT=OK`;
    reject exit 1 expected-negative (`FAIL_SUBMIT_REJECTED_FROM_GENERATED`);
    checks 42/42 PASS.
  - `logs/run-step13-run-002.log` sha256
    `7647d41a0f9d89c5f0648b5011c16d5a1c8984a0964f74ac9061031f6baa3843` — те же exit/counts, 42/42 PASS.
  - `logs/run-step13-run-003.log` sha256
    `0bb4d692f2a953d463b6756160ccb85f5f492186f691aa225c63520efa1dd736` — те же exit/counts, 42/42 PASS.
- `probe_asan.py` → `logs/probe-asan-step13.log` sha256
  `3478fefd13298aee1e022326a66e35726296212997886955965b45b56824465e`:
  ASan+UBSan, все три режима одного бинаря — async exit 1 / success
  exit 0 / reject exit 1, 10/10 PASS, диагностик нет (включая resume +
  validate.failure + destroy кадра на async-пути). Проба вне кандидата.
- `verify_step13.py` → `logs/verify-step13.log` sha256
  `092f67db506e20b0bff2c5166e9941c989123260650239b4fd62c98fa82db7e1`:
  exit 0, 87/87 PASS (хеши входов incl. неизменные accepted host шага 12 /
  объект шага 10 / генератор+IR шага 9, якоря `validate.failure`
  ветви post IR и единственной публикации tag=2 в исходнике,
  перепарсинг всех трёх режимов всех трёх логов, executable/fixture/
  inputdir проверки, ASan/compat привязки).
- Совместимость (backward-compatible, baseline task-start
  `a35bd10c25993937e578e981adc92c2c908fc7a4`):
  `logs/compat-step13.log` sha256
  `7bbc63569c76556bd2c2f598d1132ebfc11726abb3cee83b7ecfd1c672998f9d`
  exit 0 PASS vs HEAD `e06c06e0…` (только status; accepted шаги 1–12 и
  их продукты, включая host шага 12, объект шага 10 и генератор/IR
  шага 9, без диффов);
  `logs/task-start-compat-step13.log` sha256
  `e1de700d32b1e511cfcd1097dfe8feef41c2ab5ac0cdc10698c7369f5ae0356e`
  exit 0 PASS cumulative (12 коммитов, 476 tracked-путей только под
  `.pdca/`, незакоммичен только status, ignored входы step13 на момент
  записи — 20). Существующие тесты не менялись и не запускались (JDK/full
  gate не заявляется); production/normal-build не тронуты.

## Граница и неизменяемость кандидата

Кандидат заморожен этой записью: после неё host/executable/fixtures не
пересобирались и не перезапускались (хеши перепроверены верификатором при
упаковке). CHECK в этом dispatch не запускался; вердикт принадлежит CHECK.
Коммита до независимого CHECK нет; push/PR/merge/fetch/remote/tracking
изменений нет, публикаций нет. Отмена через сгенерированную корутину,
гонки, оба порядка handoff, статическая гарантия владения, замеры O0/O2,
direct/indirect, sync baseline #62, полный гейт, остаток #104 и весь #105
шагом 13 не заявляются и не открываются.

CHECK-пакет: `check-packet-step13-pending-attestation.md` (pending attestation;
ready receipt — только после свежей primary attestation freeze-пары).
