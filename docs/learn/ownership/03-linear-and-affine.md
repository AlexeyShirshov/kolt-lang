# 3. Linear types: what exactly is counted?

[Course](README.md) · Lesson 3 of 7 · [Русский](ru/03-linear-and-affine.md)

Move solves one problem: duplicating exclusive ownership. It does not, by itself, require every resource to be completed.

## A resource as a token

Imagine a token representing a rented buffer. Acquiring it creates an obligation, and returning the buffer consumes that token. Reading the buffer is not the same operation as consuming the token.

```text
token = rent()
read(borrow token)
read(borrow token)
return_to_pool(move token)
```

This is pseudocode, not Kolt syntax. Both reads may be valid. The token must not be duplicated, consumed twice or lost.

In a simple resource-oriented explanation, the type-system disciplines are:

| Discipline | Allowed consumptions of the obligation |
|---|---|
| Unrestricted | Zero, one or many |
| Affine | At most one |
| Linear | Exactly one on every applicable terminating path |

Here "consume" includes a valid ownership transfer or a permitted destructor, not only explicit free. A transfer discharges the current holder's obligation but passes responsibility to another holder. A language must specify what happens on errors, abort and nontermination. A strict linear system may require explicit disposal; another may insert a valid cleanup automatically.

A more formal example is GHC's linear function arrow, `a %1 -> b`: consumption of the result exactly once constrains consumption of the argument exactly once. That is a usage property, not a memory-allocation strategy.

## Why Rust is not a general strict linear-resource checker

Rust's non-Copy owned values are usefully described as affine with automatic destruction in normal execution. You may let a String go unused and it will be dropped. Safe Rust can also deliberately leak a value with mem::forget; reference-counting cycles can leak. Memory safety is not a guarantee that every logical resource protocol completes.

A Rust `#[must_use]` annotation can warn about ignored results, but is not a proof of exactly-once completion.

Consider a transaction: even if its object is eventually destroyed, the business protocol might require commit or rollback. A checked linear obligation can make it impossible to leave a supported path without deciding which one, subject to the specified cleanup/error rules.

## Try it

Which rule forbids `close(move token); close(move token)`? Which rule also forbids acquiring a token and simply abandoning it, assuming no implicit cleanup?

<details><summary>Answer</summary>

Both affine and linear consumption forbid the double close. Linearity also forbids abandoning an outstanding obligation on a covered terminating path. A valid compiler-inserted cleanup could satisfy that obligation; merely forgetting it could not.

</details>

Further reading: [GHC linear types](https://ghc.gitlab.haskell.org/ghc/doc/users_guide/exts/linear_types.html), [Rust destructors and their limits](https://doc.rust-lang.org/reference/destructors.html), [mem::forget](https://doc.rust-lang.org/core/mem/fn.forget.html).

---

[← Owners, copies and moves](02-move-and-copy.md) · [Borrowing, aliasing and lifetimes →](04-borrowing.md)
