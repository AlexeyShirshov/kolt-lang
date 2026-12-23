# Design decisions

[Kolt language extensions](../../en/index.md) · [Русский](../ru/index.md)

Working design. These records do not establish compiler support.

## D001. Ownership transfer

Use `give` in argument position and `owned` on the receiving parameter. A `given` result transfers ownership back to the caller. Making the direction visible lets a reader identify the last use of the old owner.

[Proposals](../../proposals/en/index.md) · [§ 1. Ownership transfer](../../standard/en/ownership.md)

## D002. Borrowing and lifetimes

Separate shared reads from exclusive mutable access. Use `borrowed` for parameters and `lent` for results so that a returned loan remains tied to its source.

[Proposals](../../proposals/en/index.md) · [§ 2. Borrowing and lifetimes](../../standard/en/borrowing.md)

## D003. Linear types and obligations

Use `obligated` on the class. `owned` identifies who is responsible. `obligated` specifies what must happen before responsibility can end. This distinction preserves the obligation across transfers.

[Proposals](../../proposals/en/index.md) · [§ 3. Linear types and obligations](../../standard/en/linear.md)
