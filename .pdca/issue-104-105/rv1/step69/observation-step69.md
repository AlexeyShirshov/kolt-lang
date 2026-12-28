# Observation — Step 69: защитное свидетельство `105-D2/G1` при повторной выдаче слота (#105)

Статус документа: DO-свидетельство шага 69 для независимого CHECK
(`105-G1-1..3`); вердикт не выносится. Это изолированный прототипный
путь по плану шага; production parser/binder и stage-0 `koltc` не
используются.

Критерии — `.pdca/issue-104-105/rv1/plan-step69-boundary.md`
(sha256 `e0d58e52e94adabbb84002b16a753c152b0d9d33478ce2c3daddac724d0bbee8`):
`105-G1-1` (один и тот же слот, закрытое прежнее поколение и живое
новое поколение; допуск действующей идентичности отличается от
отказа старой до выдачи права на доступ к Task/frame/исходу новой
операции), `105-G1-2` (старая идентичность не меняет состояние,
владение или право на resume/cleanup новой операции; подмена
исключена не только при сравнении идентичности, но и при
последующем разрешённом доступе), `105-G1-3` (новая операция
продолжает фактический сгенерированный Kolt-путь, получает ровно
один правильный терминальный исход и однократно освобождает
ресурсы).

Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

Основа: HEAD `bdb5f420d051372527ac1b06c25d3a796aef533f`, ветка
`experiment/104-105-native-async`; шаг 68 закрыт (`N=68/r=1/n=2/3`,
принят только локальный итоговый отчёт #105; whole-goal CHECK не
принят, единственный обязательный остаток — `105-D2/G1`). Шаг 39
(fix1+fix2) подтверждает последовательный отказ для retired token
при естественном переиспользовании слота; настоящего шага добавлен
контраст admission/refusal, повторные предъявления после admission,
предъявление вторым потоком при живой pending-операции и
пост-комплишн станция — без повторения whole-goal CHECK.

## 1. Действующий защищённый протокол (привязка к принятой линии)

Изменения в принятом прототипе шага 39 нет: `proto/compiler/…`
sha256 `a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504`,
`proto/bridge/bridge.c` sha256
`b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383`
(байт-в-байт принятые копии; сверка `logs/scaffold69-identity.log`,
`logs/identity-pins.log`). Протокол (шаг 39 fix1+fix2):

- Фиксированный пул из 8 слотов ×88 Б, round-robin; каждое создание
  получает следующее поколение (поле токена +84) и зануляет слот.
  Хост-предъявляемая непрозрачная идентичность — generation-aware
  handle `(generation<<3)|slot`, а не сырой указатель слота.
- `kolt_clr_token_resolve_handle` (`bridge.c:418-421` →
  `kolt_token_live_for_presented:394-416`) возвращает указатель на
  структуру слота только при exact совпадении поколения с живой
  записью; иначе NULL. Сгенерированные `@kolt_resume_token` и
  `@kolt_token_ack_yield` первым действием разрешают handle
  (`compiler:939-996`; lowered IR `build/migrationawait-lowered.ll:218,259`);
  блок `stale.gen` печатает `RESUME_TRACE stage=13` через
  `kolt_clr_token_stale_trace` и возвращает INT_MIN **до**
  ownership-gate и до любого `getelementptr`/load полей токена
  (verifier проверяет порядок в IR, §7).
- Каждая мостовая host-запись повторно валидирует предъявленное
  поколение при каждом вызове, до разыменования или изменения
  состояния: generation-query (`generation_of:433-477`, mismatch →
  −1:472-474), `token_is_retired` (777-806), `token_retired_claim`
  (808-831), ownership try/close/wait/release/state
  (852-913/923-974/976-1020/1022-1058/1060-1081, helper
  `presented_ownership_gen_matches:846-850`), `token_release`
  (1151-1202, проверка поколения живой записи:1172), все
  token-getters через `live_for_presented` (1091-1149). Трейсы
  stale-отказов ownership печатают только предъявленные
  slot/generation, не текущее поколение новой операции.
- После успешного resolve generated-internal путь работает с
  указателем структуры как прежде (ownership pointer-form, claim
  cmpxchg, поля frame); это внутренний протокол после admission,
  не внешняя граница (предел §9).

