using Kolt.Frontend.Prototype;
using S2Slice;

namespace S2Host;

/// <summary>
/// S2 stage-1 host adapter. Transport only, no semantic decisions: it parses the
/// input with the #49 generated ANTLR parser (its binder and BirEmitter are NOT
/// invoked), extracts syntactic facts from the AST (function/parameter/local names
/// and written type names, expression shapes, literal values, referenced names,
/// call names) plus one metadata identity fact (the stdlib println declaration id,
/// resolved from the reference assembly exactly as the #49 prototype does), and
/// forwards them to the Kolt-authored <see cref="SemanticComponent"/>. Binding,
/// type checking and BIR construction happen in Kolt; any <c>ERROR:</c> verdict
/// from Kolt becomes this host's diagnostic (exit 1) and no BIR file is written.
/// On success the host writes the Kolt-produced BIR module JSON verbatim to the
/// output path. Unsupported AST shapes (outside the documented subset) are
/// reported as diagnostics before any Kolt call for that construct.
/// </summary>
internal static class Program
{
    private sealed class DiagnosticException(string message) : Exception(message);

    private static string _printlnDeclId = "";
    private static string _curFunction = "";

    private static int Main(string[] args)
    {
        if (args.Length != 3)
        {
            Console.Error.WriteLine("usage: S2Host <source.kt> <output.bir.json> <stdlib-ref-path>");
            return 2;
        }

        var sourcePath = args[0];
        var outPath = args[1];
        var stdlibRefPath = args[2];
        try
        {
            return Run(sourcePath, outPath, stdlibRefPath) ? 0 : 1;
        }
        catch (DiagnosticException ex)
        {
            Console.Error.WriteLine($"diagnostic: {ex.Message}");
            Console.Error.WriteLine("S2_HOST_FAILED");
            return 1;
        }
    }

