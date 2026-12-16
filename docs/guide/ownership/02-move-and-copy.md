# 2. Owners, copies and moves

[Course](index.md) · Lesson 2 of 7 · [Русский](../../ru/guide/ownership/02-move-and-copy.md)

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

Time runs from left to right. Each row shows when a value is available.

### copy

```text
a            ├──── value 3 ───────────────────┤
b                      ├── copy 3 ───→ 5 ─────┤
```

Copy the number from `a` to `b`. Changing `b` leaves 3 in `a`. A shallow copy of a struct can still share an array through its reference fields.

### give (move)

On the right side of `=`, `give a` transfers ownership to a new variable and execution continues. As a standalone statement, `give a` returns ownership to the caller and exits the function.

```text
a            ├── buffer A ─┤ access ends
b                          ├── buffer A ─┤ release(A)
```

In `val b: owned Buffer = give a`, responsibility for the same buffer passes to `b`. Release it exactly once.

### clone

```text
a            ├──── buffer A ─────────────────┤ release(A)
b                      ├── buffer B ─┤ release(B)
```

Here the `clone` contract specifies a deep copy. Releasing B leaves A intact.

A checked move allows exactly one valid owner in this simple exclusive-ownership model. It does not necessarily move bytes physically; the compiler may optimize representation copies. Copying a value is not a claim about stack placement, immutability or runtime cost. Function calls and returns can also copy or transfer according to their contracts.

## Managed NoEscape and Managed Escape

For .NET calls, ask two more questions. Does the method require a CLR object (`managed`)? Can an external reference cause Kolt to lose lifetime control (`escape`)? Compare two calls with an `int[]` in the proposed Kolt model.

### Managed NoEscape

```text
Owner        ├────┤ pause ├── reads 1 ───┤
Array.Sort        ├───────┤
int[]        ├── 3, 1, 2 ─┴── 1, 2, 3 ───┤
```

The owner still uses the array after `Sort` returns. The right edge marks the last use in this example. [#34](https://github.com/AlexeyShirshov/kolt-lang/issues/34) tests whether storage can be reclaimed at that point.

### Managed Escape

```text
Local use    ├───────────────┤
External.Save     ├───────┤
.NET field            ├── retains reference ─────→
int[]        ├─────────── reachable ─────────────→
```

A static field keeps the array alive after `Save` returns and local use ends. The array becomes eligible for collection once no strong path from a GC root remains. Collection time is unspecified.

[Lesson 4](04-borrowing.md) compares `borrowed` and `borrowed mutable` and explains the sort contract. [Lesson 6](06-performance.md) considers all calls when choosing storage.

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

**What is missing:** Some types already need a no-copy contract. For instance, sync.Mutex must not be copied after first use:

```go
var mu sync.Mutex
mu.Lock()
mu.Unlock()

other := mu // Violates the sync.Mutex contract.
_ = other
```

Ordinary compilation permits assignment; the copylocks analyzer used by go vet can detect this violation. This is not a general compiler-enforced non-copyable type or ownership move.

**Summary:** C# and Go already provide value copies and explicit data duplication. Neither generally lets a type forbid copying its exclusive owner and automatically invalidate the old binding on transfer. That missing guarantee is the intended addition.

## How it works in Kolt

*Kolt design model.*

In this example, `Point` is a copyable type and `owned Buffer` is a non-copyable owning type:

```kotlin
val p = Point(10, 20)        // Point is a copyable type.
val q = p                    // Copy; p and q are valid.

val a: owned Buffer = rentBuffer(1024) // a owns the buffer.
val b: owned Buffer = give a              // Transfer; no second buffer allocation implied.
release(give b)
// print(a.size)             // If uncommented: error, a was moved.
```

The compiler checks whether the type permits copying and whether the original value is still available. The assignment `q = p` copies the `Point`, whereas `give a` transfers ownership of the buffer and makes the original value unavailable. If the type provides `clone`, that operation duplicates the value according to the type's rules — for example, by allocating separate storage for the buffer's data.

## Check your understanding

1. Will Packet copies in C# and Go above have independent arrays? What changes if a C# record class is copied with an empty with expression?
2. Why would a type owning a native handle need something stronger than ordinary struct assignment?

<details><summary>Answers</summary>

1. No. Copies share the nested array; even the default record-class copy creates only a new outer object. Explicitly duplicate the bytes when independent storage is needed.
2. Duplicating a handle does not create another valid release right. A checked move can transfer the one right without letting both holders release it.

</details>

Further reading: [C# value types](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-types), [records](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/records), [Go value representation](https://go.dev/ref/spec#Representation_of_values), [sync.Mutex](https://pkg.go.dev/sync#Mutex), [copylocks analyzer](https://pkg.go.dev/golang.org/x/tools/go/analysis/passes/copylock).

---

[← Why ownership if I already have a GC?](01-why-ownership.md) · [Linear types: what exactly is counted? →](03-linear-and-affine.md)
