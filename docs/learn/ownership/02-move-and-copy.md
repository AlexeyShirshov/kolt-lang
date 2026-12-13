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

## C# already has part of the copy model

Not every assignment in C# copies a reference. Built-in numeric types (such as int), enums and structs are value types. Ordinary assignment, a by-value parameter and a by-value return copy the value. Explicit ref, in and out parameters follow different rules.

```csharp
var a = new Point { X = 10, Y = 20 };
var b = a;
b.X = 99;
Console.WriteLine(a.X); // 10
Console.WriteLine(b.X); // 99

struct Point
{
    public int X;
    public int Y;
}
```

Both variables remain usable and have independent integer fields. This is close to Rust's Copy semantics for simple data. It does not mean that a struct must reside on the stack: it can be embedded in a heap object, stored in an array or boxed.

### Records: value equality is not value storage

C# offers two kinds of records:

```csharp
var a = new Coordinate(10, 20);
var b = a with { X = 99 };
Console.WriteLine(a.X); // 10
Console.WriteLine(b.X); // 99

var original = new Customer("Alice");
var alias = original;
var updated = original with { Name = "Bob" };
Console.WriteLine(ReferenceEquals(original, alias));   // True
Console.WriteLine(ReferenceEquals(original, updated)); // False

readonly record struct Coordinate(int X, int Y);
record class Customer(string Name);
```

A record struct is a value type, so ordinary assignment already copies its value. A record class (also spelled simply record) is a reference type: assignment shares the object. Its synthesized equality compares data, and with creates a new record object using the copy mechanism, normally a shallow copy. Neither equality by value nor init-only properties imply unique ownership or deep immutability.

### A copy can still share a resource

```csharp
var first = new Packet(new byte[] { 1, 2 });
var second = first;
second.Bytes[0] = 99;
Console.WriteLine(first.Bytes[0]); // 99

readonly record struct Packet(byte[] Bytes);
```

The Packet values are copied, but the byte[] field is a reference. Both values access the same array. Even with on a record does not automatically duplicate the referenced array. readonly prevents replacing fields through ordinary mutation; it does not make referenced objects immutable.

This matters for ownership: if a struct contains a rented buffer or an unmanaged handle, normal assignment can duplicate its representation without establishing a second valid resource ownership obligation. C# does not generally prohibit copying such a struct. A Rust type that requires exclusive resource ownership normally must not implement Copy; a type that implements Drop cannot implement Copy.

| C# operation | Relationship to ownership terminology |
|---|---|
| Assignment of int or a struct with only independent numeric fields | Similar to Copy |
| Assignment of a class or record class | Copy of a reference; both variables remain usable |
| Assignment of a struct containing references | Copy of the struct, potentially shared underlying objects |
| record class with expression | Explicit copy/update of the record, normally shallow; closer to a type-specific duplication operation |
| Ownership move in Rust | Transfers a non-Copy value; the previous owner cannot use the moved value |

Go has a comparable distinction: ordinary struct and array assignment copies values, but fields of slice, map or pointer type can still refer to shared storage. Copying a struct is not a general proof of independent ownership in either language.

## Rust makes the distinction explicit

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


If you replace the Packet assignment with `var second = first with { };`, will the arrays become independent? What if Packet is a record class instead?

<details><summary>Answer</summary>

No. The generated copy/update copies the array reference, not its contents. A record class with a default copy implementation would behave similarly for the array, although the two record objects would be distinct. Use an explicit array copy if independent storage is required. This is why value equality, immutability of the outer fields, and ownership are distinct ideas.

</details>

Further reading: [Rust ownership and Copy](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html), [C# value types](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-types), [C# records](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/record), [Rust Copy](https://doc.rust-lang.org/std/marker/trait.Copy.html).

---

[← Why ownership if I already have a GC?](01-why-ownership.md) · [Linear types: what exactly is counted? →](03-linear-and-affine.md)
