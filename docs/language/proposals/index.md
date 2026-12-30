# Proposals

[Kolt language extensions](../index.md) · [Русский](../ru/proposals/index.md)

Working design. These records do not establish compiler support.

## P001. Ownership transfer

A call such as `process(a)` hides whether the caller may reuse `a`. Mark the transfer at both ends with `process(give a)` and an `owned` parameter. An implicit move would require inspecting the signature at every call.

**Open question** — How should overload resolution handle candidates with different ownership contracts?

[Design decisions](../decisions/index.md) · [§ 1. Ownership transfer](../standard/ownership.md)

## P002. Borrowing and lifetimes

A checksum needs read access while an in-place sort needs exclusive access. A single unrestricted loan would admit writes while readers remain active. Distinguish `lend` from `lend mutable`.

**Open question** — How should a returned loan identify its source when several parameters could supply it?

[Design decisions](../decisions/index.md) · [§ 2. Borrowing and lifetimes](../standard/borrowing.md)

## P003. Linear types and obligations

An owner can leave a transaction unfinished. Requiring every owned value to be consumed would impose the same protocol on ordinary buffers. Mark the class or interface that defines the protocol. Marking implementations individually would let a new implementation silently omit the obligation.

**Open question** — How should a failed commit report who must complete the transaction?

[Design decisions](../decisions/index.md) · [§ 3. Linear types and obligations](../standard/linear.md)

## P004. Deferred execution

Repeating cleanup before every return makes early exits easy to miss. Register cleanup immediately after acquisition.

**Open question** — What happens if cleanup itself fails?

[Design decisions D004](../decisions/index.md) · [§ 4. Deferred execution](../standard/defer.md)

## P005. Result and error propagation

Manual branching on every `Result` obscures the successful path. Prefix `try` keeps propagation visible while allowing a small handler to translate one error.

Requiring `try withdraw()` inside a protected block repeats `try`. Unwrapping every call would change the type of `val result = withdraw()`. Limit implicit propagation to standalone calls with discarded results.

**Open question** — How should overlapping error handlers be diagnosed?

[Design decisions D005](../decisions/index.md) · [§ 5. Result and error propagation](../standard/errors.md)

## P006. Nullable ownership

Treating a moved value as absent would allow reads after transfer. Preserve two independent facts about presence and access.

**Open question** — How should uncertain nullability from CLR metadata affect ownership diagnostics?

[Design decisions D006](../decisions/index.md) · [§ 6. Nullable ownership](../standard/nullability.md)

## P007. Suspension inference

Requiring a modifier on every wrapper duplicates the effect of the underlying call. Infer it while preserving explicit interface contracts.

**Open question** — Which lifetimes can safely span a thread change?

[Design decisions D007](../decisions/index.md) · [§ 7. Suspension inference](../standard/async.md)

## P008. CLR interoperability

Two methods accepting the same array may sort it in place or store it indefinitely. Treating both as temporary loans permits unsafe reuse. Treating both as escapes prevents reuse after sorting. Express retention separately from representation.

[Design decisions D008](../decisions/index.md) · [§ 8. CLR interoperability](../standard/interop.md)
