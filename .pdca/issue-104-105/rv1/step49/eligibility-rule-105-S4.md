# Step 49 — eligibility rule 105-S4 (isolated synchronous Kolt prototype)

This is the one minimal documented compiler-applied eligibility rule,
unchanged from Step 48 and inherited by this step. It is **not** a general
automatic partitioner: the isolated compiler in
`compiler/kolt_missing_native.py` applies exactly the rules below to
actual `.kolt` inputs and emits per-function decisions in the capability
report and LLVM IR comments. Region marking alone never authorizes
anything: every operation is classified by kind, type and call boundary,
and an operation without an applicable adapter is rejected at the
eligibility boundary before any IR or generated managed source is
written, so no executable native path bypasses the rule. Step 49 adds
only runtime refusal handling inside the generated adapter route
(missing callback detected before the call; called-callback fault
containment preserved) — it does not change R1–R4.

## R1 — Types in a native region

Only `Int` parameters, `Int` locals and an `Int` result (i32) are
native-eligible. Any other parameter or return type (`String`,
`Task<Int>`, any managed/object or generic type) is rejected:
`ELIGIBILITY_REJECT operation=<type> reason=non-Int-type-not-native-eligible`.

## R2 — Operations that execute natively (decision NATIVE)

In an `@native` function the following execute in generated LLVM IR:

- `val` locals and a final `return`;
- i32 literals, parameter/local references, parentheses, unary `-`;
- `+`, `-`, `*` over Int expressions;
- calls to other `@native` functions defined in the same Kolt program
  (acyclic call graph, arity checked).

These are labelled `NATIVE` in the capability report. Nothing else is
native-eligible: no `await`/`suspend`, no control flow, no
allocation/GC-object access, no string/IO, no exceptions, no
`lend`/`lend mutable` in this synchronous prototype.

## R3 — Managed operations: allowed only as an explicit ADAPTER_ROUTE

A managed call from a native region is **not** native-eligible. It is
allowed only through the single explicitly authorized adapter bound to
the exact CLR declaration `InteropProbe.SyncProbe.Adjust(int): int`
(public static, 0 generic parameters, 1 parameter, signature blob
`00010808`), verified against a metadata descriptor produced by the
inspector from the actual `InteropProbe.dll`. The bound call shape is
exactly one whole `val x = SyncProbe.Adjust(<Int expr>)` statement in an
`@native` body; it is lowered to the generated transition stub
`@kolt_mixed_adjust_transition`, reached through the generated setter
`@kolt_mixed_set_adjust_callback` and the generated
`MissingGenerated.CallbackAdapter` registered by the host. The
capability report and IR label this route `ADAPTER_ROUTE` (with the
bound declaration) — the operation itself is never presented as
native-eligible. The native continuation after the stub consumes the
returned Int. A missing/tampered descriptor rejects the bound call
before emission (`metadata` rejection, no output).

Any other managed member call from a native region — including a real
CLR declaration such as `SyncProbe.Triple(int): int` that exists in the
fixture but has **no** authorized adapter — is rejected at the
eligibility boundary even though the function is marked `@native`:
`ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter boundDeclaration=InteropProbe.SyncProbe.Adjust(int):int`.
An adapter call nested in a return/expression instead of the whole-`val`
shape is likewise rejected (`reason=adapter-route-shape-not-whole-val`).
A qualified call without the exact `import InteropProbe.SyncProbe` is
rejected (`reason=missing-exact-import`). Parser acceptance of the
qualified-call syntax is deliberate: the variant reaches the eligibility
check, so a parser failure never substitutes for it, and on rejection
nothing is written (no IR, no capability report, no generated managed
source), hence no native path exists for the rejected region.

## R4 — Call boundaries between regions

- native → native: direct call (R2).
- native → managed: only the R3 adapter route; a native call to an
  `@managed` function is rejected.
- managed → native: an `@managed` function is exactly one whole-return
  forwarding call to an `@native` function (its own parameters in
  order), generated as ordinary Cdecl P/Invoke. Locals, arithmetic and
  direct managed/adapter calls inside `@managed` are rejected at the
  eligibility boundary (`reason=managed-region-adapter-call-forbidden`
  for adapter calls in `@managed`).
- Every function must declare `@native` or `@managed`; an unannotated
  function is rejected (`ELIGIBILITY_REJECT operation=function-region
  reason=missing-or-unknown-region-marking`).

## Applied inputs (factual evidence)

- `samples/mixedsync.kolt` — the original Step 40 sample (byte-identical):
  decision NATIVE for `kernel` arithmetic plus one ADAPTER_ROUTE call.
  This eligible sample is the Step 49 input: it compiles with the
  explicit adapter and is executed in registered (success and
  controlled-fault) and missing-callback modes.
- `samples/rejected-triple.kolt` — `@native` region using
  `SyncProbe.Triple(seed)` (a real fixture declaration with no adapter):
  rejected at the eligibility boundary, exit 1, no outputs.
- Further probes (String type, unannotated, adapter call in `@managed`,
  adapter call nested in `return`, unknown callee, await, missing/
  tampered descriptor) are recorded in `logs/unsupported-summary.log`.
  (The Step 48 semantic variant is preserved in Step 48; Step 49 does
  not re-execute it — its scope is the executed missing-callback path
  on the original eligible sample.)

## Non-claims

No containment generalization from Step 47 to other exceptions, no
whole-`Int` sentinel non-collision proof, no ordinary-caller
acquire-denied claim, no static ownership, no concurrent ABA, no
cleanup under forced GC, and no general automatic partitioner.
Step 49 executes the missing-callback refusal on the exercised sample
only. #105 remains open.
