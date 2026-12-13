# 5. How the compiler proves the rules

[Course](index.md) · Lesson 5 of 7 · [Русский](../../ru/guide/ownership/05-checking-paths.md)

Think of C# definite assignment: the compiler refuses to read a local that might not be initialized. Ownership analysis extends a similar idea to resource state, identity and access rights.

## One branch is enough to make a use invalid

This is resource-model pseudocode:

```text
r = acquire()
if flag:
    consume(move r)
consume(move r)
```

There are two paths to the last line. If flag is false, r is still owned. If flag is true, r is already consumed.

| Incoming path | State of r |
|---|---|
| flag is true | Consumed |
| flag is false | Owned |
| After join | Possibly owned, possibly consumed |

The compiler cannot treat "possibly owned" as "definitely owned". Consuming requires availability on every reachable incoming path. At the same time, simply removing r's obligation would hide a leak on the false path. A sound analysis tracks both definite availability and possible outstanding obligations.

Correct alternatives include consuming on both branches or moving the common consumption after the conditional, with no prior consumption.

The compiler analyzes a **control-flow graph (CFG)**, including loops and return edges. Repeated passes over loops may be required to find stable facts. A list of source lines or a counter of reads is not sufficient.

## A variable is not a resource identity

Consider a mutable view, initially borrowing a:

```text
a = acquire()
b = acquire()
view = borrow a
if flag:
    view = borrow b
consume(move b)
read(view)
consume(move a)
```

If flag is true, view may refer to b. At the join the analysis must preserve the possible origins of view, or reject the unsupported shape. Reassigning a variable to a fresh resource must not revive references to the old value.

## Normal cleanup, errors and protocol states

C# using/finally and Go defer arrange cleanup. For instance, a successful open followed by `defer f.Close()` arranges a close when the surrounding Go function returns normally or unwinds a panic; it does not prohibit an additional manual close or retained aliases. They are valuable mechanisms, not complete linear verification.

A transaction may carry an Open obligation. A commit can succeed or fail; on failure an API may have to return an outstanding obligation, clean it up internally, or document a terminal failed state. A checked type-state protocol might describe:

```text
Open ──commit success──> Committed ──finish──> Done
  ├────rollback───────> RolledBack ──finish──> Done
  └────commit failure─> Explicitly specified error state
```

The type system does not prove that the database committed correctly. It verifies the permitted transitions and obligations under the declared contracts. Exceptional control flow and external side effects need their own semantics.

## Try it

A function can return early before it closes a file. What must a linear resource checker do?

<details><summary>Answer</summary>

It must verify that every covered exit transfers the obligation, completes it, or uses an explicitly allowed cleanup. An unchecked early return with an outstanding obligation must be rejected. A process abort or nontermination requires separate specification, not a promise that every destructor runs.

</details>

Kolt's [architecture audit](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/architecture-audit.md) and [ownership analysis issue](https://github.com/AlexeyShirshov/kolt-lang/issues/10) illustrate why mixed states and borrow provenance matter. The prototype is not a production guarantee. See also [Go defer](https://go.dev/blog/defer-panic-and-recover).

---

[← Borrowing, aliasing and lifetimes](04-borrowing.md) · [What ownership can improve — and what it cannot →](06-performance.md)
