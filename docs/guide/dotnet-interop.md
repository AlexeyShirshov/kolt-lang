# Calling .NET libraries

The inherited Kolt frontend lets source code call referenced .NET assemblies using Kotlin-derived syntax. This is ordinary managed interoperability; it does not yet establish checked ownership or nonescape contracts.

```kotlin
import System.Text.StringBuilder

fun main() {
    val builder = StringBuilder()
    builder.Append("Hello ")
    builder.Append("from .NET")
    println(builder.ToString())
}
```

.NET members usually retain their CLR names. Reference assemblies selected by the SDK determine which types and methods can be used. Add project or package references to use additional libraries.

For events, delegates, generics, by-reference parameters and native calls, see the [detailed interop reference](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/user/using-dotnet-from-kotlin.md) and [support matrix](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/user/supported-features.md).

The planned safety boundary is discussed in [lesson 7](ownership/07-api-design.md).
