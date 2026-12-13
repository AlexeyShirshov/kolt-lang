# 7. Designing a resource-aware API

[Course](index.md) · Lesson 7 of 7 · [Русский](../../ru/guide/ownership/07-api-design.md)

Let's design a pooled-message pipeline. We are not choosing Kolt syntax; we are choosing contracts.

## Start with the API roles

In C#, you may already document ownership of an IMemoryOwner<byte> and use ReadOnlySpan<byte> for synchronous inspection. The caller still has to honor the contract. Go APIs can similarly document whether a slice may be retained or mutated.

Write three different signatures in pseudocode:

```text
rent(size)                -> owned Buffer
checksum(borrow Buffer)   -> Int
fill(borrow_mut Buffer)   -> Unit
publish(move Buffer)      -> Unit
```

- rent creates a resource and its obligation.
- checksum only reads; its borrow cannot outlive the authorized lifetime.
- fill may mutate through exclusive access; it does not own the buffer.
- publish takes responsibility for the resource. Its contract must specify completion, transfer or an error outcome returning responsibility.

The caller could use them like this:

```text
message = rent(1024)
fill(borrow_mut message)
digest = checksum(borrow message)
publish(move message)
log(digest)
```

No clone is needed for the inspection. The digest is a separate value; it is legal to use after publishing. The old message is not.

## Decide what a foreign API may do

A synchronous helper could read a borrow within the call. But an async transport might retain the buffer until I/O completes. For that API either transfer ownership with a contract for cleanup, keep a verified lifetime until completion, or copy into storage the transport owns. Do not assume "read-only" means "will not retain".

For ordinary .NET libraries, managed references may be stored freely and pinned/native pointers have separate restrictions. A wrapper, verified declaration or explicitly trusted adapter must state what can escape. Unknown effects must not silently receive a safe native borrow.

## Practice

For each operation choose copy, borrow, exclusive borrow or move:

1. Return the message length.
2. Write bytes into a currently owned buffer.
3. Send a buffer into a queue whose receiver must return it to the pool.
4. Keep two independent mutable buffers with the same contents.
5. Pass a view to an unverified callback that may retain it.

<details><summary>Answers</summary>

1. Shared borrow; return a copyable integer.
2. Exclusive mutable borrow, provided no conflicting live access.
3. Move the ownership token and specify queue failure/receiver cleanup. A failed enqueue cannot silently lose the obligation.
4. Explicit duplication into independent storage (a clone or copy operation defined by the type).
5. A plain checked borrow is insufficient. Require a lifetime/non-escape contract, transfer ownership under a suitable contract, or pass independently owned/managed copied data. Reject a safe call if none can be proved.

</details>

## Take the model back to C# or Go

Even before using a new language, label parameters and return values by role: owned, read-only view, exclusive mutable view, or transferred resource. Ask who disposes, who can retain access, and what happens on every failure path. Prefer narrow APIs, explicit transfers and short-lived views. The existing type systems check some parts of this, but documentation, reviews and runtime contracts still carry much of the burden.

Kolt aims to make these obligations statically enforceable in a specified safe subset. Current production releases do not yet provide the full system. Read the [design principles](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/design-principles.md) and [roadmap](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/roadmap.md) for the planned guarantees.

The durable mental model: **a value has a type, access has a permission and a lifetime, and a resource can have an obligation.**

---

[← What ownership can improve — and what it cannot](06-performance.md) · [Course and glossary](index.md)
