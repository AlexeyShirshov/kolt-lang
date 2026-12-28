# Kolt language design

[Specifications](../README.md)

Kolt is not a Kotlin compatibility product. This section tracks the specification of its own type system and source semantics, separately from the inherited [Kotlin/CLR semantics](../legacy/kotlin-clr-semantics.md).

The [draft language specification](../../language/index.md) records proposed source rules and links to their rationale. Use the draft for language design and the [language and SDK reference](../../reference/index.md) for supported behavior.

- [Design principles](../../kolt/design-principles.md) and [vision](../../kolt/vision.md).
- [Ownership course](../../guide/ownership/index.md) — explanatory design model, not normative syntax.
- [Architecture decisions](../../kolt/adr/README.md) and [roadmap](../../kolt/roadmap.md).
- Type categories, moves and ownership contracts: [#6](https://github.com/AlexeyShirshov/kolt-lang/issues/6), [#9](https://github.com/AlexeyShirshov/kolt-lang/issues/9), [#10](https://github.com/AlexeyShirshov/kolt-lang/issues/10), [#11](https://github.com/AlexeyShirshov/kolt-lang/issues/11).
- Borrowing and lifetimes: [#12](https://github.com/AlexeyShirshov/kolt-lang/issues/12)–[#14](https://github.com/AlexeyShirshov/kolt-lang/issues/14); linear resource obligations: [#15](https://github.com/AlexeyShirshov/kolt-lang/issues/15)–[#17](https://github.com/AlexeyShirshov/kolt-lang/issues/17).

Add normative language chapters as those rules are specified and tested. Keep source semantics independent of physical CLR representation and of the implementation language of the compiler.
