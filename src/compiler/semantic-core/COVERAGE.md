# Supported syntax and per-row fixture coverage — Kolt semantic core (#61 matrix)

This document publishes, for the agreed first executable language subset of #61
("Agreed first executable language subset" matrix), the exact supported syntax of the
Kolt-authored semantic core and the automated fixture coverage of every matrix row.
It is the step-12 coverage publication (S-12.1), updated for step 15 (S-15.1–S-15.3); the
syntax text below is the same slice documented in [`README.md`](README.md) §Supported
input slice, updated for step 12 and step 15.
Accepted evidence from earlier steps is credited only for the exact claims it proves;
rows or forms without automated evidence are listed as explicitly open at the end.
This document does not declare A-03/A-09 publication completeness.

Gates that produce the evidence:

- `tests/semantic-core/run.sh` — model-level gate (stage-0 build, then JVM-free
  bound-model and refusal checks for every fixture below).
- `tests/semantic-core/run-stage1.sh` — execution gate (bound model → explicit
  `--emit-bir` bridge → `bir2cir` → `ilemit` → CIL execution on stage 1, with
  java/koltc/gradle/dll2klib tripwires clean; refusals assert no BIR/assembly output).
- `tests/differential-step13/` — differential gate for the Fib/sumSquares kernel
  only (step 13, S-13.1): stage 1 (JVM-free sanitized segment, tripwires clean) vs
  the JVM legacy frontend as a separate oracle (`koltc` via `scripts/kolt.sh`),
  pairwise-equal observable results through one ExecRunner host; see its
  `README.md`/`RESULTS.md`. The JVM frontend is not part of stage 1 or a fallback.

## Exact supported syntax (bounded slice)

One or more authored `.kolt` files accepted by `KoltFrontend.CheckExecutable` (#59
admission; experimental ownership modifiers are rejected there with `KFE0003`), bound in
one compilation with optional package declarations and explicit imports, containing
top-level functions with:

- explicit primitive `Int`/`Boolean` parameters (no ownership modifiers);
- explicit `Int`/`Boolean`/`Unit` return type (omitted return type is implicit `Unit`);
- block bodies with `return` (bare `return` valid for `Unit`), `if`/`else` statements and
  `while` loops with `Boolean` conditions whose blocks contain supported statements
  (`return`, nested `if`/`while`, local declarations, assignments, Unit expression
  statements); a literal `while (true)` has no false edge and no `break` in this slice,
  so it never completes normally (step 15);
- local declarations: initialized `val name = expr` / `var name[: Type] = expr` (type
  inferred from the initializer or explicit `Int`/`Boolean`/`IntArray`), and — step 12 —
  uninitialized declarations with an explicit type only (`val name: Int`, `var name: Int`),
  governed by definite-assignment analysis (below); an untyped uninitialized declaration
  is refused (`KSE0002`);
- assignments to mutable locals and to `IntArray` elements;
- lexical scopes: nested blocks may shadow an outer local or parameter (distinct bound
  declaration identity per declaration; reads resolve innermost-first through the
  FIR-adapted scope tower); a same-scope duplicate declaration is refused (`KSE0005`);
- value expressions: name references, integer/boolean literals, supported calls;
  `Int` arithmetic `+ - * / %` → `Int`; `Int` comparisons `< <= > >= == !=` → `Boolean`;
  `Boolean` equality `== !=` → `Boolean`; short-circuit `&&`/`||` on `Boolean` operands
  (step 12; serialized by the bridge to BIR `cond` nodes so the right operand and its
  effects evaluate only when needed); unary `-`/`+` on `Int` and `!` on `Boolean`
  (step 12); typed `if` expressions `if (cond) a else b` with `Boolean` condition and
  matching branch types (step 12);
- bounded `IntArray` slice: `IntArray(size)`, `.size`, indexed read/write with `Int`
  index and `Int` value;
- calls: same-file top-level functions (recursion and forward references), explicitly
  imported cross-file source functions, same-name source overloads distinguished by their
  parameter-type lists and selected by exact signature — never by name or declaration order;
  zero applicable overloads is `KSE0011` and more than one is `KSE0006`, both at the call
  span, while an identical name + parameter-type list remains a duplicate (`KSE0005`)
  (step 15), selected `kotlin.io` stdlib functions (e.g.
  `println(Int)`) resolved from `Kolt.Private.Stdlib` metadata, exported functions of a
  separately compiled Kolt library resolved from producer metadata carriers, and public
  static non-generic CLR methods with decoded `Int32`/`Boolean`/`Void` signatures;
  argument count and logical/decoded types must match the selected declaration exactly;
- a parameterless `Unit` `main` is the emitted entry point.

