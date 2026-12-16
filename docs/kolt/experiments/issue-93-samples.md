# Issue #93 sample manifest

[`issue-93-samples.jsonl`](issue-93-samples.jsonl) contains actual observations, not generated or resampled trials. Each line includes a `kind`. The first line records the exact local source paths and input hashes.

| Kind | Selection |
|---|---|
| `differential` | All 87 case rows: case, class, disposition and exits where present; not the full subprocess ledger |
| `compile` | All 90 measured rows: workload, route, mode, tag, iteration, elapsed ms, managed bytes and peak RSS bytes |
| `runtime` | All 72 rows: workload, route, round, measured flag, exit, parsed host fields and PE digest |
| `release_gate` | All 160 rows with a checksum: workload, language, batch, round, measured flag, exit, checksum, elapsed ms, managed bytes, load and PE digest |

Extraction command used in the evidence workspace: `python3 .pdca/issue-93/rv1/deliver-experiment.py`. It reads the paths in the provenance line with `json.loads`, projects the fields listed in the table without changing sample values, and writes one compact JSON object per row in source order. `runtime.pe_sha256` comes from `artifact.sha256`. The helper and full raw data remain local; the tracked sample rows are sufficient to recompute the published medians and dispersion. For runtime elapsed ms use `1000 × elapsed_ticks / stopwatch_frequency`. Discard rows with `measured: false` when recomputing runtime and #46 medians. Compile rows already exclude warmups.

## Local evidence index

These paths identify the retained local evidence; they are not tracked content:

- `.pdca/issue-93/rv1/S5/check-verdict-s5-r3.md` and `S5/check-handoff-s5-r3.md`: accepted matrix and its evidence boundaries.
- `.pdca/issue-93/rv1/S6/RESULTS.md`, `S6/check-verdict-s6-r3.md`, `S6/regather-r2/check-handoff-s6-r3.md`: final compilation measures and independent CHECK.
- `.pdca/issue-93/rv1/S7/RESULTS.md`, `S7/regather-r1/do-report-addendum-r1.md`: runtime samples, raw aggregation and host interval proof.
- `.pdca/issue-93/rv1/S7/regather-r2/check-handoff-s7-r3-final.md`, `S7/regather-r2/receipt-audit.json`, `S7/terminal-plan-decision.md`: actual failing #46 data, gate rule application, and S7 disposition before the owner's delivery decision.
