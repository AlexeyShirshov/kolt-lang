# CHECK packet — Step 17 (PENDING primary attestation, not a ready receipt)

Цикл: N=17/r=1/n=1/3, autonomous, overlay pdca-coder. Кандидат заморожен
DO ses_d48382fb1ffeEfaJUO1xwf6Hh3. Этот пакет НЕ является ready receipt:
ready receipt выпускается только после независимой primary attestation
freeze-пары status (копия в designated external path после freeze-записи).

## Оригиналы (verbatim источники)

- PLAN шага 17: `.pdca/issue-104-105/rv1/plan-step17-boundary.md`
  sha256 e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588
  (критерии 104-INDIRECT-MATRIX-1..4 — точный текст там).
- Исходная задача и критерии кампании: `rv1/check-receipt-step1-ready.md`,
  `rv1/scout-issue-104.md`, `rv1/scout-issue-105.md`; принятый baseline
  шага 1 и acceptance шагов 1–16 — в status (`.pdca/status/issue-104-105.md`).
- DO-наблюдение: `step17/observation-step17.md` sha256
  43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c;
  DO-отчёт: `step17/do-report-step17.md` (хеш — в status §Step 17).

## Кандидат (идентичности)

- gen17.cpp 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638
- host.cpp bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d
- pre-lowering.ll a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a
- post-lowering.ll 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551
- run-001: o0.ll 7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88 (46589 B),
  o2.ll 6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b (16070 B),
  o0.o f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0 (7200 B),
  o2.o 63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925 (3960 B);
  прогоны 001–003 байт-идентичны по IR/объектам/executable.

## Что сверить по критериям (PLAN — авторитет)

1. MATRIX-1: один ABI, разное live state до suspend и нужное после resume
   (pre IR: live word calls до coro.suspend, terms после; post/IR: обе
   цели outlined .resume/.destroy при O0/O2); трассы каждой ячейки —
   выбранная цель, результат того же чтения, resume, cleanup.
2. MATRIX-2: машинный код `call_entry_indirect` — `callq *%reg` при O0/O2
   в objdump -dr (logs прогонов, llvm-objdump часть); direct callers —
   PLT32 на ramp. Отличать от косвенного coroutine resume через helper.
   Storage неизвестной цели — observation §storage (ABI без frame-arg;
   ramp выделяет coro.size через malloc сам).
3. MATRIX-3: IR/машинный код/размер по объявленной области ячейки
   (caller+цель; cleanup только когда отдельное тело есть), таблицы в
   observation; retained spills (store/load counts), inlining/elision —
   только как наблюдаемо (malloc в IR+runtime matched=1).
4. MATRIX-4: frame allocations/read и requested bytes/read по ячейкам из
   событий (100/100; 40/72 B), snapshot после warmup; layout 40/72 B
   align 8 отдельно. Шаг 16 контролем не является (observation объясняет).

## Свидетельства

- run_matrix.py ×3 exit 0, 321/321 PASS: logs/run-step17-run-001.log
  (028963f0698fc0859b4e7549672363331480889dcc4098f6a83c42fffc65cc89),
  002 (3583562e…), 003 (0c81eccd…); first-failed ×3 сохранены.
- verify_step17.py exit 0, 37/37: logs/verify-step17.log.
- probe_wrongseed.py exit 0, 15/15 expected-negative:
  logs/probe-wrongseed-step17.log.
- gen-run001.log exit 0; compat + task-start-compat exit 0 PASS
  (backward-compatible; HEAD 708961da5…; baseline a35bd10c…; 16 коммитов,
  640 tracked только под .pdca/).
- Пределы: timing/native stack/#105 не заявляются DO (см. observation).

CHECK не выполнялся DO. Вердикт принадлежит независимому CHECK после
primary attestation freeze-пары; коммит — только после acceptance.
