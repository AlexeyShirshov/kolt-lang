# Installation

Kolt's first [published release](https://github.com/AlexeyShirshov/kolt-lang/releases/tag/v0.1.0) uses the inherited Kotlin frontend and emits ordinary .NET assemblies.

Install the .NET 10 SDK and a compatible Java runtime (JDK 25 is used by the compiler build and CI). Check both:

```sh
dotnet --version
java -version
```

Java is needed to compile with the inherited frontend; compiled programs run on .NET.

Install the templates from NuGet. This example pins the first released version:

```sh
dotnet new install Kolt.Templates@0.1.0
```

For a newer published version, use the version in [Releases](https://github.com/AlexeyShirshov/kolt-lang/releases). The templates select matching compiler packages. Development builds use their own local NuGet feed; do not mix package versions.

Next: [create your first program](02-quickstart.md).
