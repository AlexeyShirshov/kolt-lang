# Technical specifications

[Documentation home](../index.md)

The specifications are for compiler contributors, not introductory reading. The [public guide](../guide/index.md) explains how to use Kolt.

| Section | Contents |
|---|---|
| [Compiler](compiler/README.md) | Shared backend, IR/schema contracts, CLR representation, metadata and build contracts that govern the current compiler. |
| [Language](language/README.md) | Kolt's own language design, specification status and decision process. |
| [Legacy](legacy/README.md) | Kotlin/CLR behavior and transitional DotKt contracts required by the inherited frontend and libraries. |

Existing behavior remains supported while its implementation and tests depend on it. A document's placement in legacy does not authorize deleting code. Conversely, a shared backend contract is not automatically a requirement for the new language. Retire or replace contracts only alongside the corresponding validated implementation changes.

These sections are repository-only; the DocFX site excludes them.
