# 2. Owners, copies and moves

[Course](README.md) · Lesson 2 of 7 · [Русский](ru/02-move-and-copy.md)

## Assignment can mean different things

When you assign a C# reference, you normally copy the reference, not the object. Both variables can still access the object:

```csharp
var a = new List<int> { 1, 2 };
var b = a;
b.Add(3);
Console.WriteLine(a.Count); // 3
```

The GC handles reachability. Neither variable has exclusive responsibility for freeing that list.

In Rust, assigning an owned non-Copy value normally **moves** it. This is a compile-fail example:

```rust
fn main() {
    let a = vec![1, 2];
    let b = a;
    println!("{b:?}");
    println!("{a:?}"); // Error: a was moved.
}
```

Think of a Vec as a small descriptor managing backing storage. The descriptor can move without duplicating the elements. This is a semantic transfer; the compiler is free to elide physical copies. The old binding cannot be used as the owner.

```text
Before: a ──owns──> allocation
After:  a [moved]   b ──owns──> same allocation
```

When b is dropped normally, its destructor releases its backing storage. There is no second destructor for the moved value in a.

## Copy, move and clone

| Operation | Source afterward | Meaning |
|---|---|---|
| Copy | Usable | Duplicate a copyable value |
| Move | No longer usable as that value | Transfer ownership |
| Clone | Usable | Explicit type-defined duplication |

Rust integers implement Copy, so `let y = x;` leaves x usable for an i32. A Vec can be cloned deliberately; for a Vec of i32, that copies its elements into separate backing storage (when nonempty). Clone is not always a deep copy: cloning an Arc creates another shared owner. The type defines its cost and behavior.

Passing a non-Copy value by value to a Rust function also transfers ownership:

```rust
fn extend(mut values: Vec<i32>) -> Vec<i32> {
    values.push(3);
    values
}

fn main() {
    let a = vec![1, 2];
    let b = extend(a);
    println!("{b:?}");
}
```

The function receives the responsibility and returns the new owned value. It can reuse the allocation, but push may allocate if capacity is insufficient. A move is not itself a promise of zero allocations in the entire operation.

## Try it

Can you keep using a after calling extend(a)? How would you preserve two independent lists?

<details><summary>Answer</summary>

No. The call transfers a. Call extend(a.clone()) to preserve a for this Vec of integers, paying the duplication cost. If you merely want to inspect the contents, the next lessons show a better approach: borrow, not clone.

</details>

Further reading: [Rust ownership and Copy](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html).

---

[← Why ownership if I already have a GC?](01-why-ownership.md) · [Linear types: what exactly is counted? →](03-linear-and-affine.md)
