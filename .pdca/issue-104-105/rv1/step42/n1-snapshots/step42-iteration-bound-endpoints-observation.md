## Answer

1. **Stamp and batch semantics.** The host allocates `stride = n / 256 + 1` timestamps per batch. `ManagedKernel` records a timestamp after completing iterations 256, 512, …, 65536, then writes one final timestamp after the loop; the native batch is analyzed with the same 257-mark-per-batch layout. Each mark’s array position maps to the completed-iteration count `256, 512, …, 65536`. The saved `points.bin` rows contain batch start, batch end, then those marks. The analysis uses batch boundaries in lower-bound arithmetic, but does **not** include marks exactly on an inner-window boundary (`L < lo` and `hi < R`).

2. **Native-forced windows.** The saved summary reports 444 confirmed windows, 425 with at least one strictly in-window mark, and 51,206 such marks; therefore **19 windows have no strictly in-window marks**. These are distinct from the 19 no-progress windows in the managed-forced negative control (all 449 there have zero marks). The summary does not list the 19 native window IDs or their adjacent marks/batch boundaries. Per-window JSON records `L`, `R`, duration, mark count, and iteration lower bound, but does not preserve which mark indices or timestamps were counted. Consequently, those exact trace-level details are **not established by the saved analysis output cited here**.

3. **Clock binding and boundary classification.** The analysis maps event timestamps using anchor brackets and maps native timestamps using calibration brackets. It reports per-run native-clock offset interval/width and event-offset width; the summary states anchor-mapping width ≤1449 ns and native-clock calibration width ≤40 ns. A native mark is accepted only when its entire calibrated interval lies strictly inside the mapped inner window. This supports the reported strict mark classification rule, but the artifacts cited here do not expose the boundary-adjacent mark indices/timestamps needed to independently enumerate which marks were excluded near each boundary.

4. **Iteration lower bounds and summary.** The saved analysis computes a per-window lower bound using batch start/end and mark positions, with completed-iteration indices inferred from the mark array. It reports native-forced lower-bound stats across all 444 windows: min 0, p50 27,393, p99 62,209, max 64,001; among the 425 windows with progress, p50 is 30,209. Thus the stated median is a **reported lower-bound median**, not an exact iteration count. The batch-boundary arithmetic is present in the analysis code, but the summary alone cannot independently validate each window’s arithmetic or the specific no-mark/boundary-adjacent cases.

5. **Numeric discrepancies.** `analysis42-summary.log` reports managed stampcost stamped/unstamped medians `1.389882` / `1.329002` ns/iteration, delta `0.06088`, ratio `1.045809`; native values are `1.369525` / `1.302907`, delta `0.066618`, ratio `1.05113`. The DO report rounds managed impact to `+4.6%` and says “~17 ns per mark”; the summary’s displayed managed delta is `0.06088 ns/iteration`, so those statements are not the same unit/quantity. For clock widths, the report says anchor mapping ≤1449 ns; the analysis summary itself does not include width maxima, and one inspected JSON run records event-offset width 1455 ns. The discrepancy is **6 ns**. Native-clock width in that inspected run is 40 ns, matching the report’s stated maximum.

## Pointers

- `.pdca/issue-104-105/rv1/step42/host/Program.cs:47-57` — managed loop stamps after each 256 completed iterations and once after loop completion.
- `.pdca/issue-104-105/rv1/step42/host/Program.cs:101-104,167-181,193-200` — stride, batch start/end capture, and serialized point layout.
- `.pdca/issue-104-105/rv1/step42/analyze42.py:26-27,68-74` — stride and mark-index-to-iteration mapping; native calibration intervals.
- `.pdca/issue-104-105/rv1/step42/analyze42.py:47-55,88-91` — anchor/calibration offsets and mapped inner window.
- `.pdca/issue-104-105/rv1/step42/analyze42.py:102-121` — strict mark-in-window test and batch-based lower-bound arithmetic.
- `.pdca/issue-104-105/rv1/step42/logs/analysis42-summary.log:3,7-9` — median duration, native-forced counts/lower bounds, stampcost values.
- `.pdca/issue-104-105/rv1/step42/logs/analysis42.json:19-28,64-73` — example event/native clock widths; first managed-forced details begin at lines 97 onward.
- `.pdca/issue-104-105/rv1/step42/do-report-step42.md:50-64` — report’s counts, width maxima, and stampcost wording.

## Unconfirmed

- Exact identities, mark indices/timestamps, and batch boundaries for the 19 native-forced no-mark windows and for marks adjacent to any window boundary were not confirmed from the saved summary/per-window JSON fields inspected.
- A complete cross-run listing of clock-width maxima and all managed-forced duration discrepancies was not extracted; the specific confirmed discrepancy above is the 1455 ns JSON event width versus the report’s ≤1449 ns statement.
