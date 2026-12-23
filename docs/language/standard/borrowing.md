# 2. Borrowing and lifetimes

[Draft specification](index.md) · [Русский](../ru/standard/borrowing.md) · Working draft

```antlr
borrowParameter
    : 'borrowed' 'mutable'? type
    ;

borrowResult
    : 'lent' 'mutable'? type
    ;

borrowExpression
    : 'lend' 'mutable'? expression
    ;
```

## 2.1 Access to overlapping storage

| Argument | Parameter | Access while the borrow is live |
|---|---|---|
| `lend x` | `borrowed T` | Multiple readers may coexist. Writes and transfer are forbidden. |
| `lend mutable x` | `borrowed mutable T` | Only the borrower may read or write. The owner must wait. |

## 2.2 Returning a borrow

```kotlin
fun view(data: borrowed IntArray): lent IntArray {
    return lend data
}

val a: owned IntArray = intArrayOf(1)
val v = view(lend a)
a[0] = 2
println(v[0])
```

The write to `a[0]` is a compile-time error. The subsequent read through `v` requires the shared borrow to remain live across the write. Removing the write makes these accesses compatible.

A `lent T` result permits reading. `lent mutable T` requires exclusive access to the source and permits writing. Neither result may outlive its source or grant more rights than the source provides. Returning a loan of a local resource destroyed on exit is an error.

[1. Ownership transfer](ownership.md)

[Proposals](../proposals/index.md) · [Design decisions](../decisions/index.md)
