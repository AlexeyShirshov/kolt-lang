# Evidence report — Step 59 round 1 (`step59-root-release-baseline-predicate`)

Evidence-only раунд 1 по маршруту recheck CHECK → DO (только сбор свидетельств). Кандидат n=2, счётчики `N=59/r=1/n=2/3` и положительные квитанции n=2 не изменялись; пересборки и повторного запуска приложения не было. Вердикт принадлежит recheck CHECK.

## Припиненный CHECK и дефект

CHECK recheck (`ses_d4546c03bffeGv8B8bQcI2nn0R`, дословно `check-report-step59-n2-recheck.md` sha256 `187fe538a1d791bd4a8ca000afdf9379daf9b5bf66db7b4ce8732e760f06ab2a`) при n=2/3: `105-GC-OVERLAP-1/2/3` — `met` (behavior refuted для дефекта), но строка `pdca-coder` §Code evidence requirements — `unverified`: нет квитанции, что тот же исполняемый тест отклоняет сохранённую n=1 трассу именно из-за преждевременного освобождения. Дефект `105-GC-OVERLAP-3/root-release-before-both-attempts-end`: первое подтверждение n=1/3, исправление 1 применено при n=2/3, поведенчески refuted recheck'ом при n=2; этот раунд закрывает только evidence-binding пробел, счётчики не меняет.

## Действие: тот же замороженный предикат на сохранённых n=1 трассах

Инструмент: `own_predicate59.py` sha256 `4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26` (тот же файл, что принял исправленные n=2 трассы в `logs/regression-gc-own-resume-seed{7,0}.log` с exit 0). Runner раунда: `evidence-round1/run_evidence_round1_59.py` sha256 `6246bdb4ff3853e91c2e56a797c9baee3015f3c55dcc296997f184a60dcaf829`; привязки кандидата до/после равны (`logs/bindings-before.log` sha256 `03f8ac3a…` = по значениям `logs/bindings-after.log` sha256 `b5ab493f…` по содержимому списков; host/compiler/bridge/predicate/lib и обе трассы n=2 + обе трассы n=1 snapshot неизменны).

Точные argv и исходы (полные логи с UTC/exit/stdout/stderr — `evidence-round1/logs/`):

```
python3 /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step59/own_predicate59.py gc-own-resume /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step59/n1-snapshots/logs/run-gc-own-resume-seed7.log
  -> exit 1 (logs/predicate-n1-seed7.log sha256 a9e29ba48a649667301242c0e6ff053c3e1c652c43f6f83cf3d7ab7e8e6e49d8)
python3 /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step59/own_predicate59.py gc-own-resume /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step59/n1-snapshots/logs/run-gc-own-resume-seed0.log
  -> exit 1 (logs/predicate-n1-seed0.log sha256 8649c87b10e54e6c44c67d744644f996b6fecb22a8cb5cf9fcc5f0cbca9f86bd)
```

Диагностика предиката на обеих трассах включает не только отсутствие новых маркеров (`TASK_RELEASE_CALLBACK_DEFERRED count=0`, `HOST_GCOVERLAP_HANDLE_RELEASE count=0`, нарушения gc-overlap/deferred-release порядков), но и явную причинную причину: `immediate TASK_RELEASE_CALLBACK present in gc-own trace (rooted handle freed before both attempts ended — the n=1 defect)`.

## Отдельный readout фактического порядка (та же сохранённая трасса)

`root_release_order_readout59.py` sha256 `b1a16426a90f0e0170699955e29e8e3c21f8b5d048eb7bf7654e3a1a8f3eaea2` (только чтение сохранённых трасс; предикат/кандидат не менялись) → `logs/order-readout.log` sha256 `c54803e537116fe895e81874fa70f927902cf2542fc358780a936eec9888fc92`. Для обоих seed (7: `c2ecc00e…`, 0: `721852b8…`) фактические строки n=1:

```
:103 TASK_RELEASE_CALLBACK ... liveRoots=0 releaseCount=1        (немедленное освобождение root)
:107 OWNERSHIP_RESUME_RELEASED seq=4 ...
:108 CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=42|35
:109 OWNERSHIP_TEARDOWN_WAIT_RETURNED seq=3 waited=1
:114 HOST_OWN_TEARDOWN_JOINED joined=True ...
:140 HOST_DESTROY_CHILD ...
:155 HOST_RELEASE_PROBE second_ret=0 liveRoots=0 releaseCount=1
отсутствуют: TASK_RELEASE_CALLBACK_DEFERRED, HOST_GCOVERLAP_HANDLE_RELEASE
checks: release_before_trampoline_return=True, release_before_teardown_wait_return=True,
        release_before_teardown_join=True  (оба seed)
```

То есть отказ предиката на n=1 связан именно с фактическим ранним освобождением на `:103` — до возврата из trampoline (`:108`), до возврата teardown из ожидания (`:109`) и до его join (`:114`), — а не только с отсутствием маркеров n=2. Итоговый `HOST_RELEASE_PROBE` (`:155`) подтверждает лишь счётчик, как отметил CHECK r1.

## Переиспользованные положительные квитанции n=2 (без перезапуска)

- `logs/regression-gc-own-resume-seed7.log` sha256 `381495bb9849a258a7fa5a761eccfe14cfd23e5e8bc52451fac2ecfaa908552a` — exit 0, PASS тем же предикатом на исправленной трассе seed7 (`logs/run-gc-own-resume-seed7.log` sha256 `63755aee…`).
- `logs/regression-gc-own-resume-seed0.log` sha256 `44cfe4a4c81e09a2bde57c03dda07f3f762eb95762c81c989acd3ccc02fe1a5a` — exit 0, PASS на seed0 (`logs/run-gc-own-resume-seed0.log` sha256 `d670707b…`).

Сводка раунда: `logs/evidence-summary.log` sha256 `7e4ceb2e07e47caed9df28c824b1441135155dd83329b635886cd64908239110` (`RESULT=PASS`, оба reject как ожидалось, bindings unchanged). Кандидат, счётчики и статус-пара n=2 (до этой evidence-записи) неизменны; новые файлы только под `evidence-round1/` и запись статуса раунда.
