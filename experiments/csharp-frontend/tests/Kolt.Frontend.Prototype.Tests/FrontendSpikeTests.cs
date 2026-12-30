using System.Diagnostics;
using System.Text.Json;
using Microsoft.CodeAnalysis;
using Xunit;

namespace Kolt.Frontend.Prototype.Tests;

public sealed class FrontendSpikeTests
{
    // ---------- parse ----------

    [Fact]
    public void Parse_FibSample_NoDiagnostics_AstShape()
    {
        var source = ReadSample("Fib.kt");
        var result = Frontend.Parse(source, "Fib.kt");

        Assert.Empty(result.Diagnostics);
        Assert.NotNull(result.SourceFileAst);
        Assert.Equal(2, result.SourceFileAst.Functions.Count);

        var fib = result.SourceFileAst.Functions.Single(f => f.Name == "fib");
        Assert.Equal("Int", fib.ReturnTypeName);
        Assert.Single(fib.Params);
        Assert.Equal("n", fib.Params[0].Name);
        Assert.Equal("Int", fib.Params[0].TypeName);
        Assert.False(fib.IsExpressionBody);

        var main = result.SourceFileAst.Functions.Single(f => f.Name == "main");
        Assert.Empty(main.Params);
        Assert.Equal("Unit", main.ReturnTypeName);
    }

    [Fact]
    public void Parse_OwnershipSyntax_AstCarriesModifiers()
    {
        var source = ReadSample("OwnershipSyntax.kt");
        var result = Frontend.Parse(source, "OwnershipSyntax.kt");

        Assert.Empty(result.Diagnostics);
        Assert.NotNull(result.SourceFileAst);
        var combine = result.SourceFileAst.Functions.Single(f => f.Name == "combine");
        Assert.Equal(Ownership.Move, combine.Params[0].Ownership);
        Assert.Equal(Ownership.Borrow, combine.Params[1].Ownership);

        var localT = Assert.IsType<LocalDecl>(combine.Body[0]);
        Assert.Equal("t", localT.Name);
        Assert.Equal(Ownership.Owned, localT.Ownership);
        Assert.False(localT.IsVar);

        var localU = Assert.IsType<LocalDecl>(combine.Body[1]);
        Assert.Equal("u", localU.Name);
        Assert.Equal(Ownership.Borrow, localU.Ownership);
        Assert.True(localU.IsVar);
    }

    [Fact]
    public void Parse_Malformed_ProducesSpannedDiagnostic()
    {
        const string source = "fun main( {\n";
        var result = Frontend.Parse(source, "Bad.kt");

        Assert.Null(result.SourceFileAst);
        var error = result.Diagnostics.FirstOrDefault(d => d.Severity == DiagnosticSeverity.Error);
        Assert.NotNull(error);
        var span = error.Location.SourceSpan;
        Assert.True(span.Start >= 0 && span.Start + span.Length <= source.Length,
            $"span {span} is outside the source text of length {source.Length}");
        Assert.True(error.Location.GetLineSpan().StartLinePosition.Line >= 0);
    }

    // ---------- bind ----------

    [Fact]
    public void Bind_UnknownName_ErrorWithSpan()
    {
        const string source = "fun f(): Int { return x }\n";
        var result = Frontend.Compile(source, "Test.kt", "TestKt", stdlibRefPath: null);

        Assert.False(result.Success);
        Assert.Null(result.BirJson);
        var error = Assert.Single(result.Diagnostics.Where(d => d.Severity == DiagnosticSeverity.Error));
        Assert.Equal("KSP0003", error.Id);
        AssertSpanInside(error, source);
    }

    [Fact]
    public void Bind_TypeMismatch_IntPlusBoolean_Error()
    {
        const string source = "fun f(a: Int, b: Boolean): Int { return a + b }\n";
        var result = Frontend.Compile(source, "Test.kt", "TestKt", stdlibRefPath: null);

        Assert.False(result.Success);
        Assert.Null(result.BirJson);
        Assert.Contains(result.Diagnostics, d =>
            d.Severity == DiagnosticSeverity.Error && d.Id == "KSP0004");
        Assert.All(result.Diagnostics.Where(d => d.Severity == DiagnosticSeverity.Error),
            d => AssertSpanInside(d, source));
    }

