# 8. CLR interoperability

[Draft specification](index.md) · [Русский](../ru/standard/interop.md) · Working draft

This chapter specifies proposed contracts for tracked values crossing the CLR boundary. The examples assume the indicated overloads and trusted contracts.

## 8.1 Importing types and selecting methods

```kotlin
import System.Text.StringBuilder

fun message(): String {
    val builder = StringBuilder()
    builder.Append("Kolt")
    return builder.ToString()
}
```

An import brings an accessible type from a referenced assembly into scope. A call uses the contract of the selected overload. Importing a type gives no guarantee about ownership, mutation or retention. An ordinary CLR reference alone does not make a value tracked.

## 8.2 Managed representation

`Unmanaged`, `Managed NoEscape` and `Managed Escape` name placement domains in the Kolt architecture (ADR 0005). The grammar has no heap selectors. `tracked` describes ownership tracking. Even when a call has a proven `noescape` property, the language does not guarantee immediate reclamation of CLR storage.

```antlr
managedOwner
    : 'managed' ownedType
    ;

managedParameter
    : 'managed' (borrowParameter | 'escaped' type)
    ;

escapeArgument
    : 'escape' expression
    ;
```

These fragments use [ownedType](ownership.md) and [borrowParameter](borrowing.md). For an array, `managed` requires a CLR array of the expected type. It grants no permission to retain a reference. A native buffer alone cannot satisfy a parameter requiring a CLR array.

### Inferring managed for local arrays

A local owner may omit `managed`. The compiler combines the representation requirements of all uses of the same array over its lifetime. If any selected overload requires a CLR array, the compiler infers `managed` for that array from creation. An explicit `managed` remains binding even when no use requires it.

```kotlin
val numbers: owned IntArray = intArrayOf(3, 1, 2)
System.Array.Sort(lend mutable numbers)
println(numbers[0])
```

With the trusted contract in § 8.3, the selected `Array.Sort<int>(int[])` requires `managed` and the owner reads 1 after the call. A `Span<int>` parameter alone imposes no such requirement (§ 8.5). Omitting the modifier does not guarantee native storage.

Inference concerns representation only. It cannot turn a loan into an escape or establish `noescape` from the CLR type. Retention still requires explicit `escape` (§ 8.4).

## 8.3 Borrowing and noescape

```kotlin
external fun Stats.Sum(data: managed borrowed IntArray): Int
external fun System.Array.Sort(data: managed borrowed mutable IntArray): Unit

val numbers: managed owned IntArray = intArrayOf(3, 1, 2)
val sum = Stats.Sum(lend numbers)
System.Array.Sort(lend mutable numbers)
val first = numbers[0]
```

The first call observes the array and returns 6. The second call requires exclusive access. After it returns, the owner reads 1. Sorting while a shared loan of the same storage is live is a compile-time error.

The compiler establishes `noescape` for a call when verified or explicitly trusted information rules out access through that call after return. It is an analysis result, omitted from source signatures. An `int[]` parameter alone is insufficient evidence. A [lent result](borrowing.md) can outlive the call while remaining tied to its source.

## 8.4 Escaping references

A `managed escaped T` parameter permits retention after the call. `escaped` means the value leaves Kolt’s lifetime control at transfer, even if the method does not retain the reference.

In argument position, `escape` is a prefix keyword like `give` and `lend`. The parentheses in the example belong to the call to `External.Save`.

```kotlin
external fun External.Save(data: managed escaped IntArray): Unit

val numbers: managed owned IntArray = intArrayOf(3, 1, 2)
External.Save(escape numbers)
```

At transfer the array must already be a regular managed object. No conflicting loan may be live. The local owner loses access, so appending `println(numbers[0])` is a compile-time error. Unlike `give`, `escape` establishes no new tracked owner. A borrow cannot authorize this operation.

## 8.5 `Span<T>` and `ReadOnlySpan<T>`

```kotlin
fun process(numbers: borrowed mutable IntArray) {
    System.MemoryExtensions.Sort<Int>(lend mutable numbers)
}
```

For a verified or trusted synchronous call with no retained access, `Span<T>` permits an exclusive mutable loan and `ReadOnlySpan<T>` permits a shared read loan. Contiguous native storage can satisfy these contracts without `managed`. The owner must keep the storage valid throughout the call. The span type alone cannot prove the retention policy of arbitrary external code.

## 8.6 External ownership and obligations

An external Kolt contract may declare an existing CLR type [obligated](linear.md) without changing the assembly. For example, a strict `DbTransaction` contract can require successful `Commit()` or `Rollback()`, followed by `Dispose()`. After commit the disposal obligation remains. A transfer moves outstanding obligations. Neither a borrow nor loss of tracking proves completion.

## 8.7 CLR exceptions

A thrown CLR exception follows a matching typed `catch`. [Prefix try](errors.md) handles a returned `Result` and does not convert a thrown exception to `Err`. The external contract must specify which obligations survive a failed operation. The general rules for [deferred cleanup](defer.md) during exception unwinding remain open.

## 8.8 Task and ValueTask

Returning a task does not itself suspend the caller. Under [§ 7](async.md), `await()` may suspend and on success yields `T` for `Task<T>` and `ValueTask<T>`, or `Unit` for their non-generic forms. If the operation uses a borrowed buffer after the method returns, the loan lasts through the last possible access. Neither receiving the task nor requesting cancellation releases the buffer.

[Proposals P008](../proposals/index.md) · [Design decisions D008](../decisions/index.md) · [Borrowing guide](../../guide/ownership/04-borrowing.md)