## 2. Один сгенерированный путь (та же библиотека, что принята)

Компилятор и исходник — принятые шаги 37–39 байт-в-байт; хост
`proto/host69/Program.cs` sha256
`1afbeba84a27556d15a519ef6f8d8c0c999f65187fcdcc285d15ed0e14673ea8` —
копия принятого probe-host шага 39 только с новым режимом
`g1reuse` (патч `patch_host69.py`; принятый host шага 39 не тронут,
пин в `logs/identity-pins.log`).

Собранная `build/librepeat69.so` sha256
`b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987` —
**байт-в-байт та же библиотека**, что принятая библиотека шага 39
fix2 (`b2311c2d…7987`); pre-IR `09c0e30a…2284fd` совпадает с pre-IR
шага 39 n=2. Descriptor копируется байт-в-байт из принятого шага 39
(sha256 `222b103a…1308`); resolved-идентичность фикстуры-cancel
сверена инспектором (kind 1, `Task\`1`, `System.Threading.Tasks`,
arg `08`; сырой coded-byte в blob — assembly-local, см. §7).
Канонические контроли на той же новой библиотеке: `after` seed7 —
`RESULT=OK mode=after result=42 … claim=1 origin=1 resume_count=1`
(`logs/run-after-seed7.log`); `obtain` — Task-only
(`logs/run-obtain.log`).

## 3. Сценарий `g1reuse` (два процесса)

Каждый процесс: одна загрузка библиотеки (`HOST_LIB_LOADED` ×1),
один loop-owner A, циклы 1–9 — настоящие pending `Task<int>` на том
же сгенерированном пути (`caller(seed)`, yield+ack на A, gate
`CompletePending(35)`, прямой CLR continuation → native trampoline,
результат `seed+35`). Цикл 1 завершён и очищен обычным путём
(`SEQ_CLEANUP cycle=1 … destroys=2 tokenRelease=1/0`); его handle
`0x8` (gen 1, slot 0) сохраняется хостом как opaque IntPtr и более
не разыменовывается managed-кодом. Цикл 9 занимает **тот же
физический слот**: `TOKEN_CREATE` gen1 и gen9 показывают один
указатель слота `0x7a3a7792a480`, slot 0, handle `0x8` → `0x48`
(естественный round-robin без принуждения адресов).

Пока цикл 9 жив и pending (после yield/регистрации, до ack),
хост выполняет станции:

1. `G1_CURRENT_ADMIT_1`: resolve(current) → ненулевой указатель
   слота; genQuery=9, ownershipState=0 (OPEN), isRetired=0,
   child через current равен child на yield; claim/outcome/acked=0,
   WaitingForActivation, live/active=1.
2. `G1_STALE_REFUSE_1`: тот же набор предъявлен со старым handle:
   genQuery/isRetired/retiredClaim/ownershipState=−1, resolve=NULL,
   tryResume=−1, closeForTeardown=−1, releaseResume=0,
   waitResumeDone=−1, tokenRelease=0, resume/ack=INT_MIN (stage=13);
   после проб claim/outcome/acked/done/resume_count=0, frames не
   done, WaitingForActivation, live/active=1, genQuery(current)=9.
3. `G1_CURRENT_ADMIT_2`: resolve(current) — тот же указатель, что в
   admit_1; genQuery=9, ownershipState=0 — право current не
   подменено и не утрачено.
4. `G1_HAMMER`: второй OS-поток (hammerOsTid ≠ loopOsTid)
   предъявляет старый handle 300 раз по 12 входам, пока цикл 9
   pending и gate не открыт: все 12 счётчиков отказов =300/300
   (resume/ack INT_MIN, try/close/wait/resolve/gen/state/isRetired/
   retiredClaim отказы, tokenRelease/releaseResume=0); после join
   состояние current нетронуто (см. §5).
5. Обычный ack current → gate → continuation (origin=1).
6. `G1_STALE_POSTCOMPLETE`: после ровно одного исхода, до cleanup:
   resume/ack=INT_MIN, tokenRelease=0, close/try/gen/own/isRetired
   отказы; curResult=50 (seed7) / 1043 (seed1000), claim=1,
   resume_count=1, liveTokens=1, ownershipActive=0 (DONE).