    [Fact]
    public void Bind_UnknownFunction_Error()
    {
        const string source = "fun f(): Int { return nosuch(1) }\n";
        var result = Frontend.Compile(source, "Test.kt", "TestKt", stdlibRefPath: null);

        Assert.False(result.Success);
        Assert.Contains(result.Diagnostics, d =>
            d.Severity == DiagnosticSeverity.Error && d.Id == "KSP0003");
    }

    [Fact]
    public void Bind_AssignToVal_Error()
    {
        const string source = "fun main() { val x = 1\n x = 2 }\n";
        var result = Frontend.Compile(source, "Test.kt", "TestKt", stdlibRefPath: null);

        Assert.False(result.Success);
        Assert.Contains(result.Diagnostics, d =>
            d.Severity == DiagnosticSeverity.Error && d.Id == "KSP0006");
    }

    // ---------- emit ----------

    [Fact]
    public void EmitBir_FibSample_ContainsEntryPointOwnDeclarationIdsAndPrintln()
    {
        var stdlibRef = FindStdlibRef();
        if (stdlibRef == null)
        {
            Skip("stdlib reference assembly not found (clr-stdlib/dll/Kolt.Private.Stdlib.dll); set KOLT_SPIKE_STDLIB_REF");
        }

        var source = ReadSample("Fib.kt");
        var result = Frontend.Compile(source, "Fib.kt", "FibKt", stdlibRef);
        Assert.True(result.Success,
            "compile failed: " + string.Join("; ", result.Diagnostics.Select(d => d.GetMessage())));
        Assert.False(string.IsNullOrEmpty(result.BirJson));

        using var document = JsonDocument.Parse(result.BirJson!);
        var methods = document.RootElement.GetProperty("methods");
        var main = methods.EnumerateArray().Single(m => m.GetProperty("name").GetString() == "main");
        Assert.True(main.GetProperty("entryPoint").GetBoolean());

        var fibCalls = CollectCallStatics(document.RootElement)
            .Where(c => c.TryGetProperty("method", out var m) && m.GetString() == "fib")
            .ToList();
        Assert.NotEmpty(fibCalls);
        Assert.All(fibCalls, c =>
            Assert.False(string.IsNullOrEmpty(c.GetProperty("declarationId").GetString())));

        var printlnCalls = CollectCallStatics(document.RootElement)
            .Where(c => c.TryGetProperty("method", out var m) && m.GetString() == "println")
            .ToList();
        Assert.Single(printlnCalls);
        Assert.StartsWith("kolt-declaration-v1:", printlnCalls[0].GetProperty("declarationId").GetString());
    }

    // ---------- end to end ----------

