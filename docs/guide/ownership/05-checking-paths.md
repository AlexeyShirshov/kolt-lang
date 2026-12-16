# 5. How the compiler proves the rules

[Course](index.md) · Lesson 5 of 7 · [Русский](../../ru/guide/ownership/05-checking-paths.md)

## Why does the compiler need to inspect control flow?

A resource can be released on one branch and remain available on another. An early return can abandon an obligation. A loop can repeat a consuming operation. Neither the type alone nor counting mentions in the source is enough.

## Terms

| Term | Meaning |
|---|---|
| Static analysis | Reasoning about possible executions without running the program. |
| Control-flow graph (CFG) | A graph of possible execution steps and branches. |
| State | Facts about a value at a program point: owned, moved or consumed, for example. |
| Join | A point where different control-flow paths meet. |
| Provenance | Information about which resource or storage a reference may refer to. |
| Typestate | A type-level description of permitted states and transitions of a resource. |

## How it works

For an operation requiring a valid owner, the checker needs availability on every reachable incoming path. For a linear obligation, it must also track whether the obligation may remain outstanding on any path.

```text
             owned
            /     \
       consume    no action
           |          |
       consumed      owned
            \        /
      join: possibly consumed,
            possibly still owned
```

At the join, neither the ability to consume nor the absence of an obligation is guaranteed. Loops may require repeated analysis until the facts stabilize. Reference provenance matters too: changing a variable's value cannot revive aliases to its previous resource. If a view can refer to either A or B, the checker must account for both origins or reject the unsupported construct.

## How familiar languages handle it

### C#: definite assignment

```csharp
static int Choose(bool flag)
{
    int result;
    if (flag)
        result = 42;
    return result; // Compile-time error: possibly unassigned.
}
```

C# already checks initialization over control-flow paths. It does not generally apply a comparable ownership-state rule to IDisposable:

```csharp
static void Process(bool flag)
{
    using var file = File.OpenRead("data.txt");
    if (flag)
        file.Dispose();
    Console.WriteLine(file.ReadByte()); // Compiles; may read a closed file.
}
```

This deliberately invalid resource usage shows that arranging cleanup is different from proving the right to use a resource.

### Go: explicit error paths

```go
f, err := os.Open("data.txt")
if err != nil {
    return err
}
if skip {
    return nil // No explicit Close on this path.
}
return f.Close()
```

This fragment from a function returning error compiles. A defer after a successful open can arrange cleanup; where relevant, the close error must be handled. Go does not generally prove that every acquisition has a matching completion.

**What is missing in both:** a unified type-system check relating resource state, reference validity and completion across control flow.

## How it works in Kolt

*Kolt design model.*

The `consume` function takes an owning value and finishes using the resource:

```kotlin
fun acquire(): owned Resource
fun consume(resource: owned Resource): Unit

val r: owned Resource = acquire()
if (flag) {
    consume(give r)
}
consume(give r) // Compile-time error: r may already be moved.
```

The compiler rejects the second `consume` call: on one path, `r` is already moved. To fix the code, remove the first call and consume the resource once after the conditional.

The same kind of analysis checks transaction states:

```text
Open ──commit succeeds──> Committed ──finish──> Done
  ├────rollback─────────> RolledBack ──finish──> Done
  └────commit fails─────> Explicit error state
```

A real API must define the remaining obligation on failure, whether cleanup is automatic, and which exceptional paths are checked. Checking legal transitions is not proof of database success.

## Check your understanding

A true branch consumes a linear resource. A false branch returns early without consuming it. Is the function valid?

<details><summary>Answer</summary>

Not if that covered return leaves an outstanding obligation. It needs a permitted consumption, transfer or cleanup. Successful completion on one branch proves nothing about another branch.

</details>

Further reading: [C# definite assignment](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/language-specification/variables), [Go defer](https://go.dev/blog/defer-panic-and-recover). Kolt's [ownership-analysis task](https://github.com/AlexeyShirshov/kolt-lang/issues/10) records future compiler requirements.

---

[← Borrowing, aliasing and lifetimes](04-borrowing.md) · [What ownership can improve — and what it cannot →](06-performance.md)
