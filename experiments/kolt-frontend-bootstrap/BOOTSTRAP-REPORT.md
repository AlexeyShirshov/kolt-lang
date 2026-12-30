# Bootstrap feasibility report — Kolt-written frontend component (#65)

| Field | Value |
|---|---|
| Issue | [#65 — Prototype a Kolt-written frontend bootstrapped by the existing JVM compiler](https://github.com/AlexeyShirshov/kolt-lang/issues/65) |
| Spike this report accompanies | `experiments/kolt-frontend-bootstrap/` at commit `e254bfa67deeefe790037ec4650029e316adb5b0` ("experiment(#65): S2 JVM-free Kolt frontend slice") |
| Base | `origin/release/0.2.0` @ `e6e300a94732ac79db68afe47cef9bb586877e14` |
| Review vehicle | Draft PR [#74](https://github.com/AlexeyShirshov/kolt-lang/pull/74) (base `release/0.2.0`, not ready) |
| Campaign | `issue-65-frontend-bootstrap`, step S3 (report + conditional leaf disposition) |
| Production contract | [ADR 0002](../../docs/kolt/adr/0002-dotnet-frontend.md) and the [frontend foundation contract](../../docs/kolt/frontend-foundation.md), unchanged by this report |

> **This is not self-hosting.** A Kolt-authored semantic component was compiled
> once by the existing JVM-based stage 0 and then executed without Java at
> stage 1 for a tiny documented subset. Neither fact — Kolt authorship or
> JVM-free execution of prebuilt artifacts — is self-hosting, a JVM-free source
> bootstrap, or evidence that the component can rebuild itself. Section 10
> records the one attempt to compile the component with the bootstrapped
> stage-1 frontend itself; it was rejected before any BIR was produced.

This report is the S3 candidate accompanying the accepted S1/S2 spike. It
makes no acceptance claim of its own: independent CHECK (including the
whole-goal CHECK over I65-01–I65-04 and D65-01–D65-04) and the full CI gate
had not run on this report when it was written.

## 1. Decision summary

**Recommendation: keep the production path defined by ADR 0002 — promote the
C#/.NET implementation (#59–#62) — and carry the Kolt spike forward as an
executable specification and differential fixture, not as the production
frontend.** Promoting the Kolt-authored component instead would require an
owner decision revising ADR 0002 decision 1 ("Build and own a C#/.NET
frontend …"), plus unevidenced stage-2 work (Section 9) before the component
could even rebuild its own smallest leaf. The spike proves that *semantic
rules can live behind the #49 parser boundary on .NET without Java at use
time*; it does not prove that authoring those rules in Kolt is the cheapest
way to reach the production subset, because every growth step still has to
change the C# parser facts and the C# transport host first (Sections 8, 11).

Concrete next actions, one per downstream issue, are in Section 12. In short:
#59 (parser/AST promotion) is the first liftable step after the owner reviews
this report; #60, #61 and #62 stay on hold behind their predecessors. All four
issues currently carry the same hold text — do not start production
implementation until #65 is complete, its evidence is reviewed, and the owner
has explicitly confirmed the frontend implementation language and any
necessary ADR 0002 revision — and closing #65 alone does not lift it.

## 2. Evidence basis and method

Every factual claim below traces to a persisted log, manifest or accepted
CHECK artefact under the campaign evidence root
`.pdca/issue-65-frontend-bootstrap/rv1/` (never committed; referenced by path
and hash so a reviewer can re-check without trusting this prose):

| Basis | Artefact |
|---|---|
| Original request (verbatim) | `rv1/original-request.txt` |
| Issue capture (`gh issue view 65` JSON) | `rv1/issue-65.json` |
| Criteria I65-01–I65-04, D65-01–D65-04 (verbatim) | `rv1/plan-entry-r1.md` |
| S1 accepted baseline/check | `rv1/attempts/a2/logs/02,04,05` (logs), `rv1/check-s1-r1-n2-accepted.md` |
| S2 accepted slice/check | `rv1/check-s2-r1-n2b-accepted.md`; run logs in `rv1/attempts/s2-a2/logs/` |
| S2 semantic-path probe (novel inputs) | `rv1/attempts/s2-evidence/logs/02-probe-run.log` |
| S2 traced JVM boundary (6 runs) | `rv1/attempts/s2-a2/logs/03-boundary-runs.log`, `04-boundary-summary.log`, `rv1/attempts/s2-a2/traces/` |
| S2 JSON-escaping regression (streamed red/green) | `rv1/attempts/s2-a2-stream/logs/00-stream-red.log`, `01-stream-green.log` |
| S3 leaf attempt (this step) | `rv1/attempts/s3/logs/00-leaf-attempt.log` |

Method note: S1 established stage-0 feasibility for a minimal fragment; S2
built the runnable slice and closed its defects (semantic-path evidence,
traced runtime boundary, Kolt-side JSON escaping, streamed regression logs).
This report *carries that basis forward without reopening it*, per the S3
plan; it adds only the report itself and the single leaf attempt in
Section 10. Observed results (Sections 3–8, 10) are separated from
projections (Sections 9, 11, 12) and from limits (Section 13).

## 3. Observed result: the stage-1 slice

The accepted S2 slice (commit `e254bfa6…`, 10 files under
`experiments/kolt-frontend-bootstrap/`) does the following, end to end and
without Java:

1. The existing #49 generated ANTLR parser (`experiments/csharp-frontend`)
   parses a representative Kolt program (`sample/Sample.kt`: primitives, Int
   locals, `a + b` in `add`, one function call, `println(total)`).
2. A transport-only C# host extracts syntactic facts (names, written types,
   literal values, expression shapes) plus one metadata fact — the stdlib
   `println` declaration identity resolved from the reference assembly — and
   forwards them to the Kolt-authored `SemanticComponent`
   (`semantic/SemanticComponent.kt`, package `S2Slice`). The #49 binder and
   `BirEmitter` are **not** invoked.
3. The Kolt component performs binding, type checking and BIR (module JSON)
   construction, including the S2 fix that JSON-escapes every dynamic string
   interpolated into BIR (`jsonEscape`, `SemanticComponent.kt:81-104`).
4. The **unchanged** backend (`bir2cir` → `ilemit`) lowers that BIR and emits
   a .NET executable that prints `42`.
5. Semantically invalid inputs on the same path are rejected by the Kolt
   component with a diagnostic and no BIR file (Section 4).

Ownership was probed, not assumed: an evidence-only probe fed *novel* inputs
(absent from every frozen sample — function `mul`, operator `*`, locals
`p/q/r`) through the #49 parser into the frozen stage-0 DLL; the Kolt
component accepted the novel `*` binOp/return/module BIR and alone rejected a
Boolean operand, an unresolved name and an Int/Boolean mismatch
(`attempts/s2-evidence/logs/02-probe-run.log`, `S2_PROBE_OK`, 15/15 PASS).
Host-source observation confirms the only Prototype calls on the frozen path
are `Frontend.Parse` and `StdlibIdentity.ResolvePrintlnDeclarationId`
(`attempts/s2-evidence/logs/06-host-source-grep.log`).

## 4. Observed test evidence

All runs below are from the accepted S2 attempt n=2 logs
(`rv1/attempts/s2-a2/logs/`); exit codes are the recorded process codes.

| Case | Command shape | Exit | Observed result |
|---|---|---|---|
| Stage-0 compile of the Kolt component | `bash scripts/kolt.sh …/SemanticComponent.kt -o S2Semantic -d <stage0-out> --exe` | 0 | `koltc finished: OK`; `emitted S2Semantic.dll` (`01-stage0-compile.log`) |
| Host build | `dotnet build host/Host.csproj -c Release --artifacts-path <evidence>/scratch/artifacts` | 0 | `S2Host.dll` built (`03-host-build.log`) |
| Stage-1 positive E2E | `run-stage1.sh`: host → BIR → `bir2cir` → `ilemit` → produced exe | 0 each | BIR 1510 bytes; `bir2cir: lowered 1 BIR file(s) (168 ref(s))`; produced exe stdout `42` (`04-stage1-e2e.log`, `06-run-stdout.txt`); `S2_E2E_OK expected=42 observed=42` |
| Negative: type mismatch `add(x, true)` | same host path | 1 | `ERROR: type mismatch: argument 2 of 'add' expects kotlin.Int but got kotlin.Boolean`; no BIR written (`05-stage1-negative.log`) |
| Negative: unresolved name `add(x, w)` | same host path | 1 | `ERROR: unresolved name 'w' in function 'main'`; no BIR written (`05-stage1-negative.log`) |
| Regression: quote+backslash basename | streamed red (old host) / green (new host) pair | host 0/0, checker 1/0 | RED: invalid JSON (`Expecting ',' delimiter: line 1 column 22`), checker rc=1. GREEN: valid JSON, `fileClass='Sample"Quote\\BackKt'` preserved through round-trip, checker rc=0 (`attempts/s2-a2-stream/logs/00,01`) |

The n=2 BIR for the ordinary sample is byte-identical to the round-0 BIR
(`cmp` clean, sha256 `5b1937d8…` in `11-hashes-versions.log`): the escaping
fix is an identity transformation for ordinary values and changes only the
previously broken dynamic-string cases.

## 5. Observed JVM boundary

**What required Java (stage 0).** Building the toolchain/stdlib and compiling
the Kolt component itself: `make toolchain stdlib` and
`bash scripts/kolt.sh …` run the JVM-based `koltc` (Kotlin embeddable compiler
2.4.21, visible in the stage-0 log warning path
`src/compiler/koltc/build/install/koltc/lib/kotlin-compiler-embeddable-2.4.21.jar`)
under Temurin JDK 25.0.5.1+2 (`JAVA_HOME=/home/alex/.local/share/jdk-25-dl`).
`java` is absent from the default PATH on this machine, so stage-0 Java
availability was enabled and recorded explicitly via `JAVA_HOME` + PATH
prepend (`attempts/a2/logs/05-hashes-versions.log`;
`attempts/s2-a2/logs/01-stage0-compile.log`).

**What ran without it (stage 1).** Every stage-1 execution — S2 host,
unchanged `bir2cir`, unchanged `ilemit`, produced executable, both negative
rejections, the regression pair, and the S3 leaf attempt — ran under
`env -i` with a controlled PATH (`/home/alex/.dotnet:/usr/bin:/bin`), no
`JAVA_HOME`, GC caps set *inside* the sanitized env
(`DOTNET_GCHeapHardLimit=0x80000000`, `DOTNET_gcServer=0`), an external
`timeout 600` (GNU coreutils 8.32), streamed `tee` logs and `PIPESTATUS[0]`
exit codes. The in-env controls printed `JAVA_ABSENT_OK`,
`JAVA_HOME_UNSET_OK`, `KOLTC_ABSENT_FROM_SANITIZED_PATH_OK`
(`attempts/s2-a2/logs/04-stage1-e2e.log:1-16`).

**Traced confirmation.** Six `strace -f` runs (strace 5.16;
`attempts/s2-a2/logs/00-existing-trace-search.log`) over the frozen artifacts
— host-positive, bir2cir, ilemit, produced-exe, and both host-negative cases —
show a single unique `execve` target, `/home/alex/.dotnet/dotnet`, with zero
`libjvm` opens and zero `java`/`koltc`/`kotlinc` execve matches in every trace
(`attempts/s2-a2/logs/04-boundary-summary.log`). The host traces also show
`S2Semantic.dll`, `Kolt.Frontend.Prototype.dll` and the ANTLR runtime being
opened before the BIR/rejection outcomes — i.e. the Kolt component and the #49
parser really execute on the JVM-free path, including on the rejection path.

**Limits of this boundary claim.** JVM-freedom here is an observed property
of these runs in this controlled environment, **not a sandbox proof**: it
depends on the sanitized PATH/env, on prebuilt input artifacts pinned by hash
(Section 7), and on trace coverage of the checked commands only. It does not
show that an arbitrary environment, a clean checkout, or a from-source
rebuild is Java-free — stage 0 above is exactly the part that is not.

## 6. Bootstrap commands actually used

Stage 0 (Java allowed and recorded), as run for S1/S2:

```sh
make toolchain stdlib   # JAVA_HOME=/home/alex/.local/share/jdk-25-dl
bash experiments/kolt-frontend-bootstrap/stage0-build.sh
#   └─ bash scripts/kolt.sh experiments/kolt-frontend-bootstrap/semantic/SemanticComponent.kt \
#        -o S2Semantic -d <stage0-out> --exe        # koltc -> bir2cir -> ilemit
#   └─ dotnet build host/Host.csproj -c Release --artifacts-path <evidence>/scratch/artifacts \
#        -p:S2SemanticDll=<stage0-out>/S2Semantic.dll
```

Stage 1 (no Java, no `koltc`; `run-stage1.sh`):

```sh
bash experiments/kolt-frontend-bootstrap/run-stage1.sh
# per case: timeout 600 env -i PATH=/home/alex/.dotnet:/usr/bin:/bin HOME=/home/alex \
#   DOTNET_ROOT=/home/alex/.dotnet DOTNET_GCHeapHardLimit=0x80000000 DOTNET_gcServer=0 \
#   /home/alex/.dotnet/dotnet <dll> <args…> 2>&1 | tee <log>
```

The S3 leaf attempt (Section 10) reuses the frozen n=2 host/DLLs under the
same sanitized shape; its exact command is recorded verbatim in
`rv1/attempts/s3/logs/00-leaf-attempt.log`.

## 7. Exact versions and artifact identities

From the S1/S2 manifests (`attempts/a2/logs/05-hashes-versions.log`,
`attempts/s2-a2/logs/11-hashes-versions.log`); toolchain/stdlib/backend
hashes are identical across the S1 and S2 manifests (reused unchanged):

| Item | Version / identity |
|---|---|
| Base commit | `origin/release/0.2.0` @ `e6e300a94732ac79db68afe47cef9bb586877e14` |
| Spike commit | `e254bfa67deeefe790037ec4650029e316adb5b0` |
| .NET SDK | `10.0.401` (`dotnet --version`); ref pack / runtime `10.0.12` (`Microsoft.NETCore.App.Ref/10.0.12/ref/net10.0`) |
| Java (stage 0 only) | Temurin `25.0.5.1+2` (`openjdk version "25.0.5.1"`) |
| koltc launcher | sha256 `1045036d7ed1a5eeb49229158f096323bf1dd7a0bcf43143d5aebb2ed567fcfc` (`src/compiler/koltc/.../bin/koltc`); Kotlin embeddable jar `2.4.21` per stage-0 log |
| `bir2cir.dll` | sha256 `72791e04c8bec51224acff24c37dd9191b9367674755dccf54e5d9bdfbab736a` |
| `ilemit.dll` | sha256 `ef18a98183e003998779329e4cda20fa7d434d62a4d0f53ceaf491b8312d970b` |
| Stdlib ref (`Kolt.Private.Stdlib.dll`) | sha256 `187ee09be12d8d8e0ec982fa10e10c37a4b9a54566c5ebdd8ab9d6ae00540276` |
| Stdlib runtime (`Kolt.Stdlib.dll`) | sha256 `37d3dfd261a154633c8c8ddbb517c04d4c67e796e154e4258fd6bf5eda3a72d9` |
| `SemanticComponent.kt` (final, n=2) | sha256 `09c9678b5d18cb61f66f7dbf63bcd91230a57e0ac97247a4286f597f96a0f60b` |
| `S2Semantic.dll` (stage-0 product, n=2) | sha256 `84253f2d14e8a4d9fea43200fb36fe42ee00292e2f2c98c71c18baf1da1d9fe5` |
| `S2Host.dll` (n=2) | sha256 `eae50b8837fec0939c78e01aafbec29833cb92900a58d2ab60598b92ae483184` |
| `Sample.bir.json` (1510 bytes) | sha256 `5b1937d8a44d76d3f84a31da156a3c184493babcdb0a568bcec768e17121d5bb` |
| `S2Sample.dll` (produced exe, n=2) | sha256 `84e1981f5d3e9e913c86e91c51b5e990a4a86da8cb31b38bb9392bd1f8e21f91` |
| `timeout` | GNU coreutils `8.32`; `strace` `5.16` |

## 8. Source/artifact dependency graph

Runtime data flow of the experiment (build-time edges marked `⇢`):

```text
experiments/kolt-frontend-bootstrap/semantic/SemanticComponent.kt   (Kolt source)
  ⇢ stage0-build.sh -> scripts/kolt.sh -> koltc (JVM) -> BIR -> bir2cir -> ilemit
      -> S2Semantic.dll                                                       (stage-0 product)
experiments/csharp-frontend/src/Kolt.Frontend.Prototype/             (#49 project: ANTLR
  generated parser + handwritten AST + StdlibIdentity; binder/BirEmitter NOT invoked)
      └─> host/Program.cs (C# transport: Frontend.Parse, fact extraction,
            post-order encoding, BIR file write; no semantic decisions)
              ├─ calls -> SemanticComponent (S2Semantic.dll, via CLR API)
              │             binding / type checking / BIR construction  [Kolt-owned]
              ├─ reads -> build/clr-stdlib/dll/Kolt.Private.Stdlib.dll
              │             (println declaration identity fact only)
              └─ writes -> Sample.bir.json
                              -> build/bir2cir-bin/bir2cir.dll (unchanged)
                              -> build/ilemit-bin/ilemit.dll (unchanged)
                                  + .NET ref pack 10.0.12 + stdlib ref/rt (prebuilt)
                              -> S2Sample.dll -> runs, prints 42
Evidence plane (not runtime inputs): stage0-build.sh / run-stage1.sh defaults,
run-boundary traces, regression red/green logs, hash manifests — all pinned
under .pdca/issue-65-frontend-bootstrap/rv1/attempts/.
```

Dependency facts a reviewer should hold onto:

- **No #59 dependency.** `host/Host.csproj` references only the #49 prototype
  project and the stage-0 `S2Semantic` DLL; no production-compiler project is
  referenced, and no tracked file outside `experiments/` was changed by the
  spike (diff vs base is exactly the 10 spike files).
- **Prebuilt inputs are load-bearing.** The backend tools, both stdlib
  assemblies, the #49 prototype and the .NET ref pack are *inputs* built
  earlier (stage 0 / `make toolchain stdlib`); stage 1 consumes them by path
  and hash. Nothing in stage 1 rebuilds the stdlib, the backend or the parser
  from source.
- **The interop API is strings.** Host↔component calls exchange
  `"kotlin.Int|{…BIR…}"` / `"ERROR: …"` strings (`SemanticComponent.kt`
  return conventions; `host/Program.cs:203-220`). It worked and was audited,
  but it is a spike-shaped boundary, not a typed compiler API.

**Demonstrated subset (observed boundary of the slice):** functions returning
Int/Boolean/Unit; Int/Boolean parameters; `val` locals with explicit or
inferred Int/Boolean type; `return` expressions; binary `+ - * /` over Int;
calls (arity ≤ 2) to previously declared functions (declare-before-use);
`println(<expr>)` / `println()`. Shapes outside the subset are diagnostics,
never silent fallbacks (`experiments/kolt-frontend-bootstrap/README.md`;
`SemanticComponent.kt:13-16`).

## 9. Remaining blockers and the smallest gap to stage 2

### 9.1 Bootstrap blockers (observed)

- Stage 0 still needs Java twice over: `make toolchain stdlib` builds the
  toolchain/stdlib, and `scripts/kolt.sh` (hence `koltc`) compiles the Kolt
  component. Rebuilding `S2Semantic.dll` from source is a JVM operation.
- Stage 1 is *use* of prebuilt DLLs, not a source bootstrap: there is no
  demonstrated JVM-free rebuild of the stdlib, backend, parser generator
  output, or the semantic component. A clean environment with only .NET and
  the spike sources cannot reproduce the slice (cf. #62's acceptance bar).

### 9.2 Language/construction blockers (observed, via the leaf attempt)

Section 10 attempted to compile `SemanticComponent.kt` itself with stage 1.
The #49 parser front door rejected it before Kolt semantics ran:
`top-level class/object/type alias is unsupported in spike subset; postfix
operation '.probeId' (member access/index/++/!!) is unsupported in spike
subset; call on a non-name expression is unsupported in spike subset`.
Behind that first rejection, code reading shows further constructs the
component needs that the subset/host do not have — these are *inferred from
source inspection*, not separately executed rejections: `String` types and
literals and string concatenation (`charOfType`/`probeId`, `SemanticComponent.kt:43-58`),
`if`/`while` control flow (`:84-108,118-120`), member calls such as
`substring`/`indexOf`/`contains` (`:85,111,139`), property access (`.length`,
`.code`), mutable-field assignment as statements, operators beyond
`+ - * /` (`==`, `!=`), calls with more than 2 arguments, and
constructor calls (`SemanticComponent().probeId()`, `:424`).

### 9.3 Stdlib/metadata blockers (observed)

- Exactly one external identity is resolved: the stdlib `println` declaration
  id, via `StdlibIdentity.ResolvePrintlnDeclarationId` from the reference
  assembly. There is no generalized target-aware import, no overload
  selection beyond the spike's own registry, no namespaces/generics/nullability
  handling, and no separate compilation of a library + consuming app.
- Own declaration ids use a spike convention (`kolt-spike-v1:<fileClass>.<name>/<arity>`,
  `SemanticComponent.kt:124-126`), not a production identity contract.
- The backend accepted the BIR, but with the known ref-reader collapse
  (`bir2cir: ref-reader collapse — dropping runtime stdlib twin Kolt.Stdlib…`,
  stage-0/stage-1 logs) — a prebuilt-artifact interaction the spike inherits,
  not something it exercises or fixes.

### 9.4 Interop/robustness blockers (observed + accepted limits)

- The C# host owns parsing, AST traversal/encoding, file IO and the
  println-identity extraction; the Kolt component owns the semantic verdicts.
  Growing the subset therefore always edits C# first (parser facts + host
  encoding), then Kolt rules, then proves BIR acceptance — the boundary is
  demonstrated, but it is not yet a production-shaped API (stringly-typed
  results, `ERROR:` prefix convention).
- Accepted CHECK limits that remain open: exhaustive JSON-escaping branches
  (Unicode/control round-trip and lone surrogates unverified beyond the
  tested quote/backslash/control-`<0x20` cases), downstream backend handling
  of unusual names, parser resource limits, and the audit-noted spike
  properties (unbounded whole-file source read, caller-chosen output-path
  overwrite, stale-DLL risk in a reused evidence dir, unquoted `$CIR_FILES`
  splitting). None of these is a production property; all are recorded so the
  owner does not mistake spike behavior for contract.

### 9.5 Smallest evidenced gap toward stage 2 (projection, grounded)

"Stage 2" here means: the bootstrapped frontend compiles the next increment
of Kolt-authored frontend code itself. The leaf attempt shows the *first*
missing increment is not in Kolt semantics but at the front door — the parser
subset rejects top-level classes, member access and calls on non-name
expressions before any rule can run. The smallest evidenced gap is therefore
**one construct added end-to-end** (parser AST fact → host transport → Kolt
verdict → BIR → unchanged backend) with a discriminating positive/negative
pair, chosen by the first pure leaf the owner wants stage 2 to compile —
for example the `String`-typed, `if`-using helper shape of `charOfType`
would need String literals/equality plus `if` first; a class-shaped leaf
would need class/member support first. Widening the subset wholesale, or
rewriting `SemanticComponent.kt` to fit today's subset, is not evidenced as
small and should not be the starting move. Until one such increment lands,
stage 2 has not begun — and no leaf success (had there been one) would have
constituted self-hosting.

## 10. Conditional leaf disposition (D65-04 / S3-02)

**Attempt performed (exactly one).** On 2026-12-13 the frozen bootstrapped
stage-1 frontend (n=2 `S2Host.dll` sha256 `eae50b88…` + stage-0
`S2Semantic.dll` sha256 `84253f2d…`, input `SemanticComponent.kt` sha256
`09c9678b…`) was asked, JVM-free under the Section 5 sanitized controls
(control-check rc=0: `JAVA_ABSENT_OK`, `JAVA_HOME_UNSET_OK`,
`KOLTC_ABSENT_FROM_SANITIZED_PATH_OK`), to compile the Kolt-authored semantic
component itself:

```text
timeout 600 env -i <sanitized> /home/alex/.dotnet/dotnet …/S2Host.dll \
  experiments/kolt-frontend-bootstrap/semantic/SemanticComponent.kt \
  .pdca/issue-65-frontend-bootstrap/rv1/attempts/s3/bir/SemanticComponent.bir.json \
  build/clr-stdlib/dll/Kolt.Private.Stdlib.dll
→ host rc=1
→ diagnostic: parser rejected 'SemanticComponent.kt': top-level
  class/object/type alias is unsupported in spike subset; postfix operation
  '.probeId' (member access/index/++/!!) is unsupported in spike subset;
  call on a non-name expression is unsupported in spike subset
→ BIR NOT WRITTEN
```

Full streamed log: `rv1/attempts/s3/logs/00-leaf-attempt.log` (harness
`rv1/attempts/s3/run-leaf.sh`; HEAD at attempt `e254bfa6…`, `dotnet` `10.0.401`).

**Disposition.** The minimal Kolt frontend part does **not** fit the accepted
subset without expanding the experiment, so per D65-04 the specific missing
constructs are the deliverable: observed at the parser — top-level
class/object/type alias, member-access postfix operations, calls on non-name
expressions; further required by the source (Section 9.2) — String
type/literals/concatenation, `if`/`while`, member calls and property access,
field assignment, equality operators (`==`/`!=`), >2-argument and constructor
calls. The subset was **not** expanded to force success, and no second leaf
was attempted. For calibration only: subset-fitting toy programs *have* been
compiled by this stage 1 (the S2 `Sample` E2E and the novel-`mul` probe in
Section 3) — but a toy Int function is not the frontend component, and
compiling one would not have been leaf self-compilation evidence. **This
attempt is not self-hosting, and even a success would not have been.**

## 11. Recommendation: promote the Kolt component, or extend the C# implementation?

| Dimension | Promote the Kolt-authored component | Extend the C# implementation (ADR 0002 path) |
|---|---|---|
| What the spike proves | Semantic rules (registry, scope, type checks, BIR construction, escaping) can be authored in Kolt, compiled once by stage 0, and executed JVM-free behind the #49 parser boundary; decisions demonstrably inside the Kolt DLL (novel-input probe) | Same boundary from the other side: #49 already has a C# parser + handwritten AST/binder/BirEmitter seam (not invoked by the spike) that ADR 0002 decision 1 and #59–#61 already plan to productionize |
| Cost to grow the subset | Every new construct needs parser facts + host transport changes in C# *anyway* (Section 9.4), plus Kolt-side rules over a stringly-typed API; the component cannot yet compile its own leaf (Section 10) | Same parser/host work, but rules land in the binder the production plan already scopes (#61), with Roslyn text/span/diagnostic APIs (#59) instead of hand-rolled strings |
| Bootstrap consequence | Rebuilding the frontend stays a JVM/stage-0 operation until stage 2 (Section 9.5) exists — unevidenced; conflicts with #62's ".NET-only consumer, no hidden Java fallback" bar | Frontend builds/tests .NET-only; Java remains only for the pinned, explicit parser-regeneration step #59 already describes — matching ADR 0002 consequences |
| Contract consequence | Requires revising ADR 0002 decision 1 and re-scoping #59–#62 (their titles/bodies assume the C# frontend) | No contract change: recommendation *is* ADR 0002 decisions 1–4; #65 becomes supporting evidence for the already-accepted direction |
| Risk if wrong | Two semantic implementations to keep in sync (spike Kolt rules vs production binder) during a long stage-2 climb | Spike rules must be ported as specification/fixtures; mitigated by using spike outputs (BIR `42`, both diagnostics, regression pair) as differential fixtures |

**Recommended incremental path** (each step gated by the next issue's own
acceptance, not by this report):

1. Owner reviews this report with the evidence index (Section 14) and
   explicitly confirms the production frontend language / any ADR 0002
   revision — the hold text in #59–#62 requires exactly this; #65 closing
   alone does not authorize implementation.
2. #59 first: promote parser/AST/diagnostics into a maintainable .NET
   component (Section 12). Treat the spike host's fact list as input, not as
   inherited subset: production support/diagnostics are defined by ADR 0002
   and the foundation contract, including rejecting ownership constructs
   explicitly rather than silently (the spike says nothing about ownership
   syntax).
3. #60: generalize declaration identity/import beyond the spike's single
   `println` lookup; retire the spike `kolt-spike-v1:` id convention.
4. #61: implement the production binder, porting the spike's *rules* (function
   registry, declare-before-use scoping for the spike subset, operator/argument/
   return/local type checks, BIR shapes, dynamic-string escaping) as
   executable specification, differentially verified against the JVM oracle
   for shared semantics; #46 parity gate unchanged.
5. #62: opt-in .NET-only SDK/CI path (Section 12).
6. Keep the Kolt spike under `experiments/` as a disposable research line. A
   future stage-2/self-hosting track (Section 9.5) is a *separate* owner
   decision with its own criteria; it must not silently become the production
   frontend, and #59–#62 must not depend on it.

## 12. Downstream implications for #59–#62

All four issues are OPEN and carry the identical implementation hold quoted in
Section 1 (verified via `gh issue view` at report authoring; milestone 0.2.0).
"Hold reason" below is therefore the same gate for each; what differs is the
concrete first action once the owner lifts it and what this spike does or does
not contribute.

- **#59 — Promote the generated parser, AST and diagnostics into the .NET
  frontend.** *Hold:* production implementation blocked until #65 evidence is
  reviewed and the owner confirms language/ADR; also depends on #58 per the
  issue. *Next action after lift:* productionize the pinned ANTLR grammar +
  generated C# parser, AST/span/diagnostic model and regeneration procedure as
  a .NET-only-buildable component, with positive/negative fixtures; decide
  the ownership-keyword collision explicitly. *Spike contribution:* proves
  parser-fact extraction + JVM-free stage-1 use, and warns that the spike
  parser's subset rejections (Section 10) must not be inherited silently as
  the production syntax definition.
- **#60 — Target-aware metadata import and stable declaration identity for
  the C# frontend.** *Hold:* same #65 gate, plus dependencies #58/#59.
  *Next action after lift:* generalize the single `println` identity lookup
  into exact-reference-universe import with overload/identity-collision
  tests and separate-compilation fixtures. *Spike contribution:* shows the
  one-lookup pattern works for `println` and nothing more — no separate
  compilation, overload, generic or nullable evidence exists in the spike;
  its `kolt-spike-v1:` ids are a placeholder to retire, not a contract.
- **#61 — First supported semantic and BIR pipeline for the .NET frontend.**
  *Hold:* same #65 gate, plus dependencies #58/#59/#60. *Next action after
  lift:* implement the ADR subset binder (primitives, conditions,
  loops/arrays per the foundation contract — none demonstrated by the spike
  beyond Int/Boolean locals, arithmetic and ≤2-arg calls), porting spike
  rules/fixtures (BIR for `42`, both diagnostics, escaping regression) as
  differential tests against the JVM oracle; keep #46 ratios ≤ 1.00 on the
  existing production path. *Spike contribution:* a backend-accepted BIR
  emitter for the tiny subset and proof that semantic decisions can sit
  behind the parser boundary JVM-free — the *rules* transfer, the Kolt
  implementation need not.
- **#62 — Opt-in .NET-only frontend path in SDK and CI.** *Hold:* same #65
  gate, plus dependencies #58–#61. *Next action after lift:* integrate the
  production frontend behind explicit selection in the existing packages,
  restore from exact-version prebuilt stdlib artifacts, and add a required CI
  lane that *proves* Java is unavailable (not merely `JAVA_HOME` unset) with
  packaged end-to-end tests. *Spike contribution:* proves .NET-only *execution*
  of hash-pinned prebuilt artifacts in a sanitized env; it does not prove the
  #62 bar — clean consumer restore/build with no checkout or local `build/`
  cache — because the spike scripts assume exactly those prebuilt artifacts.

## 13. Observed vs projected, and limits

| Observed (executed, logged/hashed) | Projected / not observed (labelled as such above) |
|---|---|
| Stage 0 compiles the Kolt component to a real .NET assembly (rc=0) | JVM-free rebuild of toolchain/stdlib/component from source |
| Stage 1: #49 parser → Kolt binding/type-check/BIR → unchanged backend → exe prints `42` (rc=0) | Broader language subset (classes, String, control flow, loops, arrays, generics, exceptions…) compiling or being rejected with production diagnostics |
| Both semantic negatives rejected rc=1 with diagnostics, no BIR; escaping regression red→green (streamed) | Exhaustive escaping/Unicode/lone-surrogate correctness; parser resource limits; unusual-name handling below the backend |
| Six traced runs: only `dotnet` execve, zero JVM/koltc matches (Section 5 limits apply) | Sandbox/provenance/secrets guarantees; clean-machine or clean-checkout reproducibility |
| Leaf attempt: parser rejects the component itself, rc=1, no BIR (Section 10) | Any stage-2 increment (Section 9.5) — first construct, cost and payoff are unmeasured |
| Prebuilt backend/stdlib artifacts accepted unchanged (hash-identical manifests) | #59–#62 production acceptance, packaged SDK path, full CI gate on a final head, #46 parity on the new path |

**Uncertainty.** Confidence is high for the checked inputs and commands
(hashes pin inputs to outputs across S1/S2). Confidence is low or absent for
everything in the right column; in particular, the spike says nothing about
performance/allocation parity (#46 untouched), ownership/linear semantics
(0.3.0, per ADR 0002 — the spike does not implement or reject ownership
constructs as a language matter), or production suitability of any spike
code. Environment-specific facts (Temurin location, `~/.dotnet` ref pack,
absent `java` on PATH) are recorded so they are not mistaken for portable
guarantees.

## 14. Evidence index

| Claim area | Pointer |
|---|---|
| Stage-0 compile + versions | `rv1/attempts/s2-a2/logs/01-stage0-compile.log`, `02-stage0-driver.log`; `rv1/attempts/a2/logs/02-stage0-kolt-sh.log`, `05-hashes-versions.log` |
| Stage-1 E2E `42` | `rv1/attempts/s2-a2/logs/04-stage1-e2e.log`, `06-run-stdout.txt`, `04-stage1-e2e.log` BIR hash in `11-hashes-versions.log` |
| Negatives (no BIR) | `rv1/attempts/s2-a2/logs/05-stage1-negative.log` |
| JVM boundary traces | `rv1/attempts/s2-a2/logs/00-existing-trace-search.log`, `03-boundary-runs.log`, `04-boundary-summary.log`, `traces/` (6 files) |
| Semantic ownership (novel inputs) | `rv1/attempts/s2-evidence/logs/02-probe-run.log`, `06-host-source-grep.log`; `rv1/attempts/s2-evidence/reports/scout-source-observation.md` |
| Escaping regression | `rv1/attempts/s2-a2/logs/00-regression-red.log`, `01-regression-green.log`; streamed re-run `rv1/attempts/s2-a2-stream/logs/00-stream-red.log`, `01-stream-green.log` |
| Leaf attempt | `rv1/attempts/s3/logs/00-leaf-attempt.log`, harness `rv1/attempts/s3/run-leaf.sh` |
| Accepted criteria basis | `rv1/check-s1-r1-n2-accepted.md`, `rv1/check-s2-r1-n2b-accepted.md` |
| Spike sources | `experiments/kolt-frontend-bootstrap/` (10 files at `e254bfa6…`; hashes in `rv1/attempts/s2-a2/logs/11-hashes-versions.log`) |

## Appendix A. Criteria coverage map

| Criterion | Where addressed | Nature |
|---|---|---|
| I65-03 — JVM boundary, remaining blockers, recommendation; no self-hosting claim from Kolt/.NET alone | Sections 1, 5, 9, 11; non-self-hosting statements in the header box and Section 10 | Report claim, grounded in Sections 3–8 evidence |
| D65-03 — JVM stage-0 vs stage-1 behavior, bootstrap commands, exact versions, test results, dependency graph, smallest stage-2 barrier, Kolt-vs-C# comparison, concrete #59–#62 consequences | Sections 3–9 (commands §6, versions §7, graph §8, barrier §9.5), comparison §11, downstream §12 | Report claim, grounded in Sections 3–8 evidence |
| D65-04 — conditional leaf: attempt outcome or specific missing construct; leaf success ≠ self-hosting | Section 10 (attempt rc=1, observed missing constructs, further source-required constructs in §9.2) | Executed attempt (2026-12-13, sanitized JVM-free) |
| S3-01 — observed vs projected separation; decision-concrete recommendation and downstream implications; no self-hosting treatment | Sections 1, 11, 12, 13 | Report structure claim |
| S3-02 — leaf disposition records actual attempt/outcome or concrete reason; no undocumented skip, no self-hosting claim | Section 10 | Executed attempt (above) |

## Appendix B. What this report does not decide

It does not accept or reject #65 as a whole, lift any #59–#62 hold, revise
ADR 0002, change production compiler ownership, mark PR #74 ready, or
authorize merge. Delivery remains gated exactly as the campaign plan states:
whole-goal CHECK PASS, then every required full-gate CI lane green on the
final head, then ready + squash-merge into `release/0.2.0` only — never to
`main` — followed by an evidence comment on #65.
