# SDK usage and build options

[Documentation home](../README.md) · [Quickstart for published packages](../getting-started/01-installation.md) · [Reference](../reference/index.md)

This is the detailed guide to the inherited Kotlin/CLR SDK, including the local-feed workflow for this development checkout. It is not a prerequisite for learning ownership. The current compiler produces ordinary .NET assemblies; the new frontend and checked-resource semantics are development work.

Related reference pages:

- [Using .NET from Kotlin](using-dotnet-from-kotlin.md) — `import System.X` and everything interop.
- [Kotlin on the CLR — what's different](kotlin-on-clr-differences.md) — the friendly tour of
  deviations from Kotlin/JVM.
- [Supported features](supported-features.md) — the scannable ✅/🚧/❌ matrix.

## 1. Prerequisites

- Use the **.NET 10 SDK** for `net10.0`. The inherited SDK also supports
  the **.NET 11 SDK** for `net11.0`.
  Both target families support platform qualifiers such as `-windows`. For either target,
  the compiler tools need a **.NET 10 runtime (10.0.12 or later in the 10.0 line)** on the
  build machine (`dotnet --list-runtimes`). A `net11.0` app itself runs on .NET 11.
- **A compatible Java runtime** (`java -version`). JDK 25 is used by the current build and CI.
  The inherited Kolt frontend (`koltc`) runs on the JVM, so Java is required to *build*
  a project with this frontend. Java is not required to *run* the emitted .NET assembly.
  By default the launcher uses `JAVA_HOME`, or `java` on `PATH` if no home is set.
  To select an installed runtime for just the compiler, set the MSBuild property `KoltJavaHome`
  to its home directory (for example, `dotnet build -p:KoltJavaHome="/opt/jdk-25"`).
  An empty property leaves the launcher's environment unchanged. The SDK does not download a runtime.

## 2. Install

Kolt ships as five NuGet packages:

| Package | What it is |
|---|---|
| `Kolt.Sdk` | the MSBuild project SDK — `<Project Sdk="Kolt.Sdk">` is all a project needs |
| `Kolt.Sdk.Mpp` | the SDK for multiplatform projects using `expect`/`actual` in one CLR compilation |
| `Kolt.Toolchain` | the compiler pipeline (build-time only; pulled in automatically by the Sdk) |
| `Kolt.Stdlib` | the Kotlin standard library compiled for the CLR |
| `Kolt.Templates` | `dotnet new` project templates |

The first release is published on nuget.org. For published packages, follow the [short installation guide](../getting-started/01-installation.md).

The remaining examples in this document pin the version of this development checkout. To use an unreleased version, build matching packages with `make pack`; they land in `build/nuget-feed`. Use the local source below instead of mixing those packages with a published version.

For the examples below, create a workspace directory and save this `NuGet.Config` at its root.
The projects created inside it inherit the package sources. For an existing solution, add the
Kolt source to its NuGet configuration without removing sources it already needs.

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <packageSources>
    <clear />
    <add key="kolt" value="<path-to-kolt-checkout>/build/nuget-feed" />
    <add key="nuget.org" value="https://api.nuget.org/v3/index.json" />
  </packageSources>
  <packageSourceMapping>
    <packageSource key="kolt">
      <package pattern="Kolt.*" />
    </packageSource>
    <packageSource key="nuget.org">
      <package pattern="*" />
    </packageSource>
  </packageSourceMapping>
</configuration>
```

From that workspace, install the templates. **Pin the version** to select a known toolchain
across feed updates:

```bash
dotnet new install Kolt.Templates@0.2.0 --nuget-source <path-to-kolt-checkout>/build/nuget-feed
```

The template install's source argument does not configure package restore for generated projects;
keep the `NuGet.Config` above in place.

## 3. Hello world

```bash
dotnet new kolt-cli -o hello
cd hello
dotnet run
# Hello, World, from Kolt — Kotlin on .NET!
```

The template generates two files: `hello.csproj` and `Program.kolt`. The project uses
`Kolt.Sdk`, so the `.csproj` extension does not make it a C# compilation. The project file:

```xml
<Project Sdk="Kolt.Sdk/0.2.0">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
  </PropertyGroup>
</Project>
```

And `Program.kolt`:

```kotlin
fun main(args: Array<String>) {
    val who = args.firstOrNull() ?: "World"
    println("Hello, $who, from Kolt — Kotlin on .NET!")
}
```

Authored `.kolt` and `.kt` files under the project directory are included by the SDK (like `.cs` in a C#
project). There is no required Kotlin-specific configuration.

### Multiplatform (`expect`/`actual`)

From the workspace root again, use `kolt-mpp` for a Kotlin multiplatform project with a common
`expect` fragment under `common/` and a CLR `actual` fragment under `clr/`:

```bash
dotnet new kolt-mpp -o hello-mpp
cd hello-mpp
dotnet run
# Hello, World, from a Kolt multiplatform app on .NET!
```

It uses `<Project Sdk="Kolt.Sdk.Mpp">` and ships a `global.json` next to the project. The
`global.json` is **required**: the MPP SDK imports the base `Kolt.Sdk` through a version-less
nested import, and the NuGet MSBuild-SDK resolver reads that nested SDK's version *only* from
`global.json`'s `msbuild-sdks` map — so both `Kolt.Sdk.Mpp` and `Kolt.Sdk` are pinned there. The
template generates it for you, so the project builds out of the box.

## 4. Build and run

```bash
dotnet build        # compile only
dotnet run          # compile + run
```

The SDK tracks source-file edits in MSBuild's up-to-date checks. Editor project and launch support
vary; `dotnet build` and `dotnet run` do not depend on that integration. A C# project can
reference the output assembly directly via `<ProjectReference>`.

The SDK caches up to 256 KLIB ZIP readers per compilation to avoid repeatedly opening the
CLR reference libraries. Set `KoltKlibZipFileAccessorCacheLimit` to adjust this bound, or `0` to
disable caching. Direct `koltc` invocation retains Kotlin's upstream default of 64 and accepts
`-Xklib-zip-file-accessor-cache-limit`. Projects with more than 256 reference KLIBs can raise
the SDK bound to avoid cache churn.

Intermediate BIR and CIR default to JSON for inspection. Use
`dotnet build -p:KoltBirFormat=msgpack` for direct typed MessagePack transport
from koltc to bir2cir; this output choice recompiles Kotlin when it changes.
Direct koltc invocations use `-P plugin:kolt:bir-format=json|msgpack`, including
inside standard Kotlin argument files.

Use `dotnet build -p:KoltCirFormat=msgpack`
to use direct typed MessagePack transport between bir2cir and ilemit. Switching formats
reruns lowering/emission without recompiling unchanged Kotlin; generated program semantics
are unchanged. Direct bir2cir invocations accept `--cir-format=json|msgpack`.

`Optimize` controls the emitted assembly's JIT optimization policy. The normal SDK defaults are
`false` for Debug and `true` for Release; explicit overrides such as
`dotnet build -c Release -p:Optimize=false` are honored. Unoptimized output carries
`DebuggableAttribute` with JIT tracking and optimization suppression, without advertising Edit and
Continue. `DebugSymbols` and `DebugType` do not choose the optimization policy.

The inherited SDK normally emits a Portable PDB next to the Kotlin DLL. Use the
matching pair and the original `.kt` files to set a line breakpoint on an executable Kotlin statement in a .NET
debugger. Set `DebugType=none` to omit the PDB; `DebugType=portable` also works with
`Optimize=true`. The SDK supports external Portable PDBs, not embedded PDBs.

If VS Code does not find a launch target for a `.ktproj`, use a
[`coreclr` launch configuration](https://code.visualstudio.com/docs/csharp/debugger-settings)
with `program` pointing to the built DLL. The Kotlin editor's JVM Run/Debug action is not a
substitute for launching the .NET debugger.

Basic breakpoint binding and step-over were tested with NetCoreDbg 3.2.0-1092 on Linux and
.NET 10.0.12. Optimized code may step differently. Inlined code within one build retains its
original document, but breakpoint binding and stepping around multi-document methods depend on
the debugger. Code inlined from another assembly does not carry the producer's source paths into
the consumer's PDB. Ordinary Kotlin locals that have an actual IL slot are exposed by their
source names within their lexical ranges, including same-build inline locals. Generated
temporaries are not exposed as source locals. Captured cells, coroutine-spilled locals, and
locals eliminated by compilation are not reconstructed. Kotlin expression evaluation,
coroutine logical stepping, SourceLink, and Edit and Continue are not provided.

### Kotlin compiler plugins

Register a JVM compiler plugin in a Kotlin project:

```xml
<ItemGroup>
  <KoltCompilerPlugin Include="tools/my-plugin.jar" />
  <KoltCompilerPluginOption Include="com.example.plugin:mode" Value="full" />
</ItemGroup>
```

This is equivalent to passing `-Xplugin=tools/my-plugin.jar -P plugin:com.example.plugin:mode=full`
to `koltc`. FIR declarations and IR transformations run in the compiler JVM before Kolt
emits BIR. Use trusted JARs built for the embedded Kotlin compiler version; a plugin that
requires the Kotlin/JVM backend or a JVM runtime library is not automatically CLR-compatible.
The JAR is a build input, not a runtime dependency of your application.

A NuGet package can ship its JAR under `tools/` and register these items in
`build/<PackageId>.props`. Use a path relative to the import, for example
`Include="$(MSBuildThisFileDirectory)../tools/my-plugin.jar"`. Use
`buildTransitive/<PackageId>.props` instead only when projects referencing the
package indirectly should also execute that plugin. Requests for the same absolute JAR
path are loaded once. Options retain declaration order and repetitions; each plugin
decides which options may repeat. Changing or removing a registration, option, or
JAR content invalidates Kotlin compilation.

Visual Studio checks file timestamps before invoking MSBuild. If plugin tooling
can replace a JAR while preserving its timestamp, set
`<DisableFastUpToDateCheck>true</DisableFastUpToDateCheck>` in the project
so Build/F5 runs the same content check as `dotnet build`.

### Reference assemblies and native resources

Set `ProduceReferenceAssembly=true` to also
emit a declaration-only reference DLL for project-reference compilation. It preserves signatures,
generic constraints and Kotlin metadata so C# and Kotlin consumers can compile against it. The
implementation DLL is still used at runtime; the reference DLL is not a runnable artifact and
does not have its own PDB. The default remains implementation-only.

See [Windows application manifests](../reference/application-manifest.md) for `ApplicationManifest`, native
resources and assembly-version settings.

## 5. Working in the Kolt repository itself (contributors)

If you have the source repo rather than the NuGet packages:

```bash
make help                      # list all targets
make all                       # build the full toolchain + stdlib
make dev SRC=path/to/Foo.kt RUN=1 # compile + run one Kotlin file through the pipeline
make verify                    # run all compiler, IR, MSBuild, roundtrip, and package gates
make pack                      # produce the NuGet packages into a local feed
```

(`./scripts/kolt.sh --run path/to/Foo.kt` is the underlying one-shot wrapper. Omit `RUN=1` from
`make dev` to compile without running.)

Release libraries may compress sufficiently large compiler metadata attributes with raw DEFLATE;
Debug builds retain uncompressed metadata, and both can consume either form. Repository stdlib
helpers default to Debug; set `KOLT_BUILD_CONFIGURATION=Release` to select Release metadata emission.
Packaging and canonical verification default their produced stdlib to Release and include
that setting in artifact fingerprints. This setting is independent of the compiler tools' build mode.
