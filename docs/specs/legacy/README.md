# Legacy Kotlin/CLR contracts

[Specifications](../README.md)

These are inherited DotKt contracts required by the currently supported Kotlin/JVM frontend and its libraries. They do not specify future Kolt language semantics.

| Document | Retention reason |
|---|---|
| [Kotlin/CLR semantics](kotlin-clr-semantics.md) | Reference for the existing compiler, legacy test corpus and intentional deviations. |
| [DLL-to-KLIB projection](dll2klib.md) | Required by the legacy frontend. The new frontend uses direct target-aware CLR metadata. |
| [Frontend upgrade playbook](frontend-upgrade.md) | Maintains the pinned Kotlin frontend until retirement. |
| [Coroutine ABI and implementation](coroutines.md) | Existing suspend/Task boundary and library behavior; not a decision to retain Kotlin coroutine semantics in the new language. |
| [Multiplatform SDK](multiplatform-sdk.md) | Existing expect/actual and build contract; not a requirement for the new frontend. |

Keep these contracts synchronized with the supported path. Remove a contract only when its corresponding implementation, packages, and tests are retired or replaced under an explicit migration decision. Shared metadata, lowering and representation contracts remain in [compiler](../compiler/README.md).