    private static bool Run(string sourcePath, string outPath, string stdlibRefPath)
    {
        if (!File.Exists(sourcePath))
        {
            throw new DiagnosticException($"source not found: '{sourcePath}'");
        }

        var component = new SemanticComponent();
        var fileClass = Path.GetFileNameWithoutExtension(sourcePath) + "Kt";
        Console.WriteLine($"kolt.probeId={component.probeId()}");
        Console.WriteLine($"input={sourcePath} fileClass={fileClass}");

        var parse = Frontend.Parse(File.ReadAllText(sourcePath), sourcePath);
        if (parse.SourceFileAst == null ||
            parse.Diagnostics.Any(d => d.Severity == Microsoft.CodeAnalysis.DiagnosticSeverity.Error))
        {
            var details = string.Join("; ", parse.Diagnostics.Select(d => d.GetMessage()));
            throw new DiagnosticException($"parser rejected '{Path.GetFileName(sourcePath)}': {details}");
        }

        _printlnDeclId = StdlibIdentity.ResolvePrintlnDeclarationId(stdlibRefPath);
        Call(component.beginFile(fileClass), $"beginFile({fileClass})");

        foreach (var fn in parse.SourceFileAst.Functions)
        {
            BindFunction(component, fn);
        }

        var bir = Call(component.finishFile(), "finishFile");
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(outPath))!);
        File.WriteAllText(outPath, bir);
        Console.WriteLine($"S2_BIR_OK path={outPath} bytes={bir.Length}");
        return true;
    }

    private static void BindFunction(SemanticComponent component, FunctionDecl fn)
    {
        _curFunction = fn.Name;
        if (fn.IsExpressionBody || fn.ExpressionBody != null)
        {
            throw new DiagnosticException($"unsupported shape: expression-bodied function '{fn.Name}' is outside the S2 subset");
        }

        Call(component.declareFunction(fn.Name, fn.ReturnTypeName), $"declareFunction({fn.Name})");
        foreach (var p in fn.Params)
        {
            Call(component.addParam(p.Name, p.TypeName), $"addParam({fn.Name}.{p.Name})");
        }
        Call(component.commitFunction(), $"commitFunction({fn.Name})");
        Call(component.beginFunction(fn.Name), $"beginFunction({fn.Name})");

        foreach (var stmt in fn.Body)
        {
            BindStatement(component, stmt);
        }

        var method = Call(component.endFunction(), $"endFunction({fn.Name})");
        Console.WriteLine($"function={fn.Name} kolt.method={method}");
    }

    private static void BindStatement(SemanticComponent component, Stmt stmt)
    {
        switch (stmt)
        {
            case LocalDecl local:
            {
                if (local.Init == null)
                {
                    throw new DiagnosticException($"unsupported shape: local '{local.Name}' without initializer in function '{_curFunction}'");
                }
                var (initType, initBir) = EncodeExpr(component, local.Init);
                var res = Call(component.bindLocal(local.Name, local.TypeName ?? "", initType, initBir),
                    $"bindLocal({local.Name}) in function '{_curFunction}'");
                Console.WriteLine($"function={_curFunction} stmt local={local.Name} -> {res}");
                break;
            }
            case Return ret when ret.Value != null:
            {
                var (type, bir) = EncodeExpr(component, ret.Value);
                var res = Call(component.bindReturn(type, bir), $"bindReturn in function '{_curFunction}'");
                Console.WriteLine($"function={_curFunction} stmt return -> {res}");
                break;
            }
            case Return:
            {
                var res = Call(component.bindReturnUnit(), $"bindReturnUnit in function '{_curFunction}'");
                Console.WriteLine($"function={_curFunction} stmt return-unit -> {res}");
                break;
            }
            case ExprStmt exprStmt:
            {
                var (type, bir) = EncodeExpr(component, exprStmt.Expr);
                var res = Call(component.bindExprStmt(type, bir), $"bindExprStmt in function '{_curFunction}'");
                Console.WriteLine($"function={_curFunction} stmt expr -> {res}");
                break;
            }
            default:
                throw new DiagnosticException(
                    $"unsupported shape: statement '{stmt.GetType().Name}' in function '{_curFunction}' is outside the S2 subset");
        }
    }

    /// <summary>Post-order AST traversal: forwards each node fact to Kolt and returns Kolt's (type, BIR) verdict.</summary>
    private static (string Type, string Bir) EncodeExpr(SemanticComponent component, Expr expr)
    {
        string result = expr switch
        {
            IntLiteral lit => component.exprIntLiteral((int)lit.Value),
            BoolLiteral lit => component.exprBoolLiteral(lit.Value),
            NameRef nr => component.exprNameRef(nr.Name),
            Binary bin => EncodeBinary(component, bin),
            Call call => EncodeCall(component, call),
            _ => throw new DiagnosticException(
                $"unsupported shape: expression '{expr.GetType().Name}' in function '{_curFunction}' is outside the S2 subset"),
        };
        return SplitTyped(Call(result, $"expression in function '{_curFunction}'"));
    }

    private static string EncodeBinary(SemanticComponent component, Binary bin)
    {
        var (lt, lb) = EncodeExpr(component, bin.Lhs);
        var (rt, rb) = EncodeExpr(component, bin.Rhs);
        return component.exprBinary(bin.Op, lt, lb, rt, rb);
    }

    private static string EncodeCall(SemanticComponent component, Call call)
    {
        if (call.Name == "println")
        {
            return call.Args.Count switch
            {
                0 => component.exprPrintln0(_printlnDeclId),
                1 => Println1(component, call),
                _ => throw new DiagnosticException($"unsupported shape: println with {call.Args.Count} argument(s) in function '{_curFunction}'"),
            };
        }

        var encoded = call.Args.Select(a => EncodeExpr(component, a)).ToList();
        return encoded.Count switch
        {
            0 => component.exprCall0(call.Name),
            1 => component.exprCall1(call.Name, encoded[0].Type, encoded[0].Bir),
            2 => component.exprCall2(call.Name, encoded[0].Type, encoded[0].Bir, encoded[1].Type, encoded[1].Bir),
            _ => throw new DiagnosticException($"unsupported shape: call '{call.Name}' with {encoded.Count} argument(s) in function '{_curFunction}' (subset: at most 2)"),
        };
    }

    private static string Println1(SemanticComponent component, Call call)
    {
        var (t, b) = EncodeExpr(component, call.Args[0]);
        return component.exprPrintln(_printlnDeclId, t, b);
    }

    private static (string Type, string Bir) SplitTyped(string typed)
    {
        var idx = typed.IndexOf('|');
        if (idx < 0)
        {
            throw new DiagnosticException($"internal: malformed typed result from semantic component: '{typed}'");
        }
        return (typed[..idx], typed[(idx + 1)..]);
    }

    private static string Call(string koltResult, string context)
    {
        if (koltResult.StartsWith("ERROR:", StringComparison.Ordinal))
        {
            throw new DiagnosticException($"{context}: {koltResult}");
        }
        return koltResult;
    }
}
