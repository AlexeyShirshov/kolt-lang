# 4. Borrowing, aliasing and lifetimes

[Course](index.md) · Lesson 4 of 7 · [Русский](../../ru/guide/ownership/04-borrowing.md)

## A borrow is access, not responsibility

A function that calculates a checksum does not need to own its input. In Rust:

```rust
fn checksum(bytes: &[u8]) -> u32 {
    bytes.iter().map(|&b| u32::from(b)).sum()
}

fn main() {
    let data = vec![10, 20, 30];
    println!("{}", checksum(&data)); // 60
    println!("{}", data.len());      // 3
}
```

The function temporarily borrows a view. The caller remains the owner; no clone of the vector is needed. A mutable borrow, such as `&mut [u8]`, grants exclusive access to the borrowed region for the relevant lifetime. Multiple ordinary shared borrows may coexist; conflicting mutable/shared accesses may not. Rust has controlled interior-mutability mechanisms, so this is a model for ordinary references, not a claim that shared access never changes any state.

Why exclusivity? Consider this compile-fail example:

```rust
fn main() {
    let mut data = vec![10, 20];
    let first = &data[0];
    data.push(30);        // Error: mutable access while first is still needed.
    println!("{first}");
}
```

Push may reallocate the vector, invalidating the reference. Rust rejects the conflicting access even if this particular allocation would have had spare capacity. Move the println before push and the example can compile: the borrow is no longer needed afterward. Lexical scope and the needed lifetime of a reference are different concepts.

```text
owner  ────────────────────────────── drop
borrow       ├──── last use ────┤
                       owner cannot be consumed here
                                safe to use owner afterward
```

A returned reference must be tied to a valid source. This function is legal:

```rust
fn first(bytes: &[u8]) -> &u8 {
    &bytes[0]
}
```

It returns a reference into the caller's input; lifetime elision supplies the relationship. Returning a reference into a locally created vector is invalid. Return the vector or an owned value instead. Lifetime annotations describe validity relationships; they do not magically extend storage.

## C# and Go already have pieces of this idea

C# Span and ReadOnlySpan represent views. ref struct and scoped rules prevent some reference escapes, especially references to stack data. They are not a general exclusive-borrow checker or proof of ArrayPool lease validity. Multiple spans may alias the same array. Go slices also represent views; the garbage collector can keep backing memory reachable, but ordinary slices do not impose exclusive ownership transfer.

## Try it

Why is passing a raw pointer to an arbitrary foreign function not equivalent to passing a checked borrow?

<details><summary>Answer</summary>

A foreign implementation may retain the pointer in a global, field, callback or background task. A safe borrow boundary needs a verified or explicitly trusted nonescape/lifetime contract, a suitably restricted adapter, or a copy/managed ownership mechanism. The signature alone cannot prove behavior of arbitrary foreign code.

</details>

Further reading: [Rust borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html), [lifetimes](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html), [C# ref safety and scoped](https://learn.microsoft.com/dotnet/csharp/language-reference/language-specification/variables), [.NET memory usage guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines).

---

[← Linear types: what exactly is counted?](03-linear-and-affine.md) · [How the compiler proves the rules →](05-checking-paths.md)