7. Обычный cleanup current: destroys=2, tokenRelease=1/0,
   handleSecond=0, live/active=0 (`SEQ_CLEANUP cycle=9`).

Порядок станций в логе строгий:
`ADMIT_1 < первый stage=13 < REFUSE_1 < ADMIT_2 < HAMMER <
SEQ_RESUMED(9) < POSTCOMPLETE < CLEANUP(9)` (проверяется runner и
verifier). Трейсов stage=13 в каждом процессе ровно 622 = станция1
(2) + hammer (600) + postcomplete (2) + retired-cleanup циклов
1–9 (18); ownership-stale трейсов: try/close ≥301, release/wait
≥300 (300 hammer + станции).

## 4. `105-G1-1`: тот же слот, допуск против отказа до доступа

- Тот же слот: TOKEN_CREATE gen1/gen9 — один указатель, slot 0;
  gen1 закрыт (complete+release в цикле 1), gen9 жив на всех
  станциях (WaitingForActivation до gate, live/active=1).
- Различение: ADMIT_1/ADMIT_2 показывают допуск current
  (resolve→указатель, genQuery=9, OPEN, child-frame), REFUSE_1 —
  отказ старой записи на тех же входах до выдачи указателя:
  resolve=NULL и блоки `stale.gen` в IR возвращают INT_MIN до
  ownership/frame-доступа; трейс stage=13 стоит между ADMIT_1 и
  REFUSE_1 в порядке лога. Query-значения старого handle (−1×4)
  не раскрывают поколение/состояние новой операции.
- Случай двух слотов и проверки до существования новой операции
  исключены конструкцией: слот один, новая операция жива на всех
  предъявлениях.

## 5. `105-G1-2`: без эффекта и без подмены при последующем доступе

- Неизменность наблюдаема на каждой станции: claim/outcome/
  acked/done/resume_count, done-флаги parent/child frame, статус
  Task, live/active счётчики и genQuery(current) сверяются
  host-Expect'ами сразу после отказов (station1, hammer-after,
  postcomplete) и независимо парсятся runner/verifier из логов.
- Подмена при последующем доступе исключена на двух уровнях:
  (a) каждая мостовая запись повторно валидирует поколение при
  каждом вызове (§1) — поэтому предъявления после admission
  (ADMIT_2, hammer, POSTCOMPLETE) отказываются так же, как первое;
  (b) в generated-входах resolve — первое действие, и
  ненулевой результат возможен только при exact-match с живой
  записью; отклонённый вход не получает указателя структуры,
  поэтому не может изменить lifetime новой операции. Равноценная
  часть здесь — структурная: тот же протокол, что исполняется на
  реальном пути (библиотека байт-идентична принятой fix2), а не
  отдельная модель.
  Предел: между успешным resolve current и его последующим
  использованием generated-код работает с указателем без повторной
  проверки поколения; подмена в этом окне потребовала бы
  освобождения слота владельцем current и перевыдачи — действий,
  которые stale-предъявитель выполнить не может (release/close
  ему отказаны) и которые вне рассматриваемого перекрытия (§9).

## 6. `105-G1-3`: один исход и один cleanup той же операции

События связаны с одной проверяемой операцией цикла 9
(handle/taskId/token/gen сверяются на каждой строке):
`SEQ_YIELD(9)` → станции §3 → ack current → gate ret=1 →
`SEQ_RESUMED cycle=9` (continuationOsTid ≠ A, origin=1, claim=1,
resume_count=1, result=seed+35: 50 / 1043; ровно один
`TASK_RESULT_EXTRACT` для handle цикла 9 — verifier) →
`G1_STALE_POSTCOMPLETE` (liveTokens ещё 1; stale не может ни
release, ни close завершённую операцию) → `SEQ_CLEANUP cycle=9`
(destroys=2 ровно, tokenRelease 1 затем 0, второй handle-release
0, live/active=0). Мост-дельты цикла (read/is_completed/register/
result/release по 1, token create 1) проверяются host-Expect'ами
внутри процесса; отклонённый вход не меняет наблюдаемый жизненный
цикл, потому что все его формы в §3 возвращают отказ до выдачи
указателя и до мутации (§5), а все терминальные события после
станций несут token `0x48`/gen 9 того же слота.