Definite assignment (step 12, binder-owned flow facts; the bridge performs no analysis):
parameters and initialized locals are assigned on entry; an assignment makes a local
definite from that point; at an `if`/`else` join the definite set is the intersection of
the branches that can complete normally (a missing `else` contributes the incoming set;
a branch that always returns contributes nothing, so nested joins compose — step 15); a
`while` body is analyzed from the incoming set but does not make its assignments definite
after the loop. Reading a
local that is not definitely assigned is refused at the read span (`KSE0027`). Assigning a
`val` that is already definite — or that may already have been assigned on some path
(e.g. assigned inside one `if` branch, then assigned again after the `if`) — is refused
(`KSE0016`). The bridge serializes uninitialized locals as BIR `var` without `init` and
renames scope-colliding locals (shadowing) to span-unique BIR names derived from the bound
declaration identity; functions without collisions keep plain source names.

Everything outside this slice that reaches the binder is refused with a source-located
diagnostic (`KSE*`, or #59 `KFE*` pass-through) and no bound model, BIR or assembly —
there is no legacy-frontend fallback. Unsupported forms proven by fixtures include:
unresolved/out-of-scope names (`KSE0001`), unsupported constructs and operand-type
combinations (`KSE0002`), return-type mismatch (`KSE0003`), incomplete returns on a
reachable path (`KSE0004`), duplicates (`KSE0005`/`KSE0006`), `val` reassignment
(`KSE0016`), pre-definite-assignment reads (`KSE0027`), `if`-expression branch mismatch
(`KSE0028`), initializer/assignment type mismatch (`KSE0013`), and the metadata-boundary
refusals `KSE0007`–`KSE0026` (missing/ambiguous/inapplicable target, stdlib and
Kolt-library declarations; malformed or conflicting identity carriers; unreadable compile
references). Ownership constructs are refused at #59 admission (`KFE0003`);
`fixtures/step12/negative/ownership.kolt` proves the refusal through the
emission-requested path (`--emit-bir`: exit 1, four span diagnostics at 1:13/1:26/2:5/3:5,
no BIR/assembly, tripwire-clean in `run-stage1.sh`).

## Per-row coverage of the #61 matrix

`run.sh` = model gate; `run-stage1.sh` = execution gate (CIL executed, values asserted).

| Matrix row (#61) | Positive automated evidence | Compile-fail evidence (span diagnostic, no BIR/assembly) |
|---|---|---|
| Source and declarations: .kolt files, packages, explicit imports, multiple files, typed top-level functions, Unit `main`; cross-file/cross-package calls; unresolved/ambiguous names | `fixtures/step07/{main,math}.kolt` (two files, two packages, explicit import; execution stdout `285`, both input orders identical model+BIR); `fixtures/step08/app/main.kolt`, `fixtures/step09/app/main.kolt` (consumer without producer source); `fixtures/step12/positive/shortcircuit-main.kolt` (`Unit main` entry point) | `fixtures/step07/negative/unresolved-import.kolt`, `ambiguous-import.kolt` (`KSE0020`); `fixtures/upstream/unresolved-reference.kolt` (`KSE0001`, adapted upstream); `fixtures/clr/negative/unresolved-import.kolt` (`KSE0007`) |
| Types and values: Int/Boolean/Unit/IntArray; literals; explicit local types and inference; implicit Unit | `fixtures/positive/{identity,boolean,two-functions,unit-return}.kolt`; `fixtures/upstream/function-return-types-positive.kolt` (adapted upstream); explicit-type locals in `fixtures/step12/positive/{branches,definite}.kolt` executed; implicit-Unit declarations in `fixtures/step12/positive/implicit-unit.kolt` (`announce`/`touch`/`main` without a return-type annotation bind as `Unit`, entry `main` executed with observable stdout `42`) | `fixtures/step12/negative/incompatible-initializer.kolt`, `incompatible-assign.kolt` (`KSE0013`); `fixtures/upstream/function-return-types-mismatch.kolt` (`KSE0003`, adapted upstream); `fixtures/clr/negative/incompatible-signature.kolt` (`KSE0008`) |
| Locals and scope: val/var, initialization, assignment, nested blocks, lexical scopes; reject val reassignment, pre-definite-assignment reads, out-of-scope names; shadowing and branch joins | `fixtures/step12/positive/branches.kolt` executed: `branchValue(true)=10`, `branchValue(false)=32` (val definite-assigned in both branches); `shadowed(5)=6005`, `shadowed(-3)=-3003` (inner `val seed` shadows the parameter; distinct identities in model, span-renamed in BIR, correct values in CIL); `fixtures/step12/positive/definite.kolt` executed: `counted()=15`, `loopTotal()=6`; `fixtures/step15/positive/nested-branches.kolt` executed (step 15): `nestedValue(true,true)=10`, `(true,false)=20`, `(false,true)=30`, `(false,false)=40` (assigned on every reachable nested path), `returningBranch(true)=1`, `returningBranch(false)=9` (assigned on the only normally-completing path) | `fixtures/step12/negative/val-reassign.kolt`, `val-second-assign.kolt`, `val-branch-reassign.kolt` (`KSE0016`); `definite-read.kolt`, `definite-loop-read.kolt` (`KSE0027`); `fixtures/step15/negative/nested-missing.kolt` (`KSE0027` at the read span 10:12: reachable nested path without assignment); `duplicate-local.kolt` (`KSE0005`); `out-of-scope.kolt` (`KSE0001`); `use-before-decl.kolt` (`KSE0001`); `fixtures/negative/unsupported-local-declaration.kolt` (untyped uninitialized, `KSE0002`) |
| Primitive expressions: Int arithmetic and unary +/-, comparisons, Boolean !, &&/|| short-circuit; value results, operand-type failures, short-circuit with observable effects | `fixtures/positive/fib.kolt`, `sum-squares.kolt` (arithmetic/comparison execution); `fixtures/step12/positive/unary.kolt` executed: `negate(7)=-7`, `negate(-7)=7`, `invert(true)=false`, `mixed(5)=0`, `mixed(-3)=8`; `fixtures/step12/positive/modulo.kolt` executed: `remainder(17, 5)=2`, `remainder(-17, 5)=-2`, `remainderVariant(20)=7` (truncated `%` semantics); `fixtures/step12/positive/shortcircuit.kolt` executed: `safeDivide(0)=2` (division skipped), `safeDivide(2)=1`, `divideOr(0)=3`, `divideOr(100)=4`; `fixtures/step12/positive/shortcircuit-main.kolt` executed with observable stdout `7`, `7`, `1011` — `mark()` is skipped by `false &&` and `true \|\|`, produced by `true &&` and `false \|\|` | `fixtures/step12/negative/logical-operand-type.kolt` (`flag && 1`, `KSE0002`); `unary-operand-type.kolt` (`!value` on Int, `KSE0002`); `fixtures/negative/unsupported-binary-expression.kolt` (Int `&&`, `KSE0002`) |
| Control flow: blocks, if/else statements, typed if expressions, while, return; both branches, backedges, definite assignment, return completeness, branch type checks | `fib.kolt` (if/else both paths, recursion); `sum-squares.kolt`/`array-loop.kolt` (while backedges); `fixtures/step12/positive/ifexpr.kolt` executed: `pick(true)=10`, `pick(false)=32`, `absolute(-9)=9`; branch-join definite assignment in `branches.kolt` (above); `fixtures/step15/positive/while-true.kolt` executed (step 15): `firstHit(1)=100`, `firstHit(3)=300`, `countdownFrom(4)=0`, `countdownFrom(0)=0` (return from inside a literal `while (true)`, no false missing-return error; `flowCanCompleteNormally=false`) | `fixtures/step12/negative/ifexpr-branch-mismatch.kolt` (`KSE0028`); `fixtures/negative/incomplete-return.kolt`, `missing-return.kolt` (`KSE0004`); `fixtures/step15/negative/while-reachable-exit.kolt` (`KSE0004` span 0:78 at 1:1: reachable exit from `while (flag)` ends without the required `Int`); `fixtures/step12/negative/cond-if-type.kolt`, `cond-while-type.kolt` (non-Boolean `if`/`while` conditions, `KSE0012` with spans, no BIR via the emission path in `run-stage1.sh`) |
| Functions and calls: ordinary top-level calls, recursion, overload resolution incl. same arity/different types; Fib(10)=55; exact declarations; missing/ambiguous overloads | `fib.kolt` executed `fib(0)=0`, `fib(1)=1`, `fib(10)=55` (direct MethodDef recursive tokens); `triangular.kolt` (`triangular(5)=15`, different name); `fixtures/clr/positive/{add,choose-int,choose-bool,noop}.kolt` (exact decoded-signature selection, executed); step-08 Boolean producer discrimination (`fixtures/step08/app/bool-caller.kolt`); `fixtures/step15/positive/overloads.kolt` executed (step 15): Kolt-source `pick(Int)`/`pick(Boolean)` selected by exact signature (`pick(5)=1005`, `pick(true)=2000`, `pick(false)=3000`, `usePick()=3005`; exact declaration identity asserted in model and BIR) | `fixtures/clr/negative/{wrong-arity,unresolved-callee,incompatible-signature}.kolt` (`KSE0008`); `ambiguous-member.kolt` (`KSE0009`); `fixtures/step07/negative/no-applicable-source.kolt` (`KSE0011`); `fixtures/step09/negative/no-applicable.kolt` (`KSE0025`); `fixtures/step15/negative/overload-no-applicable.kolt` (`KSE0011` at the call span 13:12 for `pick(IntArray(3))` — same arity, no applicable overload) |
| Arrays and selected stdlib: IntArray construction/size/indexed read/write, println(Int); sumSquares(10)=285; index/value type checks; real stdlib metadata resolution | `sum-squares.kolt` executed `sumSquares(0)=0`, `(3)=5`, `(10)=285`; `array-loop.kolt` (`windowSum(5)=19`); `println(Int)` from `Kolt.Private.Stdlib` metadata executed with stdout `285` (step 07), `55` (step 09), and step-12 short-circuit main | `fixtures/negative/{array-index-type,array-read-index-type,array-value-type}.kolt` (`KSE0014`/`KSE0015`); `fixtures/step07/negative/no-applicable-stdlib.kolt` (`KSE0022`); missing stdlib binding fixtures (`KSE0019`/`KSE0021`, incl. runtime-twin-only controls) |
| Separate compilation and CLR interop: separately compiled Kolt library + consuming app; imported public static .NET methods; direct target-aware metadata import; exact assembly/owner/signature; same-arity overloads; reference/runtime twin selection | `fixtures/step08/{library,app}` (Kolt library `sumSquares` + CLR `Add` executed: stdout `285`, `combined(10)=327`); `fixtures/step09/{library,app}` (recursive `fibmath.fib` producer consumed without source, `fib(10)=55`); compile-reference set selected by SDK/MSBuild in both gates (reference assembly included, runtime twin excluded, asserted; since step 14 the Kolt producer itself is selected the same way via `SemanticProducerRef` on the `DumpSemanticCompileRefs` context — producer + `Kolt.Private.Stdlib` + CLR ref each exactly once in the dumped set, bound declaration `sourcePath` inside that set, refusal when the selected set lacks the producer); exact identities asserted in model, BIR, CIR and IL | `fixtures/clr/negative/{runtime-only-overload,runtime-only-import,no-compile-refs}.kolt` (runtime twin never substitutes, `KSE0007`/`KSE0008`); framework-only reference set control; carrierless-library fixture (`KSE0024`, absent carrier); `tests/semantic-core/malformed-library/` fixture (present but malformed `bogus-format` carrier, `KSE0024` at the import span, no BIR via the emission path); conflicting producers (`KSE0024`, both reference orders) |

Generation claims above are grounded in BIR/CIR/IL inspection inside
`run-stage1.sh` (exact `nativeMethodKey`/`declarationId` transfer, MethodDef vs
MemberRef tokens, decoded signatures) plus executed observable results (runner
`RESULT=` lines and entry-point stdout). Differential checks against the JVM legacy
frontend are credited for the Fib/sumSquares kernel by `tests/differential-step13/`
(pairwise-equal stage-1 vs JVM-oracle observable results at fib inputs
0, 1, 2, 10, 15, 20 and sumSquares inputs 0, 1, 3, 10, 20, 100, including
`fib(10)=55` and `sumSquares(10)=285`, with a distinguishing negative control);
they were not re-run for the step-12 constructs, whose expected values are the
shared Kotlin semantics hand-derived per case and asserted against executed CIL.
No claim is made for forms listed as open below.

## Explicitly open / not claimed by this slice

- Definite assignment beyond the tested shapes: assignments inside a `while` body do not
  definite-assign after the loop (proven), branch joins intersect over normally-completing
  branches including nested multi-level joins and always-returning branches (step 15,
  proven), and a literal `while (true)` never completes normally (step 15, proven);
  assignments in conditions of `if` expressions are not modeled or fixture-proven.
- Overload resolution beyond exact logical-type signature matching of source declarations
  (step 15): conversions, default/vararg parameters and metadata-carrier overload families
  are outside this slice.
- Shadowing of functions/imports and shadowing across parameters of the same function
  beyond the tested local-over-parameter case: not in the slice.
- Ownership forms beyond the tested modifiers (`move`/`borrow`/`owned` in
  `fixtures/step12/negative/ownership.kolt`): refused at #59 admission (`KFE0003`).
- Stdlib surface beyond `kotlin.IntArray` facts and selected `kotlin.io` functions
  (println family), general default imports beyond bounded `kotlin.io`, star/alias/type
  imports: outside the slice.
- Classes, generics, nullability, lambdas/closures, exceptions, coroutines,
  `for`/`do-while`, default/named arguments, extension receivers: deferred by #61;
  reaching the binder they are refused with span diagnostics for the forms tested.
- A-03 (Roslyn compiler-performance publication) and A-09 (no-regression publication)
  completeness are **not** declared from this step; step-10/step-11 measurement evidence
  remains separate and is not re-verified here.
