#!/usr/bin/env python3
import hashlib
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step22"
CHECK="""## Вердикт: accepted — шаг 22

Проверен замороженный кандидат `N=22/r=1/n=1/3` на `experiment/104-105-native-async`, HEAD `ee8e4481942447b6c81e24b2d42489c70ef87876`. Локальная и внешняя копии checkpoint побайтно совпадают по аттестации primary: `cmp` exit 0, SHA-256 `0d051f086873ab992bb995be7f1b1785e902d0c416d11369229a1b08b4bf15e0`.

| Критерий | Статус | Основание |
|---|---|---|
| `104-SYNC-NATIVE-1` | `met` | Журнал связывает запуск IRBuilder-генератора, верификацию IR и выпуск O0/O2 PIC-объектов с нативными вызовами `host_verify_o{0,2} verify` (exit 0). В обоих объектах `sync_kernel_batch` — отдельный глобальный символ, а эталонный `batch` линкуется отдельно. Дизассемблирование подтверждает SysV AMD64 ABI; сигнатура и контракт буферов записаны. Это подтверждает пригодность ABI для ordinary P/Invoke, но не загрузку библиотеки из CLR. `logs/run-step22.log:164–398`, `observation-step22.md:14–43`. |
| `104-SYNC-NATIVE-2` | `met` | По 16 исполненных случаев на O0 и O2, включая две цепочки с переносом состояния. Возвращённые значения и checksum всех 4096 элементов совпали с исполненным C-эталоном #62 и пересчётом из исходных правил. При `n=4096`, seed `1`: состояние `315715585`, checksum `16052861133302284288`, 17 отметок. Сравнивались позиции и число progress stamps, а не абсолютное время. `logs/verify-{o0,o2}.log`, `logs/verify-step22.log:51–86`. |
| `104-SYNC-NATIVE-3` | `met` | 30 нативных запусков после прогрева, все exit 0: по три серии на пять размеров для O0 и O2. Число завершённых вызовов проверено по сырым записям, финальные состояния и checksum цепочек совпали с `refchain`. При `n=4096` медианы O0/O2 — `11\u202f722 / 5\u202f872 нс/batch`, по 6000 вызовов на вариант. Разброс указан; `54 / 50 нс` при `n=0` характеризуют вклад обвязки и не вычитаются. LLVM 14.0.0, target, команды и фактические уровни оптимизации записаны. `logs/run-step22.log:399–471`, `logs/verify-step22.log:87–252`. |

**Оценка критериев и находки.** Критерии покрывают оба пункта исходного #104 о синхронном baseline; противоречий и непроверяемых требований в границе шага нет. Сравнения с текущим HEAD и стартовым baseline подтверждают `backward-compatible`: существующие тесты, production-код и штатная сборка не затронуты. Первый сбой линковки сохранён в журнале и не воспроизводится на замороженном кандидате. Подтверждённых дефектов кандидата нет.

**Пределы проверки.** Высокая уверенность для проверенных случаев и условий этого хоста. Замер не характеризует P/Invoke или GC и не устанавливает универсальный предел различимости. CLR-вызов, итоги GO/NO-GO по #104 и требования #105 этим вердиктом не приняты.

**Маршрут: CHECK → ACT.** Зафиксировать приёмку и выполнить предусмотренный локальный автокоммит шага 22. Без удалённых операций и публикации; #105 не открывать до завершения #104.
"""
INDEP="""PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 22 accepted (N=22/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d47cd6d4bffeOHvZNz1oTGDRJ9 ("Build synchronous native baseline", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 85 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d47c78c08ffeZUUq3mkUow2qIr ("Verify synchronous native baseline"): 6 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-22 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = synchronous IRBuilder integer kernel via C ABI from a native host, verified against #62 (16 cases each at O0/O2: returned state, buffer checksums, progress marks; medians at 4096 iterations 11722 ns/batch O0, 5872 ns/batch O2); this is a baseline WITHOUT managed/native transition, explicitly not a P/Invoke or GC measurement; final #104 conclusions remain open (later steps); #105 not started.

Proceed: ACT step 22 (retrospective), then LOCAL autocommit, then planner boundary decision for step 23. No push/PR without fresh user show+approve.
"""
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
for name,text in [("check-report-step22-accepted.md",CHECK),("check-independence-actual-runs-step22.md",INDEP)]:
    p=f"{STEP}/{name}"
    open(p,"w",encoding="utf-8").write(text)
    print(name, sha(p), len(text.encode()), "first=", text.splitlines()[0][:60])
