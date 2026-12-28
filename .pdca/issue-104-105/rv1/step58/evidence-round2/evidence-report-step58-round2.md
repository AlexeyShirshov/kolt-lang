# Evidence report — Step 58 corrective round 2: повторный seed-41 сценарий на исправленной сборке

Статус: corrective-свидетельство при `N=58/r=1/n=2/3` для recheck по
дефекту `105-SYNC-CONTAIN-2/callback-fault-diagnostic` (fix 1:
защищённое чтение `Message` в generated adapter). Вердикт не выносится.

## Сценарий (тот же, что негативный baseline n=1)

Evidence-only тело `DiagProbe.BadMessageAdjust` (байт-в-байт то же, что
в раунде 1: fixture sha256 `4d537f03257489bef0fafcb3f366eec827edf3193e25a309f8eb89357867a629`,
host sha256 `f7bb27211082bf01011c8cf60684cfef628087adabbce2342602dc892c9d6832`)
на исправленном кандидатном adapter'е: diag-host ссылается на уже
собранный кандидатный `UnifiedFaultGenerated.dll` напрямую (копия сверена
по хэшу), `libunifiedfault.so` грузится из кандидатной сборки
(LD_LIBRARY_PATH); привязки кандидатных артефактов до/после запуска равны
(`logs/bindings-before.log`/`bindings-after.log`,
`candidate_bindings_unchanged=True` в `logs/diag-summary.log` sha256
`105ca55894f55a30d143bfc3c15083ae1b66e0270b5d45e43a83af4032efbcb8`).
Команда: `python3 .pdca/issue-104-105/rv1/step58/evidence-round2/run_diag58.py`
(exit 0); внутри ровно один запуск host с seed 41.

## Фактический исход на исправленной сборке

`runs/run-diag-seed41-badmessage.log` sha256
`25e1b536df94f6ce6e911ad6ad7c429bba7a1df07f5bf20dc257e91f88e5e2cc`,
**exit=0, stderr пуст**, один pid/osTid:

`HANDLE_ACQUIRED` → LINK1/stage1/stage10 (seed 41) →
`CALLBACK_ADAPTER_ENTER invocation=1 arg=41` →
`DIAG_FIXTURE_THROW exceptionType=DiagProbe.BadMessageException` →
`DIAG_MESSAGE_GETTER_ATTEMPT` (второе исключение
`InvalidOperationException` из getter'а) →
`CALLBACK_ADAPTER_CATCH exceptionType=DiagProbe.BadMessageException
exceptionMessage=<message-getter-threw> outcome=1 payload=0` →
stage 12/13 dummy 0 без success-стадий → `LINK5… outcome=1
nativeReturned=true` → ровно один `DIAG_CALLER_FAULT_OBSERVED
UnifiedFaultGenerated.MixedFaultException afterNativeReturn=true` →
`CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1
beforeExit=true` → `RESULT=DIAG_COMPLETED seed=41 outcome=1 payload=0
successResultWouldBe=124 observed=fault adapterInvocations=1
diagFixtureInvocations=1 handleAcquired=1 handleReleased=1
callbackCleared=1`.

Сравнение с сохранённым негативом n=1 (`evidence-round1/…` sha256
`0082adf0…`, exit=-6 SIGABRT, после getter-attempt — unhandled стек в
`ContainedAdjust`, без catch/native/caller/cleanup): тот же сценарий на
исправленной сборке доходит до fault outcome=1 штатно. Затронутые
варианты подтверждены на той же исправленной сборке кандидатным runner:
targets seed 29/30, success seed 7 и extreme, missing seed 7 — все как
на n=1 (см. observation §4); детали — в `logs/unifiedfault-summary.log`
и verifier 211/211.

Пределы: один диагностический тип с бросающим getter'ом `Message`;
прочие diagnostic-аксессоры и fatal-пути не упражнялись; кандидат n=1 и
его негативная трасса сохранены в `n1-snapshots/` и `evidence-round1/`
без изменений. Автокоммит — только после приёмки.
