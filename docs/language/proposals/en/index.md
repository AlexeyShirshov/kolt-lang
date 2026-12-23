# Proposals

[Kolt language extensions](../../en/index.md) · [Русский](../ru/index.md)

Working design. These records do not establish compiler support.

## P001. Ownership transfer

A call such as `process(a)` hides whether the caller may reuse `a`. Mark the transfer at both ends with `process(give a)` and an `owned` parameter. An implicit move would require inspecting the signature at every call.

**Open question** — How should overload resolution handle candidates with different ownership contracts?

[Design decisions](../../decisions/en/index.md) · [§ 1. Ownership transfer](../../standard/en/ownership.md)

## P002. Borrowing and lifetimes

A checksum needs read access while an in-place sort needs exclusive access. A single unrestricted loan would admit writes while readers remain active. Distinguish `lend` from `lend mutable`.

**Open question** — How should a returned loan identify its source when several parameters could supply it?

[Design decisions](../../decisions/en/index.md) · [§ 2. Borrowing and lifetimes](../../standard/en/borrowing.md)

## P003. Linear types and obligations

An owner can leave a transaction unfinished. Requiring every owned value to be consumed would impose the same protocol on ordinary buffers. Mark only types with a completion obligation.

**Open question** — How should a failed commit report who must complete the transaction?

[Design decisions](../../decisions/en/index.md) · [§ 3. Linear types and obligations](../../standard/en/linear.md)