    [Fact]
    public void E2E_FibSample_Prints55()
    {
        var buildDir = FindBuildArtifactsDir();
        if (buildDir == null)
        {
            Skip("build artifacts (bir2cir-bin/ilemit-bin/clr-stdlib/clr-stdlib-rt) not found in any ancestor of the test base directory");
        }

        var bir2cirDll = Path.Combine(buildDir, "bir2cir-bin", "bir2cir.dll");
        var ilemitDll = Path.Combine(buildDir, "ilemit-bin", "ilemit.dll");
        var stdlibRef = Path.Combine(buildDir, "clr-stdlib", "dll", "Kolt.Private.Stdlib.dll");
        var stdlibRt = Path.Combine(buildDir, "clr-stdlib-rt", "dll", "Kolt.Stdlib.dll");
        var frameworkRefs = FrameworkRefsJoined();
        var dotnet = ResolveDotnet();

        var tempRoot = Path.Combine(Path.GetTempPath(), $"kolt-spike-e2e-{Guid.NewGuid():N}");
        var cirDir = Path.Combine(tempRoot, "cir");
        var outDir = Path.Combine(tempRoot, "out");
        Directory.CreateDirectory(cirDir);
        Directory.CreateDirectory(outDir);
        try
        {
            var source = ReadSample("Fib.kt");
            var compiled = Frontend.Compile(source, "Fib.kt", "FibKt", stdlibRef);
            Assert.True(compiled.Success,
                "frontend compile failed: " + string.Join("; ", compiled.Diagnostics.Select(d => d.GetMessage())));
            var birPath = Path.Combine(tempRoot, "Fib.bir.json");
            File.WriteAllText(birPath, compiled.BirJson!);

            var bir2cir = RunProcess(dotnet,
                new[] { bir2cirDll, cirDir, "--compile-refs", $"{frameworkRefs};{stdlibRef};{stdlibRt}", birPath });
            Assert.True(bir2cir.ExitCode == 0,
                $"bir2cir exited {bir2cir.ExitCode}\nstdout:\n{bir2cir.Stdout}\nstderr:\n{bir2cir.Stderr}");

            var cirFiles = Directory.GetFiles(cirDir, "*.cir.json").OrderBy(p => p, StringComparer.Ordinal).ToArray();
            Assert.NotEmpty(cirFiles);

            var ilemitArgs = new List<string>
            {
                ilemitDll, outDir, "E2EFib",
                "--compile-refs", $"{frameworkRefs};{stdlibRt}",
                "--runtime-refs", stdlibRt,
                "--target-framework-moniker", ".NETCoreApp,Version=v10.0",
            };
            ilemitArgs.AddRange(cirFiles);
            var ilemit = RunProcess(dotnet, ilemitArgs.ToArray());
            Assert.True(ilemit.ExitCode == 0,
                $"ilemit exited {ilemit.ExitCode}\nstdout:\n{ilemit.Stdout}\nstderr:\n{ilemit.Stderr}");

            File.Copy(stdlibRt, Path.Combine(outDir, "Kolt.Stdlib.dll"), overwrite: true);
            File.WriteAllText(Path.Combine(outDir, "E2EFib.runtimeconfig.json"),
                """{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}""");

            var run = RunProcess(dotnet, new[] { "E2EFib.dll" }, workingDirectory: outDir);
            Assert.True(run.ExitCode == 0,
                $"E2EFib.dll exited {run.ExitCode}\nstdout:\n{run.Stdout}\nstderr:\n{run.Stderr}");
            Assert.Equal("55", run.Stdout.Trim());
        }
        finally
        {
            try { Directory.Delete(tempRoot, recursive: true); }
            catch { /* best-effort temp cleanup */ }
        }
    }

    // ---------- helpers ----------

    // xUnit 2.9.3 has no public Assert.Skip (its SkipException ctor is internal), so
    // construct it reflectively to get a genuine skipped test with a reason message.
    private static void Skip(string reason)
    {
        var ctor = typeof(Xunit.Sdk.SkipException).GetConstructors(
            System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)
            .First(c => c.GetParameters().Length == 1);
        throw (Exception)ctor.Invoke(new object[] { reason })!;
    }

    private static void AssertSpanInside(Diagnostic diagnostic, string source)
    {
        var span = diagnostic.Location.SourceSpan;
        Assert.True(span.Start >= 0 && span.Start + span.Length <= source.Length,
            $"{diagnostic.Id} span {span} is outside source of length {source.Length}");
    }

    private static IEnumerable<JsonElement> CollectCallStatics(JsonElement element)
    {
        if (element.ValueKind == JsonValueKind.Object
            && element.TryGetProperty("k", out var kind)
            && kind.ValueKind == JsonValueKind.String
            && kind.GetString() == "callStatic")
        {
            yield return element;
        }
        if (element.ValueKind == JsonValueKind.Object)
        {
            foreach (var property in element.EnumerateObject())
            {
                foreach (var nested in CollectCallStatics(property.Value))
                {
                    yield return nested;
                }
            }
        }
        else if (element.ValueKind == JsonValueKind.Array)
        {
            foreach (var item in element.EnumerateArray())
            {
                foreach (var nested in CollectCallStatics(item))
                {
                    yield return nested;
                }
            }
        }
    }

    private static string ReadSample(string fileName)
    {
        var path = FindAncestorFile(Path.Combine("samples", fileName))
            ?? throw new InvalidOperationException($"sample '{fileName}' not found above {AppContext.BaseDirectory}");
        return File.ReadAllText(path);
    }

