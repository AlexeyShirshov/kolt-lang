# 1. Ownership transfer

[Draft specification](index.md) · [Русский](../ru/standard/ownership.md) · Working draft

```antlr
ownedType
    : 'owned' type
    ;

givenResult
    : 'given' type
    ;

transferArgument
    : 'give' expression
    ;

transferAssignment
    : '=' 'give' expression
    ;

transferReturn
    : 'give' expression
    ;
```

## 1.1 Arguments and results

`owned T` marks an owning local or parameter. In argument position `give x` transfers ownership to the matching `owned T` parameter. Control returns to the caller when the call completes. As a statement, `give x` exits the function and transfers ownership to its caller through a `given T` result. Neither form requires a physical copy.

```kotlin
fun pass(numbers: owned IntArray): given IntArray {
    give numbers
}

val a: owned IntArray = intArrayOf(3, 1, 2)
val b: owned IntArray = pass(give a)
b[0] = 9
```

## 1.2 Use after transfer

Appending `a[0]` is a compile-time error. Even when the same array comes back, only `b` owns it. A use requiring ownership is valid only if the value is available on every reachable incoming path. A conflicting live borrow also prevents transfer.

## 1.3 Local initialization and assignment

The fragment `transferAssignment` covers the initializer of a local declaration and the right side of a simple assignment, including the equals sign. In either context `give` transfers the value and its outstanding obligations to the destination. Execution continues with the next statement. Only a standalone `give` returns from the function.

```kotlin
val a: owned Buffer = rentBuffer(1024)
val b = give a
var c: owned Buffer
c = give b
release(give c)
```

The inferred type of `b` is `owned Buffer`. Reading `a` after the initializer or `b` after the assignment is a compile-time error. Reassignment must not discard an outstanding [obligation](linear.md) of the previous value.

[2. Borrowing and lifetimes](borrowing.md) · [3. Linear types and obligations](linear.md)

[Proposals](../proposals/index.md) · [Design decisions](../decisions/index.md)
