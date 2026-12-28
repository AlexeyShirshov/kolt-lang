# DotKt and Kotlin/CLR documentation

[Documentation index](../../README.md) · [Technical specifications](../README.md)

Start here to look up behavior of the inherited Kotlin/JVM frontend and its libraries, or to read the original DotKt documentation from before the fork.

## Original DotKt documentation

For the state of the project at the fork point, see the [original DotKt README](dotkt-readme.md) and the [upstream documentation at commit `8789727`](https://github.com/tmyt/dotkt/tree/8789727b89241c08a08bbf16b073495f686dcb1c/docs). The archive describes upstream package names, versions, and commands.

## Guides for the inherited Kolt compiler

Use these guides when building or using Kolt with the Kotlin/JVM frontend:

- [SDK usage and build options](../../user/getting-started.md)
- [Using .NET from Kotlin](../../user/using-dotnet-from-kotlin.md)
- [Kotlin on the CLR: behavioral differences](../../user/kotlin-on-clr-differences.md)
- [Supported language and library features](../../user/supported-features.md)

## Inherited compiler contracts

Use these specifications when maintaining the inherited frontend and libraries:

| Document | Retention reason |
|---|---|
| [Kotlin/CLR semantics](kotlin-clr-semantics.md) | Reference for the existing compiler, legacy test corpus and intentional deviations. |
| [DLL-to-KLIB projection](dll2klib.md) | Required by the legacy frontend. The new frontend uses direct target-aware CLR metadata. |
| [Frontend upgrade playbook](frontend-upgrade.md) | Maintains the pinned Kotlin frontend until retirement. |
| [Coroutine ABI and implementation](coroutines.md) | Existing suspend/Task boundary and library behavior; not a decision to retain Kotlin coroutine semantics in the new language. |
| [Multiplatform SDK](multiplatform-sdk.md) | Existing expect/actual and build contract; not a requirement for the new frontend. |

Keep these contracts synchronized with the supported path. Remove a contract only when its corresponding implementation, packages, and tests are retired or replaced under an explicit migration decision. See [compiler contracts](../compiler/README.md) for shared metadata, lowering, and representation rules, and [Kolt language design](../language/README.md) for proposed Kolt semantics.
