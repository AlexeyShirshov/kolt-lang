# FIR ownership checker — feasibility spike (#48)

Disposable experiment. Question: can a useful ownership/borrow checker be built
as a Kotlin-compiler FIR extension (`FirAdditionalCheckersExtension`) inside the
existing JVM frontend, reusing its resolved symbols and annotation metadata,
without grammar changes or a new frontend?

This directory's code (`koltc/pipeline/ClrOwnershipSpike.kt`, registered in both
frontend pipeline phases next to `ClrAttributeArguments`) is **not** a production
feature. Nothing outside the `kolt.spike` annotation namespace activates it, and
no language or ABI guarantee follows from it. It exists to be judged and either
promoted into a real design (with an ADR) or deleted. Compare the paired spike
#49 (`experiments/csharp-frontend/README.md`), which tested owning the grammar
and semantic frontend on .NET instead; #48 tests the opposite end — how far the
hosted Kotlin FIR analysis API carries an ownership discipline today.

## Marker API

Defined by each program that uses the spike (package `kolt.spike`):

```kotlin
@Target(VALUE_PARAMETER, LOCAL_VARIABLE, FUNCTION)
@Retention(BINARY)
annotation class Owned

@Target(VALUE_PARAMETER, LOCAL_VARIABLE)
@Retention(BINARY)
annotation class Borrowed

@Target(VALUE_PARAMETER)
@Retention(BINARY)
annotation class Consume
```

Checker ClassIds: `kolt.spike.Owned` / `.Borrowed` / `.Consume`. Activation is
annotation-driven only (no compiler flag): a function is analyzed only if it is
annotated `@Owned`, has an annotated parameter, or declares an annotated local.
All diagnostics are `FirErrors.UNSUPPORTED` with the prefix `ownership spike: `.

## Semantic rules (intraprocedural state machine)

