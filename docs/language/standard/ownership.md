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

[2. Borrowing and lifetimes](borrowing.md) · [3. Linear types and obligations](linear.md)

[Proposals](../proposals/index.md) · [Design decisions](../decisions/index.md)
