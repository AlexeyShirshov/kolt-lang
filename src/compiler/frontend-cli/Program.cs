using System.Globalization;
using Kolt.Frontend;
using Microsoft.CodeAnalysis;

namespace Kolt.Frontend.Cli;

internal static class Program
{
    private const string Usage =
        """
        usage: kolt-frontend <parse|check> [--dump-ast] <file.kolt>...

          parse       parse the supported .kolt syntax subset
          check       parse and apply executable-path admission (rejects experimental ownership)
          --dump-ast  print the parsed AST as JSON (parse/check recovery trees included)

        Exit codes: 0 = all inputs accepted, 1 = syntax/unsupported/ownership diagnostics,
                    2 = usage or I/O error.
        """;

    public static int Main(string[] args) => Run(args);

    public static int Run(string[] args)
    {
        var dumpAst = args.Contains("--dump-ast", StringComparer.Ordinal);
        var positional = args.Where(argument => !argument.StartsWith("--", StringComparison.Ordinal)).ToArray();
        var unknownFlags = args
            .Where(argument => argument.StartsWith("--", StringComparison.Ordinal) && argument != "--dump-ast")
            .ToArray();

        if (unknownFlags.Length > 0)
        {
            Console.Error.WriteLine($"unknown option '{unknownFlags[0]}'");
            Console.Error.WriteLine(Usage);
            return 2;
        }
        if (positional.Length < 2)
        {
            Console.Error.WriteLine(Usage);
            return 2;
        }

        var command = positional[0];
        if (command is not ("parse" or "check"))
        {
            Console.Error.WriteLine($"unknown command '{command}'");
            Console.Error.WriteLine(Usage);
            return 2;
        }

        var exitCode = 0;
        foreach (var path in positional.Skip(1))
        {
            exitCode = Math.Max(exitCode, RunOne(command, path, dumpAst));
        }
        return exitCode;
    }

    private static int RunOne(string command, string path, bool dumpAst)
    {
        string source;
        try
        {
            source = File.ReadAllText(path);
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            Console.Error.WriteLine($"{path}: cannot read file: {exception.Message}");
            return 2;
        }

        return command == "parse"
            ? Parse(path, source, dumpAst)
            : Check(path, source, dumpAst);
    }

    private static int Parse(string path, string source, bool dumpAst)
    {
        var result = KoltFrontend.Parse(source, path);
        PrintDiagnostics(path, result.Diagnostics);

        if (result.SourceFile is not null)
        {
            if (dumpAst)
            {
                Console.Out.WriteLine(AstJson.Write(result.SourceFile));
            }
            else
            {
                Console.Out.WriteLine(
                    $"{path}: parsed {result.SourceFile.Functions.Count} function(s), " +
                    $"{result.SourceFile.Imports.Count} import(s)");
            }
        }

        return result.HasErrors ? 1 : 0;
    }

    private static int Check(string path, string source, bool dumpAst)
    {
        var result = KoltFrontend.CheckExecutable(source, path);
        PrintDiagnostics(path, result.Diagnostics);

        if (result.SourceFile is not null)
        {
            if (dumpAst)
            {
                Console.Out.WriteLine(AstJson.Write(result.SourceFile));
            }
            else
            {
                Console.Out.WriteLine(result.Accepted
                    ? $"{path}: accepted for the executable path " +
                      $"({result.SourceFile.Functions.Count} function(s), {result.SourceFile.Imports.Count} import(s))"
                    : $"{path}: rejected for the executable path");
            }
        }

        return result.Accepted ? 0 : 1;
    }

    private static void PrintDiagnostics(string path, IEnumerable<Diagnostic> diagnostics)
    {
        foreach (var diagnostic in diagnostics)
        {
            var lineSpan = diagnostic.Location.GetLineSpan();
            var line = lineSpan.StartLinePosition.Line + 1;
            var column = lineSpan.StartLinePosition.Character + 1;
            var severity = diagnostic.Severity.ToString().ToLowerInvariant();
            Console.Error.WriteLine(
                $"{path}({line.ToString(CultureInfo.InvariantCulture)},{column.ToString(CultureInfo.InvariantCulture)}): " +
                $"{severity} {diagnostic.Id}: {diagnostic.GetMessage(CultureInfo.InvariantCulture)}");
        }
    }
}
