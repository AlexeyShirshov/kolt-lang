# Design decisions

[Kolt language extensions](../index.md) · [Русский](../ru/decisions/index.md)

Working design. These records do not establish compiler support.

## D001. Ownership transfer

Use `give` in argument position and `owned` on the receiving parameter. A `given` result transfers ownership back to the caller. Making the direction visible lets a reader identify the last use of the old owner. In a local initializer or assignment, `give` changes owners without exiting the function.

[Proposals](../proposals/index.md) · [§ 1. Ownership transfer](../standard/ownership.md)

## D002. Borrowing and lifetimes

Separate shared reads from exclusive mutable access. Use `borrowed` for parameters and `lent` for results so that a returned loan remains tied to its source. A `borrowed` local may hold either kind of loan until its last use.

[Proposals](../proposals/index.md) · [§ 2. Borrowing and lifetimes](../standard/borrowing.md)

## D003. Linear types and obligations

Declare `obligated` on a class or interface. Every implementation inherits the interface obligation, directly or transitively, without repeating the modifier. Neither an implementation nor a change of static type may weaken the contract. `owned` identifies who is responsible. `obligated` specifies what must happen before responsibility can end. This distinction preserves the obligation across transfers.

[Proposals](../proposals/index.md) · [§ 3. Linear types and obligations](../standard/linear.md)

## D004. Deferred execution

Register `defer` for every covered exit and `errdefer` for error exits. Reverse registration order lets rollback use a transaction before disposal. Registration alone does not discharge a linear obligation.

[Proposals P004](../proposals/index.md) · [§ 4. Deferred execution](../standard/defer.md)

## D005. Result and error propagation

Use prefix `try` to extract success or propagate failure. A typed local handler can change the error type without requiring a separate mapping operator. Use unary precedence so that `try read() + 1` extracts the result before addition. A following block selects the existing Kotlin block form.

In a protected `try` body, propagate errors implicitly only for standalone calls whose `Result` is discarded. Assignments preserve `Result`. Explicit `try` extracts the successful value. Moving a binding into the block therefore preserves its inferred type.

[Proposals P005](../proposals/index.md) · [§ 5. Result and error propagation](../standard/errors.md)

## D006. Nullable ownership

Preserve ownership tracking through `T?`. Only a present resource carries its instance obligation. Testing for absence never transfers ownership.

[Proposals P006](../proposals/index.md) · [§ 6. Nullable ownership](../standard/nullability.md)

## D007. Suspension inference

Propagate suspension through direct calls and module metadata. Starting a CLR task and waiting for its result are separate operations. Preserve explicit `suspend`, infer through recursive groups and use function types for indirect calls. Diagnose changes to a published effect. Awaiting preserves the distinction between failure and cancellation.

[Proposals P007](../proposals/index.md) · [§ 7. Suspension inference](../standard/async.md)

## D008. CLR interoperability

Separate the CLR representation requirement from access rights and retention. Bind contracts to overloads. A verified or trusted temporary loan preserves ownership. Explicit escape permits retention and ends local ownership. External resource obligations need a separate protocol.

Infer `managed` for a local array from the requirements of all its uses, including selected CLR overloads. Honor an explicit `managed` even for span-only use. Keep `escape` explicit and establish `noescape` independently through analysis or a trusted contract.

Use `managed escaped T` for the parameter and `escape x` at the call site. Kolt relinquishes lifetime control at transfer even if the method never retains the reference.

[Proposals P008](../proposals/index.md) · [§ 8. CLR interoperability](../standard/interop.md)