## 7. Пробы, сохранённые неудачи, среда, совместимость

- Runner pass 1 (сохранён в `logs/first-failed/`): raw blob
  фикстуры-cancel (`…4108`, TypeRef row 16) не равен descriptor
  completed-фикстуры (`…3908`, row 14) — identity принята по
  resolved TypeRef, как в шаге 39; сборка/линк при этом были
  зелёными, прогоны не запускались из-за гейта runner'а.
  Pass 2: ошибочное runner-ожидание `ownershipActive=1` на
  POSTCOMPLETE (фактически 0=DONE после исхода; host-Expect'ы
  проходили, CHECK_FAIL отсутствовали) — снимок двух g1reuse
  логов + summary сохранён в `logs/first-failed/`, ожидание
  исправлено только в runner. Библиотека между попытками не
  менялась (sha256 выше во всех запусках).
- Binding-пробы: поддельный descriptor (`08→09`) и отсутствие
  descriptor'а — compile exit 1 без выходного файла
  (`logs/unsupported-summary.log`, 2/2).
- Среда: pinned user-local LLVM 14.0.0 абсолютными путями с
  `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`
  (caveat: извлечённым `opt`/`llvm-config` нужен этот loader-путь),
  dotnet 10.0.401, gcc 11.4.0, target `x86_64-pc-linux-gnu`
  (версии/хэши инструментов — `logs/env-*.log`,
  `logs/env-tool-identity.log`). Новых .NET API поверх принятого
  хоста не добавлено (те же `NativeLibrary`/`GCHandle`/
  `Task.ContinueWith`/`ManualResetEventSlim`/`Thread`), отдельный
  Context7 не потребовался; production C# не затронут и не является
  маршрутом, прототип под `.pdca/` вне production-индекса — факты
  сверены чтением принятого кода, компилятором, IR и трассами;
  codegraph для production-символов не применим к изолированному
  прототипу (нет production-изменений).
- Совместимость (backward-compatible): `logs/compat-step69.log`
  (working vs HEAD — только `.pdca/status/issue-104-105.md`;
  step69-каталог игнорируется git-правилами и целиком под
  `.pdca/`) и `logs/task-start-compat-step69.log` PASS —
  кумулятивно от `a35bd10c…` 9676 путей, все под `.pdca/`.
  Принятые артефакты шагов 1–68 не изменялись (пины шага 39 и
  библиотека сверены в verifier §1).

## 8. Воспроизведение

```bash
python3 .pdca/issue-104-105/rv1/step69/run_step69.py        # exit 0 failures=[] (logs/run-summary.log)
python3 .pdca/issue-104-105/rv1/step69/collect_compat69.py # exit 0 PASS
python3 .pdca/issue-104-105/rv1/step69/verify69.py          # exit 0, 86/86 (logs/verify-step69.log)
```

## 9. Пределы и не-заявки

- Проверена только рассмотренная последовательность: одна живая
  операция цикла 9 на loop-owner A; hammer-поток предъявляет stale
  во время pending-жизни операции, но владелец в это время не
  мутирует токен (ждёт join до gate). Общая потокобезопасность
  реестров не заявляется: в частности, чтение поколения живой
  записи в `live_for_presented` после `live_index` не под mutex —
  конкурентные release/create того же слота этим перекрытием не
  упражнялись и вне вывода.
- Не заявляются: произвольные GC-порядки, конкурентное ABA при
  гонке двух живых входов на resolve, pointer-form внутренний
  протокол после успешного resolve как внешняя граница, поведение
  при всех 8 живых слотах (token_create → NULL вне объёма),
  completed-путь как носитель G1 (контроль `after` — только
  регрессия пути), скорость/время, production-готовность.
- Совпадение физических адресов не провоцировалось: переиспользование
  слота — естественный round-robin после 8 созданий; освобождённая
  память не разыменовывалась (stale-пути решают по записям реестра
  до разыменования токена). Вывод ограничен G1 в рассмотренных
  перекрытиях; G2–G7 шага 68 не пересматриваются. Полный #105
  остаётся открытым до whole-goal CHECK.
