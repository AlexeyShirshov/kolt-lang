# Evidence-only раунд 2 — тело `IlKernel` в сохранённом измеренном `host.dll`

Действие `step41-kernel-equivalence-allocation`, раунд 2 (CHECK→DO только сбор свидетельств;
кандидат, измеренные артефакты, сырые тайминги и счётчики `N=41/r=1/n=2/3` неизменны;
перемеров и пересборки не было). Закрывает пробел по `105-SYNC-BASE-1` из recheck
`check-recheck-step41-n2.md`: тело IL-ядра ранее не наблюдалось, сравнивался C#-исходник.

## Инструмент и команда (существующий тул, read-only по сохранённому DLL)

- Тул: `ilspycmd` 9.1.0.7988 (`ICSharpCode.Decompiler 9.1.0.7988`), путь
  `/home/alex/.dotnet/tools/ilspycmd`; тул таргетит `Microsoft.NETCore.App 8.0.0`, запуск —
  `DOTNET_ROLL_FORWARD=LatestMajor` на установленный runtime 10.0.12 (записано в логе).
- Команды (все exit 0, argv/env/вывод — `logs/il-inspect-round2.log`,
  sha256 `a8646f46d4f670fe1e7d4f83b14c494a8249714d3562390defed2a89d8a85065`):
  `ilspycmd --version`;
  `ilspycmd -il -t Program build/host-out/host.dll`;
  `ilspycmd -t Program build/host-out/host.dll` (декомпилированный C# для читаемости; выводы ниже — по IL).
  Драйвер: `inspect_il41.py`. Копия артефакта не создавалась; DLL только читалась.

## Привязка идентичности DLL и происхождению запусков

- Измеренный DLL: `build/host-out/host.dll` sha256
  `144bfd096350a9566ff836edeea02940aef7834a43c2cdc0af7d3df6f02ede17`, размер 8192
  (пересчитано инспекцией и зафиксировано в шапке `logs/il-inspect-round2.log`).
- Происхождение: `host/Program.cs` sha256 `2fd46c13…1787517c` (полный — в логе инспекции),
  `host/host.csproj`, `logs/build-host.log` (dotnet build Release в `build/host-out`, exit 0);
  тот же `host.dll` запускался сохранёнными прогонами (`run_step41.py`: argv `dotnet <host-out>/host.dll timing|verify`,
  заголовки в `logs/host-timing-1.log` sha256 `5ebe1b19…dff14cdb`, `logs/host-verify.log`).
  Тело ниже — из этого же файла, а не из пересобранного артефакта.

## Тело `Program::IlKernel` (IL, RVA 0x2050, code size 45)

```
IL_0000: ldc.i4.0        IL_0001: stloc.0        IL_0002: br.s IL_0027   ; i = 0; goto head
  head IL_0027: ldloc.0; ldarg.2; blt.s IL_0004   ; while (i < n)
  body IL_0004: ldloc.0; ldc.i4 4095; and; stloc.1                    ; j = i & 4095
                ldarg.1; ldarg.0; ldloc.1; ldelem.u4; xor              ; x = x ^ a[j]
                ldc.i4 1664525; mul; ldc.i4 1013904223; add            ; x = x*1664525 + 1013904223 (uint32 wrap)
                starg.s x                                             ; обновить параметр x
                ldarg.0; ldloc.1; ldarg.1; stelem.i4                  ; a[j] = x
                ldloc.0; ldc.i4.1; add; stloc.0                       ; i++
IL_002b: ldarg.1; ret                                                 ; return x
```

Подтверждено по телу (не по исходнику): индексация маской `i & 4095`; загрузка `a[j]`
(`ldelem.u4`); `xor`, умножение на `1664525`, сложение `1013904223`; запись в буфер
(`stelem.i4` по тому же `j`); возврат итогового `x`. Семантика batch/pass: проверка
`i < n` стоит в голове цикла (первый переход — сразу на head), поэтому при `batch=0`
тело не выполняется и метод возвращает входной `x` без изменений; при `n>0` выполняется
ровно `n` итераций, `x` протекает между итерациями через параметр (как значение, передаваемое
вызывающим), буфер обновляется на месте. Это в точности та же нагрузка, что в проверенном
native IR `src/kernel.ll` (`batch`: `icmp slt` в голове, `and 4095`, load/xor/mul/add/store,
phi-`x`, возврат) — операции, константы, порядок и семантика возврата совпадают;
сравнение signed-порядка (`blt.s`/`icmp slt`) эквивалентно на домене `i,n ≥ 0`.

## Границы этого наблюдения

- IL-листинг получен существующим декомпилятором из сохранённого DLL; JIT-компиляция этого
  IL при исполнении не наблюдается (исполнение покрыто сохранёнными verify-результатами,
  checkpoint-траекториями и Python-моделью), C#-исходник телом не подменялся.
- Наблюдение не переизмеряет ALLOCATION/native: граница аллокаций остаётся как в раунде 1
  (managed-счётчик текущего потока; native-интервал — только цикл вызовов `batch`; runtime
  native-счётчика/полного native-пути в сохранённых свидетельствах нет).
- Кандидат и счётчики не изменены; `105-S2` не закрыт этим свидетельством.

Pointer-лог: `logs/il-inspect-round2.log` (шапка с хешами происхождения + `--version` +
полный IL типа Program + декомпиляция, exits в шапках секций).