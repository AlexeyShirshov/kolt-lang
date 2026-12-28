# DO report — Step 25 (fresh sole writer, N=25/r=1/n=1/3)

Candidate: one executable synchronous Kolt → native slice for #105
(`105-SRC-NATIVE-1..3`): an actual `.kolt` function with `Int` parameters, a
local value and an `Int` result is compiled by an isolated prototype to
generated LLVM IR and executed natively with runtime arguments. Task,
suspension and CLR interop are excluded by this step; no production
compiler/frontend/backend/stdlib, normal-build or existing-test change;
accepted #104 artifacts and Step 24 diagnostic artifacts unchanged.

## What was actually run (each run separate log under `step25/logs/`)

- Opening verified before first write: git toplevel
  `/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
  `experiment/104-105-native-async`, HEAD
  `b013c37a8661c2b0eda5a68e78336282531a1d40`; Step 24 closed
  N=24/r=1/n=1/3; primary-attested boundary pair sha256
  `8df4119afd8298dcc3569703845ae3ba620e44b6dad189a8bce9f3af04fc2517`
  (cmp exit 0, 958753/958753). Context7 (LLVM LangRef/llc) consulted
  before writing the emitter; its version caveat is recorded in the
  observation and the pinned tool `--version` logs govern.
- Runner `run_step25.py` (sha256
  `5995cf6d3a945ad0788c1acc57e47f78287b3eb0d27494f57adf1cafd9bcf2d8`)
  exit 0: pinned user-local LLVM 14 tools by absolute path with the
  recorded `LD_LIBRARY_PATH` (`opt`/`llc`/`llvm-config` report
  `14.0.0`; gcc `11.4.0`); no install/download/sudo.
- Compiler `compiler/kolt_native.py` (sha256
  `55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da`), a
  general recursive-descent emitter for the documented subset (no sample
  names, no per-fixture bodies, no hard-coded expected results):
  - v1 `val t = a * 3 + b; return t - 7` → IR sha256
    `76fb9f1363767a6e736862b9237b138461ca112dd2ce6be9986a7cb0f5de4450`,
    `opt -passes=verify` exit 0, `llc -O0` object sha256
    `fc6f966104c13a6a3c57e1298551106b1181949ce8333f5340a9bb3af029d952`
    (`T compute`), native results at `(7,5),(0,0),(-3,4),(10,-2),(123,456)`
    = `19, -7, -12, 21, 818`.
  - v2 (same signature/name/args, body `a * 5 + b; return t + 11`) → IR
    sha256 `bf2f7bca83c992ef36d5a233c1becb891eaabe0ca5fff344a8bac786c8aa4b24`,
    object sha256 `dd175f9050669a37a0deba29cc43db12250bbd5282b297d6347764953d021c38`,
    native results `51, 11, 0, 59, 1082` — the body edit changes both the
    generated computation (`mul 3`/`sub 7` → `mul 5`/`add 11`) and every
    result at fixed arguments.
  - v3 generality probe (two locals) → IR sha256
    `4703c9613e444a583b9bd2736f8e394fec2b773973cb48831e3004aa56324f00`,
    object sha256 `9cfa97d2e8b7009e813efada51b429d5caac55fca98f39e3c7b4ea9bae59f007`,
    native results `40, 32, -16` at `(7,5),(-3,4),(10,-2)`.
  - 13 native executions total, all exit 0, plus one expected-negative
    no-argument usage probe exit 2 (recorded separately, not a success).
- Unsupported samples (5), compiler exit 1 with `unsupported` diagnostic
  and no output file created: `suspend` function, `Task<Int>` return,
  `.await()` member access, string literal, unknown name.
  (`logs/unsupported-summary.log`.)

## Verification

- `verify_step25.py` (independent line-based `.kolt` evaluator, no
  compiler import): **128/128 PASS** exit 0
  (`logs/verify-step25.log` sha256
  `08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa`),
  recomputing all 13 native results, IR computations/signatures, host
  generation from IR, tool/sample/provenance hashes, unsupported
  rejections, and both compatibility deltas.
- `collect_compat25.py`: **PASS** per-step vs HEAD (tracked diff:
  status only) and cumulative vs task-start `a35bd10c…` (24 commits,
  1076 tracked paths, all under `.pdca/`); backward-compatible.
- Observation: `observation-step25.md` sha256
  `9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26`
  (subset boundary, IR, results, rejections, pinned toolchain/recipe,
  limits/non-claims).

## Not done / not claimed

No Task/suspension/await, no CLR interop, no full `Reader.ReadAsync()`
sample, no suspension inference, no cross-thread/pending/race behaviour,
no production-route claim (production parser/binder and stage-0 `koltc`
are expressly not the required route for this slice); all remaining
original #105 requirements preserved. No commit before CHECK acceptance;
no push/PR/fetch/tracking/publication.