    private static string? FindAncestorFile(string relativePath)
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null)
        {
            var candidate = Path.Combine(dir.FullName, relativePath);
            if (File.Exists(candidate))
            {
                return candidate;
            }
            dir = dir.Parent;
        }
        return null;
    }

    private static string? FindStdlibRef()
    {
        var env = Environment.GetEnvironmentVariable("KOLT_SPIKE_STDLIB_REF");
        if (!string.IsNullOrWhiteSpace(env) && File.Exists(env))
        {
            return env;
        }
        return FindAncestorFile(Path.Combine("clr-stdlib", "dll", "Kolt.Private.Stdlib.dll"));
    }

    private static string? FindBuildArtifactsDir()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null)
        {
            bool Has(string relative) => File.Exists(Path.Combine(dir.FullName, relative));
            if (Has(Path.Combine("bir2cir-bin", "bir2cir.dll"))
                && Has(Path.Combine("ilemit-bin", "ilemit.dll"))
                && Has(Path.Combine("clr-stdlib", "dll", "Kolt.Private.Stdlib.dll"))
                && Has(Path.Combine("clr-stdlib-rt", "dll", "Kolt.Stdlib.dll")))
            {
                return dir.FullName;
            }
            dir = dir.Parent;
        }
        return null;
    }

    private static string FrameworkRefsJoined()
    {
        var refDir = FindFrameworkRefDir()
            ?? throw new InvalidOperationException(
                "could not locate Microsoft.NETCore.App.Ref net10.0 ref pack (set KOLT_SPIKE_REFPACK)");
        var dlls = Directory.GetFiles(refDir, "*.dll").OrderBy(p => p, StringComparer.Ordinal);
        return string.Join(";", dlls);
    }

    private static string? FindFrameworkRefDir()
    {
        var envDir = Environment.GetEnvironmentVariable("KOLT_SPIKE_REFPACK");
        if (!string.IsNullOrWhiteSpace(envDir) && Directory.Exists(envDir))
        {
            return envDir;
        }

        var roots = new List<string>();
        void Add(string? root)
        {
            if (!string.IsNullOrWhiteSpace(root) && !roots.Contains(root))
            {
                roots.Add(root);
            }
        }
        Add(Environment.GetEnvironmentVariable("DOTNET_ROOT"));
        foreach (var entry in (Environment.GetEnvironmentVariable("PATH") ?? string.Empty)
                     .Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries))
        {
            if (File.Exists(Path.Combine(entry, "dotnet")) || File.Exists(Path.Combine(entry, "dotnet.exe")))
            {
                Add(entry);
            }
        }
        var home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        if (!string.IsNullOrEmpty(home))
        {
            Add(Path.Combine(home, ".dotnet"));
        }
        Add("/usr/share/dotnet");
        Add("/usr/lib/dotnet");

        string? bestDir = null;
        Version? bestVersion = null;
        foreach (var root in roots)
        {
            var packs = Path.Combine(root, "packs", "Microsoft.NETCore.App.Ref");
            if (!Directory.Exists(packs))
            {
                continue;
            }
            foreach (var versionDir in Directory.GetDirectories(packs))
            {
                if (!Version.TryParse(Path.GetFileName(versionDir), out var version) || version.Major != 10)
                {
                    continue;
                }
                var refDir = Path.Combine(versionDir, "ref", "net10.0");
                if (Directory.Exists(refDir) && (bestVersion == null || version > bestVersion))
                {
                    bestVersion = version;
                    bestDir = refDir;
                }
            }
        }
        return bestDir;
    }

    private static string ResolveDotnet()
    {
        foreach (var entry in (Environment.GetEnvironmentVariable("PATH") ?? string.Empty)
                     .Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries))
        {
            var candidate = Path.Combine(entry, "dotnet");
            if (File.Exists(candidate))
            {
                return candidate;
            }
        }
        return "dotnet";
    }

    private sealed record ProcessResult(int ExitCode, string Stdout, string Stderr);

    private static ProcessResult RunProcess(string fileName, IReadOnlyList<string> arguments, string? workingDirectory = null)
    {
        var startInfo = new ProcessStartInfo
        {
            FileName = fileName,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            WorkingDirectory = workingDirectory ?? AppContext.BaseDirectory,
        };
        foreach (var argument in arguments)
        {
            startInfo.ArgumentList.Add(argument);
        }
        using var process = Process.Start(startInfo)
            ?? throw new InvalidOperationException($"failed to start process '{fileName}'");
        var stdoutTask = process.StandardOutput.ReadToEndAsync();
        var stderrTask = process.StandardError.ReadToEndAsync();
        if (!process.WaitForExit(milliseconds: 180_000))
        {
            process.Kill(entireProcessTree: true);
            throw new InvalidOperationException($"process '{fileName} {string.Join(" ", arguments)}' timed out after 180s");
        }
        return new ProcessResult(process.ExitCode, stdoutTask.GetAwaiter().GetResult(), stderrTask.GetAwaiter().GetResult());
    }
}
