# Kolt frontend bootstrap — S2 stage-1 slice (experiments/kolt-frontend-bootstrap)

Disposable spike for issue #65 (campaign `issue-65-frontend-bootstrap`, step S2).
This is **not** the campaign report/recommendation (a later step); it is the
runnable slice plus the evidence boundary for the runs.

## What it is

A JVM-free stage-1 slice: a representative Kolt program is parsed by the existing
#49 generated ANTLR parser (`experiments/csharp-frontend`), a Kolt-authored
semantic component performs binding/type checking and BIR construction for a tiny
subset, and the **unchanged** backend (`bir2cir` → `ilemit`) turns that BIR into a
.NET executable. Stage 0 (compiling the Kolt component itself) may use Java;
stage 1 never does and never invokes `koltc`.

## Layout

- `sample/Sample.kt` — valid representative program (`add` + `main`, Int locals,
  arithmetic, call, `println`); expected output `42`.
- `sample-negative/SampleNegative.kt`, `sample-negative2/SampleNegative2.kt` —
  semantically invalid variants (type mismatch `add(x, true)`; unresolved name
  `add(x, w)`) on the same path.
- `semantic/SemanticComponent.kt` — the Kolt-written semantic component
  (package `S2Slice`). Owns the function registry, scope, type rules and BIR
  module-JSON construction.
- `host/` — C# transport host. Parses via #49 (binder/BirEmitter **not** invoked),
  forwards syntactic facts (names, written types, literal values, expression
  shapes) plus the stdlib `println` declaration identity (metadata fact from the
  reference assembly) to the Kolt component, and writes the Kolt-produced BIR
  verbatim. Rejection → diagnostic, exit 1, no BIR file.
- `stage0-build.sh` — stage 0 (Java allowed, recorded): `scripts/kolt.sh` compiles
  the component to `S2Semantic.dll`, then builds the host. Outputs default to
  `.pdca/issue-65-frontend-bootstrap/rv1/attempts/s2/` so this tree stays
  source-only (override `S2_EVIDENCE_DIR`/`S2_STAGE0_OUT`).
- `run-stage1.sh` — stage 1: sanitized `env -i` runs (java-absent,
  `JAVA_HOME`-unset, koltc-off-path controls; GC caps inside the env; external
  `timeout 600`; streamed logs) of host → BIR → `bir2cir` → `ilemit` → produced
  executable, plus the negative cases.

## Run

```sh
bash experiments/kolt-frontend-bootstrap/stage0-build.sh   # needs JAVA_HOME (JDK 25) + prebuilt build/ backend artifacts
bash experiments/kolt-frontend-bootstrap/run-stage1.sh     # JVM-free; expects printed 42
```

Inputs reused unchanged (pinned by campaign evidence hashes): prebuilt
`build/bir2cir-bin`, `build/ilemit-bin`, stdlib ref/rt assemblies, .NET ref pack
(`~/.dotnet/packs/Microsoft.NETCore.App.Ref/10.*/ref/net10.0`), commit base
`origin/release/0.2.0` @ `e6e300a94732ac79db68afe47cef9bb586877e14`.
No dependency on #59. Production compiler/parser/backend/CI/ADR 0002 untouched.

## Subset and limits

Functions returning Int/Boolean/Unit; Int/Boolean params; `val` locals with
explicit or inferred Int/Boolean type; `return` expressions; binary `+ - * /`
over Int operands; calls (arity ≤ 2) to previously declared functions
(declare-before-use); `println(<expr>)`/`println()`. Shapes outside the subset
are diagnostics, never silent fallbacks.
