# Kolt documentation

Kolt is a Kotlin-derived language for .NET. Its goal is to make ownership, memory and resource costs checkable by the compiler without sacrificing readability.

**Start with what you want to do.** The compiler's internal contracts are not prerequisite reading.

| I want to… | Go here |
|---|---|
| Install Kolt and run a program | [Getting started](start/README.md) |
| Understand ownership, moves, borrowing and linear types | [Learn](learn/README.md) |
| Look up language features, interop or SDK options | [Language and SDK reference](reference/README.md) |
| Work on the compiler or understand its pipeline | [Compiler internals](internals/README.md) |
| Understand project goals, roadmap or contribute | [Project](project/README.md) |

## Learn ownership from scratch

Coming from C# or Go? Start with [Ownership and linear types for beginners](learn/ownership/README.md) ([русская версия](learn/ownership/ru/README.md)). No Rust or type-theory background is required.

## What is available today?

The first release, [0.1.0](https://github.com/AlexeyShirshov/kolt-lang/releases/tag/v0.1.0), ships the inherited Kotlin-to-.NET toolchain. Ownership, linear types and lifetime guarantees described in the course are learning concepts and future Kolt goals, **not production features of this release**. See the [supported features](user/supported-features.md) for the inherited compiler and the [roadmap](kolt/roadmap.md) for planned work.

## Reading the docs

- Tutorials teach one idea at a time; reference pages answer precise questions.
- Compiler internals retain existing technical contracts and schemas at their stable paths. They are for contributors, not a language-learning sequence.
- Proposed features and experiments must be labeled. Do not treat a roadmap, prototype or upstream feature description as a released guarantee.

[Project repository](https://github.com/AlexeyShirshov/kolt-lang) · [Releases](https://github.com/AlexeyShirshov/kolt-lang/releases)
