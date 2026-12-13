# Getting started

[Documentation home](../README.md)

## Run your first Kolt program

Kolt's published first release is [0.1.0](https://github.com/AlexeyShirshov/kolt-lang/releases/tag/v0.1.0). It uses the inherited Kotlin frontend and produces .NET assemblies. The new frontend and ownership checks are development work, not features of 0.1.0.

Install the .NET 10 SDK and a compatible Java runtime on the build machine. JDK 25 is the version used to build and validate the first release. Check both:

```sh
dotnet --version
java -version
```

Java is needed for compilation with the released frontend, not for running the emitted .NET assembly.

This reproducible example pins the first published template. For newer releases, select the matching version from [GitHub Releases](https://github.com/AlexeyShirshov/kolt-lang/releases). Create a project in a directory that can restore packages from nuget.org:

```sh
dotnet new install Kolt.Templates@0.1.0
dotnet new kolt-cli -o hello
cd hello
dotnet run
```

You should see a greeting. The template provides a .NET project and a Kolt source file; its SDK pin selects the matching compiler packages. Open the generated source and try changing the greeting:

```kotlin
fun main() {
    println("Hello from Kolt!")
}
```

Then run `dotnet run` again. Use `dotnet build -c Release` to build an optimized application.

If restore fails, check your NuGet sources, package source mapping and the template's SDK version. See the [published packages and release notes](https://github.com/AlexeyShirshov/kolt-lang/releases/tag/v0.1.0). These commands are the released-template workflow; they are not a fresh isolated consumer-smoke result.

## Where next?

- [Ownership and linear types for beginners](../learn/ownership/README.md) — why Kolt is pursuing checked resource management.
- [.NET interoperability](../user/using-dotnet-from-kotlin.md) — call ordinary .NET APIs from the inherited frontend.
- [Supported features](../user/supported-features.md) — what the inherited compiler supports and its limitations.
- [Detailed SDK and local-feed build guide](../user/getting-started.md) — advanced build, debugging, multiplatform and source-checkout settings. Its branch-version examples are for development packages, not necessarily the published version.

Building the compiler itself? Start with the [contributor and build guide](../project/README.md).
