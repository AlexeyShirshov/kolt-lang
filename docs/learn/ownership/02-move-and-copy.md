# 2. Owners, copies and moves

[Course](README.md) · Lesson 2 of 7 · [Русский](ru/02-move-and-copy.md)

## Why distinguish copying from transferring?

When a function receives coordinates, copying the two numbers is usually fine. When it receives a rented buffer, however, duplicating the right to return that buffer would be a bug. The same-looking assignment can express very different intentions.

The type system should distinguish values that can be duplicated freely from values that must transfer responsibility instead.

## Terms: copy, move and clone

| Operation | Can the original value still be used? | Meaning |
|---|---|---|
| Copy | Yes | Duplicate a copyable value. |
| Move | No, not as the moved value | Transfer ownership to a new holder. |
| Clone | Yes | Explicit duplication according to the type's contract. |

A shallow copy duplicates the outer representation, including any references it contains. A deep copy duplicates the relevant underlying data as well. Clone is not necessarily deep: a type may implement duplication by creating a new shared owner. A move is neither of these: its essential effect is revoking the old owner's permission.

## How it works

Consider a value representing a buffer. Its representation might be a pointer, length and capacity. Duplicating those fields does not duplicate the storage or the right to release it.

```text
Shallow copy: a ──> storage <── b   (two references)
Deep copy:    a ──> storage A      b ──> storage B
Move:         a [invalid]          b ──> original storage
```

A checked move allows exactly one valid owner in this simple exclusive-ownership model. It does not necessarily move bytes physically; the compiler may optimize representation copies. Copying a value is not a claim about stack placement, immutability or runtime cost. Function calls and returns can also copy or transfer according to their contracts.

## How familiar languages handle it

### C#: value types, records and references

Ordinary assignment of a value type copies its value. For an integer-only struct, fields are independent:

```csharp
var a = new Point { X = 10, Y = 20 };
var b = a;
b.X = 99;
Console.WriteLine(a.X); // 10

struct Point { public int X; public int Y; }
```

Assignment of a class reference instead copies the reference. Both variables can access the same object. A record class remains a reference type; a record struct remains a value type. A record also provides value equality and copy/update syntax, which are separate features.

```csharp
var p = new Coordinate(10, 20);
var q = p with { X = 99 };
Console.WriteLine(p.X); // 10

var c = new Customer("Alice");
var alias = c;
var updated = c with { Name = "Bob" };
Console.WriteLine(ReferenceEquals(c, alias));   // True
Console.WriteLine(ReferenceEquals(c, updated)); // False

readonly record struct Coordinate(int X, int Y);
record class Customer(string Name);
```

A record class with expression ordinarily creates another outer object, with a shallow copy unless its copy behavior is customized. A struct copy can still share referenced objects:

```csharp
var a = new Packet(new byte[] { 1, 2 });
var b = a;
b.Bytes[0] = 99;
Console.WriteLine(a.Bytes[0]); // 99

readonly record struct Packet(byte[] Bytes);
```

The array is shared. readonly does not make it immutable. Nor does struct imply stack allocation: a value can be embedded in a heap object, an array or boxed.

**What is missing:** C# does not generally allow a resource-bearing struct to prohibit ordinary value copies or revoke the original binding on assignment. Copying its representation might duplicate a handle without creating a second valid ownership right.

### Go: structs, arrays and slices

Go copies ordinary structs and fixed-size arrays by value:

```go
type Point struct { X, Y int }
a := Point{X: 10, Y: 20}
b := a
b.X = 99
fmt.Println(a.X) // 10

x := [3]int{1, 2, 3}
y := x
y[0] = 99
fmt.Println(x) // [1 2 3]
```

A slice is different: copying it copies a view (length, capacity and a reference to the backing array).

```go
type Packet struct { Data []byte }
a := Packet{Data: []byte{1, 2}}
b := a
b.Data[0] = 99
fmt.Println(a.Data[0]) // 99
```

To make independent bytes, allocate a destination and use copy, or use slices.Clone. Maps and pointers also permit shared underlying data. Go has no separate record-class construct.

**What is missing:** Some types already need a no-copy contract. For instance, sync.Mutex must not be copied after first use. The copylocks analyzer used by go vet detects some suspicious copies, but ordinary assignment is not a general compiler-enforced ownership transfer.

### Rust: copying is permitted by the type, moving is enforced

```rust
#[derive(Clone, Copy)]
struct Point { x: i32, y: i32 }

fn main() {
    let a = Point { x: 10, y: 20 };
    let mut b = a;
    b.x = 99;
    assert_eq!(a.x, 10);

    let data = vec![1, 2];
    let other = data;      // Move.
    println!("{other:?}");
    println!("{data:?}");  // Compile-time error.
}
```

Copy is a trait Rust restricts to eligible types; a type implementing Drop cannot implement Copy. Vec owns backing storage and is not Copy. The move invalidates the old binding. Explicitly calling data.clone() instead makes an independent vector of integers. Other Clone implementations may share ownership, so the type's contract matters.

A non-Copy value passed by value to a function is also transferred. Returning it can pass ownership back. Reusing the buffer is possible, but operations such as growing a vector can still allocate.

## What this could look like in Kolt

**Hypothetical notation, not a language decision.** Imagine an explicitly copyable Point and a non-copyable owned Buffer:

```text
val p = Point(10, 20)        // Assume Point is copyable.
val q = p                    // Copy; p and q are valid.

val a = allocateBuffer(1024) // Assume Buffer has exclusive ownership.
val b = move(a)              // Transfer; no second buffer allocation implied.
print(a.size)                // Desired error: a was moved.
release(b)
```

The compiler would check the type's copyability and whether the source still has permission to be used. An explicit clone operation could allocate independent storage if the type provides it. The actual syntax and default value categories are still open design choices.

## Check your understanding

1. Will Packet copies in C# and Go above have independent arrays? What changes if a C# record class is copied with an empty with expression?
2. Why would a type owning a native handle need something stronger than ordinary struct assignment?

<details><summary>Answers</summary>

1. No. Copies share the nested array; even the default record-class copy creates only a new outer object. Explicitly duplicate the bytes when independent storage is needed.
2. Duplicating a handle does not create another valid release right. A checked move can transfer the one right without letting both holders release it.

</details>

Further reading: [C# value types](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-types), [records](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/records), [Go value representation](https://go.dev/ref/spec#Representation_of_values), [sync.Mutex](https://pkg.go.dev/sync#Mutex), [copylocks analyzer](https://pkg.go.dev/golang.org/x/tools/go/analysis/passes/copylock), [Rust Copy](https://doc.rust-lang.org/std/marker/trait.Copy.html), [Rust ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html).

---

[← Why ownership if I already have a GC?](01-why-ownership.md) · [Linear types: what exactly is counted? →](03-linear-and-affine.md)
