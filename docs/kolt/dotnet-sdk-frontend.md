# Opt in to the .NET frontend

Set the frontend in an SDK project that uses the matching Kolt SDK, Toolchain
and Stdlib packages. Use the same package version for the entire build.

```xml
<Project Sdk="Kolt.Sdk/0.2.0">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <OutputType>Exe</OutputType>
    <KoltFrontend>DotNet</KoltFrontend>
  </PropertyGroup>
</Project>
```

For example, save `fun main() { println(42) }` as `Main.kolt`, restore the
matching packages and run `dotnet run`. Use `Kotlin` or omit `KoltFrontend`
to keep the inherited JVM compiler. Other selector values are configuration
errors. The .NET mode does not switch to the JVM compiler on an error.

This mode uses the [Kolt-authored semantic core](../../src/compiler/semantic-core/README.md)
for its bounded executable subset. That includes top-level functions,
primitive values, conditionals and loops, bounded `IntArray` operations,
explicit imports of supported declarations and supported calls through exact
target CLR references. It does not support the full Kotlin language,
ownership markers, Kotlin compiler plugins or common-source compilation.
The frontend reports unsupported source with diagnostics. Its bridge emits
BIR for the existing CLR lowering and emitter.

## Produce and test the packages

With the repository's .NET SDK and JDK 25 available, run `make pack` from the
checkout root. The JVM-based stage-0 toolchain builds the Kolt-authored
component and the matching reference and runtime standard libraries. The
Toolchain package carries the built semantic component, parser and runtime
dependencies; consumers do not regenerate the parser or bootstrap stdlib.

In a .NET 10 environment with no Java, use
`bash tests/packaged-sdk/dotnet-frontend.sh build/nuget-feed 0.2.0` with this
feed. The script creates an isolated restore directory and tests successful
cross-project compilation, execution and a source-located refusal.

This is a compiler that runs on .NET, not a JVM-free source build, full
self-hosting or deployment of production ownership checking. Replacing the
JVM default needs supported-language and compatibility coverage, equivalent
package consumers, and correctness and execution/allocation parity gates.
Removing the stdlib bootstrap also needs a reproducible build of the
matching reference and runtime libraries without JVM-generated inputs.