Tracked by resolved variable symbol (never by name). Each tracked symbol carries a
*set of possible states* (subset of `Owned`, `Borrowed`, `Moved`, `Consumed`): a branch
join unions the branch sets, so a value discharged on only one path is
`{Owned, Moved}`/`{Owned, Consumed}` (possible obligation plus possible terminal), and a
value discharged differently on every path is `{Moved, Consumed}` (the old merged
terminal, "discharged"). Kinds: owned-obligation and borrowed. A borrowed alias also
records its *origin*: the ultimate owner symbol it borrows from (borrow-of-borrow resolves
transitively; a `@Borrowed` parameter's origin is itself).

| Situation | Rule |
|---|---|
| Param `@Owned`/`@Consume` | starts `Owned` (obligation) |
| Param `@Borrowed` | starts `Borrowed` |
| `@Owned` local with initializer | acquisition (`Owned`); exact ref to an `Owned` source moves it (source → `Moved`); exact ref to a `Borrowed` source is an error (borrow upgraded to owned); other expressions are analyzed for nested reads first |
| `@Owned` local without initializer | error `owned requires initializer` |
| `@Borrowed` local | initializer must be an exact tracked ref → `Borrowed` alias; otherwise error `borrowed variable … requires a tracked source` |
| Plain local initialized with exact tracked ref | error: untracked alias escape |
| `@Consume` on a local | error unsupported |
| Borrow-read contexts (receiver, operand, condition, `@Borrowed` argument, non-exact return component) | owned-kind requires exactly `{Owned}`, borrowed-kind exactly `{Borrowed}`; terminal-only set → definite use-after-move/use-after-consume; set containing `Owned` plus a terminal (or `Owned`+`Borrowed`) → `may have been moved or consumed on another branch` (one diagnostic per symbol; the obligation is *not* dropped, so scope exit still reports possible missing consumption) |
| Borrow read of an alias | defense in depth: also errors (naming the alias, definite or may-have form) when the origin owner's set contains/may contain a terminal state |
| Call arg (exact ref) to `@Owned` param | source must be exactly `{Owned}` → `{Moved}`; mixed set → may-have diagnostic, collapses to `{Moved}`; borrowed source → error |
| Call arg (exact ref) to `@Consume` param | source must be exactly `{Owned}` → `{Consumed}`; mixed set → may-have diagnostic, collapses to `{Consumed}`; borrowed source → error |
| Move / consume / reassign of an owned symbol | rejected while a borrowed alias with that owner as origin is *live* (its last reference in the function is after the site, per a per-function pre-pass over reference offsets; an offset-less reference keeps the alias live until scope exit) → `cannot move/consume '<owner>' while borrow '<alias>' is live`, `cannot assign to '<owner>' while borrow '<alias>' is live` at the site; the transition still applies and later reads of the already-reported alias do not cascade. Borrowing, reading, then consuming after the alias's last use stays accepted |
| Call arg (exact ref) to unannotated param | error `escapes into unchecked call '<callee>'` (constructors included); operator-origin calls (`FirFunctionCallOrigin.Operator`) are trusted borrow-reads instead |
| Receiver | borrow-read by default; an `@Owned`/`@Consume` receiver parameter applies move/consume semantics |
| Return of exact ref | allowed only from an `@Owned`-annotated function (transfer out, state → `Moved`); borrowed source or missing annotation → escape-via-return error |
| Assignment to tracked `@Owned` var | set contains `Owned` → overwrite-without-consumption error (or the live-borrow diagnostic above when a borrow is live); terminal-only → re-acquisition (RHS analyzed first; exact `{Owned}` RHS moves, mixed RHS → may-have) |
| Assignment to tracked `@Borrowed` var | RHS must be an exact tracked ref (alias assign); state stays `Borrowed` |
| Assignment of exact tracked ref to anything else (property, field, plain var) | error escape via store |
| Block exit / function end | any `Owned`-kind symbol whose set still contains `Owned` (possible outstanding obligation) → `owned variable … is not consumed` at its declaration source |
| `if`/`when` | branches analyzed from cloned state; join = union of branch possible-state sets (both-branches-discharge joins clean and later access is definite use-after-*); branch-declared vars are checked at branch-block exit |
| Loops, `try` | if the subtree references a tracked symbol or declares a tracked local → one `unsupported in loop` / `unsupported in try` error and the body is skipped; otherwise skipped silently |
| Lambda / anonymous function / local function / anonymous object | any reference to a tracked symbol → capture error (once per variable per capturing body); body not analyzed with outer state. Nested named functions and lambdas declaring their own tracked locals get their own checker invocation |
| Compound assignment (`+=`, …) / `++`/`--` on tracked | error unsupported |
| Tracked var of type-parameter type | error unsupported |
| `suspend` function containing tracked entities | error at the function; body not analyzed |
| `@Owned`/`@Borrowed`/`@Consume` on a class-member property | error `only locals and parameters supported` (separate property checker) |

Expression-bodied functions are handled by the same return rules (FIR wraps them
in a block containing a `FirReturnExpression`). After an error on a symbol the
state stays conservative (terminal stays terminal; escaped `Owned` values are
marked `Moved`) so one mistake does not cascade into missing-consumption noise.
A may-have diagnostic is reported once per symbol; a later move/consume attempt
on that symbol collapses its set to the attempted terminal state instead of
reporting again. All other violations in a function are reported.

New diagnostics (follow-up fixes below): `variable '<x>' may have been moved or
consumed on another branch`; `cannot move '<x>' while borrow '<y>' is live`;
`cannot consume '<x>' while borrow '<y>' is live`;
`cannot assign to '<x>' while borrow '<y>' is live`.

## Implementation notes (FIR API findings, kotlin-compiler-embeddable 2.4.21)

- `FirAdditionalCheckersExtension` exposes both `declarationCheckers` and
  `expressionCheckers`. The spike uses **declaration checkers**:
  `namedFunctionCheckers` + `anonymousFunctionCheckers` (deliberately not the
  umbrella `functionCheckers`, which would also fire for constructors) and
  `propertyCheckers` for the member-property rejection. Each checker creates a
  fresh analyzer that walks the resolved `FirFunction.body` (`FirBlock`) directly,
  reusing `FirResolvedArgumentList.mapping` for argument→parameter roles exactly
  like `ClrAttributeArguments`.
- A plain variable read is a `FirPropertyAccessExpression` with all receivers
  null whose `FirResolvedNamedReference.resolvedSymbol` is a `FirVariableSymbol`;
  tracking keys on that symbol.
- `if` is a `FirWhenExpression`; its else branch condition is the impl-only
  `FirElseIfTrueCondition` (there is no public type for it), which the merge logic
  must special-case.
- `hasAnnotation(ClassId, session)` on declarations (including deserialized
  parameters) is sufficient for cross-module parameter roles: with
  `@Retention(BINARY)` the annotations survive into metadata, so a callee's
  `@Owned`/`@Consume`/`@Borrowed` parameters are honored from other modules.
  What does **not** transfer is any obligation on the callee side — each function
  body is checked only in the module that compiles it, and bodies in KLIBs are
  never re-checked at call sites beyond the parameter annotations.
- Diagnostic reporting in the analyzer goes through a `(source, message) -> Unit`
  lambda created inside the checker's context receivers, because
  `DiagnosticReporter.reportOn` with a message argument requires a
  `DiagnosticContext` context receiver.

## Supported subset / limitations

- Intraprocedural only. No interprocedural obligations beyond parameter
  annotations; return-value ownership is only the `@Owned`-function transfer rule.
- Loops and `try` bodies that touch tracked values are rejected outright
  (exceptional paths are not modeled — a consume that might be skipped by an
  exception is neither credited nor blamed beyond the reject).
- Closures: capturing a tracked variable in a lambda/local function/anonymous
  object is an error. Lambdas that declare and discharge their own tracked
  locals are checked as independent functions.
- `suspend` functions with tracked entities are rejected; coroutines, threads
  and other concurrency are out of scope (no escape analysis across suspension
  points).
- Generics: a tracked variable whose resolved type is a type parameter is
  rejected.
- Operators are trusted: arguments of operator-origin calls are borrow-reads
  and never escape-checked. `when` subjects, elvis and short-circuit boolean
  operands are analyzed unconditionally (branch precision is approximated);
  unknown expression kinds fall through without analysis.
- Constructors are not analyzed as functions (their parameters become
  properties); property accessor bodies are not analyzed; aliasing through
  containers, fields, `when` subjects or smart-cast wrappers beyond the handled
  unwraps is not modeled.
- Borrow liveness is intra-function and offset-based: the pre-pass records
  property-access references outside nested functions/lambdas (a capture is
  already an error of its own). References without usable offsets are treated
  conservatively as live until scope exit. Aliases key on the owner *symbol*,
  not a value version: after a (rejected or post-last-use) re-acquisition the
  symbol again reads as `Owned`, so the defense-in-depth origin check cannot
  distinguish the old value from the new one — the live-borrow check at the
  reassign/move/consume site is what covers that shape. Aliases escaping into
  containers, stores, returns or unchecked calls remain rejected by the escape
  rules above, and are not widened here.
- Separate compilation: see above — parameter-role annotations transfer via
  metadata, body-level obligations do not.

## How to run

Fast loop (no lane rebuild; needs the frontend stdlib KLIB and `JAVA_HOME` set
to a JDK 25 home — this worktree used `/tmp/opencode/issue48/jdk-25.0.5.1+2`):

```sh
export JAVA_HOME=/path/to/jdk-25
./gradlew :koltc:installDist --console=plain
src/compiler/koltc/build/install/koltc/bin/koltc <case.kt> -no-stdlib \
  -classpath <repo-root>/build/clr-stdlib-frontend-klib/kolt-stdlib-clr-frontend.klib \
  -d /tmp/outbir
```

(`<repo-root>/build/…` needs the prebuilt stdlib artifacts — `make toolchain stdlib`
in this checkout; during this spike the primary checkout's artifacts were reused
read-only for the fast loop.)

Negative lane (each `tests/compile-fail/OwnershipSpike*.kt` + `.expected`):

```sh
bash tests/compile-fail/run.sh
```

Positive end-to-end lane (`tests/special/fir-ownership-spike/valid.kt` +
`run.sh`, also wired into `make dll2klib-e2e`): compiles a correct program
through koltc → bir2cir → ilemit, runs it, and asserts exact stdout.

## Results (observed during this spike)

Fast-loop results verbatim (one diagnostic per case, exit non-zero, expected
substring present):

- `OwnershipSpikeUseAfterMove.kt` → `ownership spike: variable 'r' used after move`
- `OwnershipSpikeUseAfterConsume.kt` → `ownership spike: variable 'r' used after consume`
- `OwnershipSpikeDoubleConsume.kt` → `ownership spike: variable 'r' used after consume`
- `OwnershipSpikeMissingConsumption.kt` → `ownership spike: owned variable 'r' is not consumed`
- `OwnershipSpikeBorrowEscapeReturn.kt` → `ownership spike: borrowed variable 'r' escapes via return`
- `OwnershipSpikeBorrowEscapeStore.kt` → `ownership spike: borrowed variable 'r' escapes via store`
- `OwnershipSpikeForeignCallEscape.kt` → `ownership spike: variable 'r' escapes into unchecked call 'plain'`
- `OwnershipSpikeConditionalMissing.kt` → `ownership spike: owned variable 'r' is not consumed`

Lane results (this worktree, JAVA_HOME=/tmp/opencode/issue48/jdk-25.0.5.1+2):

- `./gradlew :koltc:installDist` — BUILD SUCCESSFUL.
- `./gradlew :koltc:test` — BUILD SUCCESSFUL (unit tests green).
- `bash tests/special/fir-ownership-spike/run.sh` — exit 0,
  `run.sh: PASS fir ownership spike (checker accepts valid ownership program; exact stdout verified)`;
  program output `ownership-spike total=52 label=res-1`.
- Plain program without spike annotations — `koltc finished: OK` (exit 0).
- `bash tests/compile-fail/run.sh` — exit 0, `compile-fail: GREEN (133 case(s))`,
  including all 8 `OwnershipSpike*` cases (`PASS … (exit 1, diagnostic as documented)`).

## Follow-up: mixed-join and borrow-lifetime fixes (issue #48)

Two soundness gaps in the checker above were fixed: the single-state merge let a
value discharged on one branch be used/consumed after the join, and borrowed
aliases had no origin/lifetime, so a borrow could be read after its owner was
consumed/moved/reassigned. The model is now possible-state sets with union joins
plus borrow origin + last-use liveness (see the semantic-rules table). Post-fix
fast-loop results for the six new negative cases (one diagnostic each, exit 1):

- `OwnershipSpikeMixedJoinConsumeAfter.kt` → `ownership spike: variable 'r' may have been moved or consumed on another branch`
- `OwnershipSpikeMixedJoinReadAfter.kt` → `ownership spike: variable 'r' may have been moved or consumed on another branch`
- `OwnershipSpikeBorrowAfterConsume.kt` → `ownership spike: cannot consume 'r' while borrow 'b' is live`
- `OwnershipSpikeBorrowAfterMove.kt` → `ownership spike: cannot move 'r' while borrow 'b' is live`
- `OwnershipSpikeBorrowOfBorrow.kt` → `ownership spike: cannot consume 'r' while borrow 'c' is live` (transitive origin: `c` borrows through `b`)
- `OwnershipSpikeOwnerReassignWhileBorrowed.kt` → `ownership spike: cannot assign to 'r' while borrow 'b' is live`

Pre-fix reproduction (cases written first, unmodified checker, fast loop;
verbatim outcome):

| Case | Pre-fix outcome |
|---|---|
| `OwnershipSpikeMixedJoinConsumeAfter` | ACCEPTED — exit 0, `koltc finished: OK` (double-consume on the `flag` path) |
| `OwnershipSpikeMixedJoinReadAfter` | ACCEPTED — exit 0, `koltc finished: OK` (read + consume after a branch-local move) |
| `OwnershipSpikeBorrowAfterConsume` | ACCEPTED — exit 0, `koltc finished: OK` (borrow read after owner consumption) |
| `OwnershipSpikeBorrowAfterMove` | ACCEPTED — exit 0, `koltc finished: OK` (borrow read after owner move) |
| `OwnershipSpikeBorrowOfBorrow` | ACCEPTED — exit 0, `koltc finished: OK` |
| `OwnershipSpikeOwnerReassignWhileBorrowed` | REJECTED already — exit 1, `ownership spike: owned variable 'r' overwritten without consumption` (the pre-existing overwrite rule caught this exact shape; finding partially disproved for it. Post-fix the live-borrow diagnostic above takes precedence at the same site) |

Notes on the follow-up: `OwnershipSpikeBorrowOfBorrow` reads `c` after the
consume so that `c` is live at the consume site under the last-use rule (a
never-read alias is dead and does not block consumption); the
cascade-suppression keeps it to the one diagnostic at the consume site.
`OwnershipSpikeConditionalMissing` (pre-existing) now additionally emits the
may-have diagnostic at its post-join read; its documented
`owned variable 'r' is not consumed` message is unchanged and the compile-fail
lane (substring-based) stays green. Valid additions: both-branches discharge
(move on one branch, consume on the other, no post-join access) and
borrow-then-consume after the borrow's last use; `valid.kt` stdout is unchanged.
Post-fix lanes in this worktree (JAVA_HOME=/tmp/opencode/issue48/jdk-25.0.5.1+2):
`./gradlew :koltc:installDist` and `./gradlew :koltc:test` BUILD SUCCESSFUL;
`bash tests/special/fir-ownership-spike/run.sh` — `run.sh: PASS fir ownership spike`;
`bash tests/compile-fail/run.sh` — `compile-fail: GREEN (139 case(s))` (133 + 6 new).
The recommendation below is unchanged: the evidence still supports FIR extensions
for further ownership experiments.

## Recommendation

Retain FIR extensions for further ownership experiments. Evidence from this
spike: the hosted FIR checker API (declaration checkers + resolved bodies +
argument mappings + metadata annotations) is sufficient to implement a precise
intraprocedural ownership discipline with symbol-identity tracking, branch
merging and cross-module parameter roles — with no grammar work, no new
frontend, and activation confined to an annotation namespace so the stdlib and
arbitrary user code are unaffected. The paired #49 spike showed a JVM-free
frontend is feasible but must rebuild parsing/binding/resolution from scratch;
for ownership semantics specifically, the FIR route reuses all of that machinery
for free. The main costs found here are at the edges FIR does not model for us:
control-flow joining beyond structured branches (loops/exceptions rejected),
closure capture, suspend/concurrency, and interprocedural obligations past
parameter annotations. If ownership becomes a language feature, the natural
next step is promotion of this checker into the product frontend behind its
marker namespace with an ADR — not a replacement frontend. Until then this
spike stays disposable: delete `ClrOwnershipSpike.kt`, its two registrar lines,
and the test/lane files to remove it entirely.
