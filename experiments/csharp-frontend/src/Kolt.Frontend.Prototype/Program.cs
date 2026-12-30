using Microsoft.CodeAnalysis;

namespace Kolt.Frontend.Prototype;

internal static class Program
{
    private static int Main(string[] args)
    {
        if (args.Length == 0)
        {
            PrintUsage();
            return 2;
        }

        return args[0] switch
        {
            "compile" => CompileCommand(args.AsSpan(1).ToArray()),
            "parse" => ParseCommand(args.AsSpan(1).ToArray()),
            _ => FailUsage($"unknown command '{args[0]}'"),
        };
    }

    private static int CompileCommand(string[] args)
    {
        string? input = null;
        string? birPath = null;
        string? stdlibRef = null;
        string? fileClass = null;

        for (var i = 0; i < args.Length; i++)
        {
            switch (args[i])
            {
                case "--bir" when i + 1 < args.Length:
                    birPath = args[++i];
                    break;
                case "--stdlib-ref" when i + 1 < args.Length:
                    stdlibRef = args[++i];
                    break;
                case "--file-class" when i + 1 < args.Length:
                    fileClass = args[++i];
                    break;
                default:
                    if (args[i].StartsWith("-", StringComparison.Ordinal) || input != null)
                    {
                        return FailUsage($"unexpected argument '{args[i]}'");
                    }
                    input = args[i];
                    break;
            }
        }

        if (input == null || birPath == null || stdlibRef == null)
        {
            return FailUsage("compile requires <input.kt> --bir <out.bir.json> --stdlib-ref <dll> [--file-class <name>]");
        }
        if (!File.Exists(input))
        {
            Console.Error.WriteLine($"error: input file not found: {input}");
            return 1;
        }

        fileClass ??= Path.GetFileNameWithoutExtension(input) + "Kt";
        var sourceText = File.ReadAllText(input);
        var result = Frontend.Compile(sourceText, input, fileClass, stdlibRef);
        PrintDiagnostics(result.Diagnostics, input);
        if (!result.Success || result.BirJson == null || result.Diagnostics.Any(d => d.Severity == DiagnosticSeverity.Error))
        {
            return 1;
        }

        var directory = Path.GetDirectoryName(birPath);
        if (!string.IsNullOrEmpty(directory))
        {
            Directory.CreateDirectory(directory);
        }
        File.WriteAllText(birPath, result.BirJson);
        return 0;
    }

    private static int ParseCommand(string[] args)
    {
        string? input = null;
        foreach (var arg in args)
        {
            if (arg.StartsWith("-", StringComparison.Ordinal) || input != null)
            {
                return FailUsage("parse requires <input.kt>");
            }
            input = arg;
        }
        if (input == null)
        {
            return FailUsage("parse requires <input.kt>");
        }
        if (!File.Exists(input))
        {
            Console.Error.WriteLine($"error: input file not found: {input}");
            return 1;
        }

        var result = Frontend.Parse(File.ReadAllText(input), input);
        PrintDiagnostics(result.Diagnostics, input);
        if (result.SourceFileAst != null)
        {
            foreach (var fn in result.SourceFileAst.Functions)
            {
                Console.WriteLine(OutlineFunction(fn));
            }
        }
        return result.Diagnostics.Any(d => d.Severity == DiagnosticSeverity.Error) ? 1 : 0;
    }

    private static string OutlineFunction(FunctionDecl fn)
    {
        var pars = string.Join(", ", fn.Params.Select(p =>
            p.Ownership == Ownership.None
                ? $"{p.Name}: {p.TypeName}"
                : $"{p.Ownership.ToString().ToLowerInvariant()} {p.Name}: {p.TypeName}"));
        var bodyKind = fn.IsExpressionBody ? " = <expr>" : " { ... }";
        return $"fun {fn.Name}({pars}): {fn.ReturnTypeName}{bodyKind}";
    }

    private static void PrintDiagnostics(IEnumerable<Diagnostic> diagnostics, string fallbackPath)
    {
        foreach (var diagnostic in diagnostics)
        {
            var lineSpan = diagnostic.Location.GetLineSpan();
            var path = string.IsNullOrEmpty(lineSpan.Path) ? fallbackPath : lineSpan.Path;
            var line = lineSpan.StartLinePosition.Line + 1;
            var col = lineSpan.StartLinePosition.Character + 1;
            var severity = diagnostic.Severity == DiagnosticSeverity.Error ? "error" : "warning";
            Console.Error.WriteLine($"{path}({line},{col}): {severity} {diagnostic.Id}: {diagnostic.GetMessage()}");
        }
    }

    private static int FailUsage(string message)
    {
        Console.Error.WriteLine($"error: {message}");
        PrintUsage();
        return 2;
    }

    private static void PrintUsage()
    {
        Console.Error.WriteLine("usage:");
        Console.Error.WriteLine("  compile <input.kt> --bir <out.bir.json> --stdlib-ref <dll> [--file-class <name>]");
        Console.Error.WriteLine("  parse <input.kt>");
    }
}
