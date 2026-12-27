## Answer

- Оба ядра выполняют одну recurrence над заранее подготовленным массивом из 4096 `uint32`: для каждой итерации `j = i & 4095`, загрузка `a[j]`, `x = (x ^ a[j]) * 1664525u + 1013904223u` с арифметикой `uint32`, запись `a[j] = x`; возвращается итоговый `x`. При `batch=0` тело цикла не выполняется. Managed IL-ядро — `IlKernel`; native LLVM IR — `batch`, с циклом, загрузкой, XOR, умножением, сложением, записью и возвратом. Исходники: `host/Program.cs:15-25`, `src/kernel.ll:10-33`.
- Сверка проверяет конечный `x`, три точки массива и FNV-1a массива; в `analysis41.json` указаны совпадение Python-модели и отсутствие расхождений checkpoint (`checks`, строки 303–318). Это подтверждает сохранённые проверки, не отдельный анализ каждой native-инструкции.
- Managed-измерение ограничено рабочим потоком и циклом вызовов: счётчики аллокаций и Gen0 читаются до/после таймера, а печать результата — после таймера (`host/Program.cs:86-103`). В анализе `alloc_nonzero_rows` и `gc0_delta_rows` пусты, 248 строк для host (`logs/analysis41.json:5-8,303-307`). Это наблюдение о managed-потоке; оно **не измеряет native allocations**.
- В сохранённом native-only пути измеряемый интервал охватывает только цикл вызовов `batch` между `clock_gettime` (`src/control.c:50-59`). `batch` в LLVM IR содержит только цикл и операции над переданным буфером, без вызовов аллокатора (`src/kernel.ll:10-36`); build-логи фиксируют LLVM `opt`/`llc` и сборку shared library/control из `kernel.o` (`logs/build-llc.log:1-5`, `logs/build-lib.log:1-5`). Это описывает видимый исходный IR и границу замера, но не является runtime-счётчиком или полным доказательством отсутствия всех allocation-вызовов в машинном native-пути.
- В строках `analysis41.json` поле `iters`/сводная метка `completed_verified_calls_per_rep` означает **число вызовов kernel на повтор**, а не число внутренних итераций kernel. Для batches `0/16/256/4096` это соответственно `200000/50000/8000/300` вызовов на rep, 31 rep на managed path и 62 native-only строки (два запуска по 31); `n` в `ns_per_call` — число повторов, 31 для IL/P/Invoke и 62 для объединённого native-only. Источник параметров: `host/Program.cs:64-69`; native-only повторяет их в `src/control.c:40-45`. Сырые логи выводят это же число в колонке с названием `iters`: `logs/host-timing-1.log:7` и `logs/control-timing-1.log:6-8`. Термин `iters` поэтому неоднозначен и требует явной расшифровки как “calls per repeat” в сводке.

## Pointers

- `.pdca/issue-104-105/rv1/step41/host/Program.cs:15-25,64-103` — managed recurrence, параметры, границы таймера и счётчиков.
- `.pdca/issue-104-105/rv1/step41/src/kernel.ll:10-36` — LLVM IR ядра.
- `.pdca/issue-104-105/rv1/step41/src/control.c:40-59` — native-only параметры и измеряемая область.
- `.pdca/issue-104-105/rv1/step41/logs/analysis41.json:5-8,77-80,303-318` — объёмы строк, completed calls и проверки; `.pdca/issue-104-105/rv1/step41/observation-step41.md:18-36,53-57` — описание setup и managed allocation boundary.
- `.pdca/issue-104-105/rv1/step41/logs/host-timing-1.log:6-8` и `control-timing-1.log:6-8` — заголовки и пример сырых знаменателей.
- Проверенные SHA-256 артефактов в доступном тексте не обнаружены; значения можно подтвердить лишь отдельно, не выполняя запрещённые пробы.

## Unconfirmed

- Не подтверждены хеши артефактов и checkpoint SHA-256 по содержимому доступных файлов.
- Нет сохранённого runtime-native allocation counter или полного дисассемблированного пути, позволяющего непосредственно наблюдать/исключить allocation-вызовы в native-интервале. Наличие allocators вне `batch`-тела или системных/runtime-эффектов из managed-счётчиков не устанавливается.
- Не найдено отдельного сохранённого дисассемблирования managed IL kernel body; инспектор фиксирует методовые RVA/metadata (`logs/inspector-host.log:6-9`), но не выводит тело IL.