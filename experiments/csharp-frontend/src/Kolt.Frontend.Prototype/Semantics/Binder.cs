using System.Collections.Immutable;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Text;

namespace Kolt.Frontend.Prototype;

public enum SimpleType
{
    Int,
    Boolean,
    Unit,
}

public sealed record BoundModel(IReadOnlyList<BoundFunction> Functions);

public sealed record BoundParameter(string Name, SimpleType Type, Ownership Ownership, TextSpan Span);

public sealed record BoundFunction(
    string Name,
    TextSpan NameSpan,
    TextSpan Span,
    IReadOnlyList<BoundParameter> Params,
    SimpleType ReturnType,
    bool IsExpressionBody,
    IReadOnlyList<BoundStmt> Body,
    BoundExpr? ExpressionBody);

public abstract record BoundStmt(TextSpan Span);

public sealed record BoundLocalDecl(
    string Name, SimpleType Type, bool IsVar, BoundExpr Init, Ownership Ownership,
    TextSpan NameSpan, TextSpan Span) : BoundStmt(Span);

public sealed record BoundAssign(
    string Name, BoundExpr Value, TextSpan NameSpan, TextSpan Span) : BoundStmt(Span);

public sealed record BoundReturn(BoundExpr? Value, TextSpan Span) : BoundStmt(Span);

/// <summary>Bound if-statement (the emitter consumes this shape).</summary>
public sealed record BoundIf(
    BoundExpr Cond, IReadOnlyList<BoundStmt> ThenBlock, IReadOnlyList<BoundStmt>? ElseBlock,
    TextSpan Span) : BoundStmt(Span);

public sealed record BoundBlockStmt(IReadOnlyList<BoundStmt> Statements, TextSpan Span) : BoundStmt(Span);

public sealed record BoundExprStmt(BoundExpr Expr, TextSpan Span) : BoundStmt(Span);

public abstract record BoundExpr(TextSpan Span, SimpleType Type);

public sealed record BoundIntLiteral(long Value, TextSpan Span)
    : BoundExpr(Span, SimpleType.Int);

public sealed record BoundBoolLiteral(bool Value, TextSpan Span)
    : BoundExpr(Span, SimpleType.Boolean);

public sealed record BoundNameRef(string Name, SimpleType Type, TextSpan Span)
    : BoundExpr(Span, Type);

public sealed record BoundCall(
    string Name, IReadOnlyList<BoundExpr> Args, IReadOnlyList<SimpleType> SigTypes,
    bool IsPrintln, SimpleType ReturnType, TextSpan Span)
    : BoundExpr(Span, ReturnType);

public sealed record BoundBinary(
    string Op, BoundExpr Lhs, BoundExpr Rhs, SimpleType ResultType, TextSpan Span)
    : BoundExpr(Span, ResultType);

public sealed record BoundUnary(
    string Op, BoundExpr Inner, SimpleType ResultType, TextSpan Span)
    : BoundExpr(Span, ResultType);

public sealed record BoundIfExpr(
    BoundExpr Cond, BoundExpr Then, BoundExpr Else, SimpleType ResultType, TextSpan Span)
    : BoundExpr(Span, ResultType);

public sealed record BinderResult(BoundModel? Model, ImmutableArray<Diagnostic> Diagnostics);

/// <summary>
/// Binds the spike AST to a typed <see cref="BoundModel"/>. Ownership modifiers are parsed
/// into the AST but intentionally ignored here (no ownership semantics in the spike).
/// </summary>
public sealed class Binder
{
    private readonly string _sourcePath;
    private readonly SourceText _sourceText;
    private readonly List<Diagnostic> _diagnostics = new();
    private readonly Dictionary<(string Name, int Arity), FunctionSig> _functions = new();
    private readonly Dictionary<string, List<FunctionSig>> _byName = new(StringComparer.Ordinal);
    private readonly HashSet<FunctionSig> _inferring = new();
    private readonly Dictionary<FunctionSig, BoundExpr> _inferredBodies = new();

    private sealed class FunctionSig
    {
        public required FunctionDecl Decl { get; init; }
        public required string Name { get; init; }
        public required SimpleType[] ParamTypes { get; init; }
        public SimpleType? ReturnType { get; set; }
    }

    private sealed record LocalInfo(string Name, SimpleType Type, bool IsVar);

    private sealed class Scope
    {
        public List<Dictionary<string, LocalInfo>> Frames { get; } = new();

        public void Push() => Frames.Add(new Dictionary<string, LocalInfo>(StringComparer.Ordinal));
        public void Pop() => Frames.RemoveAt(Frames.Count - 1);

        public bool TryGet(string name, out LocalInfo info)
        {
            for (var i = Frames.Count - 1; i >= 0; i--)
            {
                if (Frames[i].TryGetValue(name, out info!))
                {
                    return true;
                }
            }
            info = null!;
            return false;
        }

        public bool ExistsInCurrentFrame(string name) =>
            Frames.Count > 0 && Frames[^1].ContainsKey(name);

        public void Add(LocalInfo info) => Frames[^1][info.Name] = info;
    }

    private Binder(string sourcePath, SourceText sourceText)
    {
        _sourcePath = sourcePath;
        _sourceText = sourceText;
    }

    public static BinderResult Bind(SourceFile ast, string sourcePath, SourceText sourceText)
    {
        var binder = new Binder(sourcePath, sourceText);
        var model = binder.BindFile(ast);
        var diagnostics = SpikeDiagnostics.ToImmutable(binder._diagnostics);
        var hasError = diagnostics.Any(d => d.Severity == DiagnosticSeverity.Error);
        return new BinderResult(hasError ? null : model, diagnostics);
    }

    private void Error(DiagnosticDescriptor descriptor, TextSpan span, string message) =>
        _diagnostics.Add(SpikeDiagnostics.Create(descriptor, _sourcePath, _sourceText, span, message));

    private SimpleType? ResolveType(string? typeName, TextSpan span, string context)
    {
        return typeName switch
        {
            "Int" => SimpleType.Int,
            "Boolean" => SimpleType.Boolean,
            "Unit" => SimpleType.Unit,
            null => null,
            _ => ResolveUnknown(typeName, span, context),
        };
    }

    private SimpleType? ResolveUnknown(string typeName, TextSpan span, string context)
    {
        Error(SpikeDiagnostics.Unresolved, span, $"unknown type '{typeName}' for {context}");
        return null;
    }

    private BoundModel BindFile(SourceFile ast)
    {
        // Build the function table first so bodies can call any declared function.
        var sigs = new List<FunctionSig>();
        foreach (var fn in ast.Functions)
        {
            var paramTypes = new SimpleType[fn.Params.Count];
            for (var i = 0; i < fn.Params.Count; i++)
            {
                paramTypes[i] = ResolveType(fn.Params[i].TypeName, fn.Params[i].Span,
                    $"parameter '{fn.Params[i].Name}'") ?? SimpleType.Int;
            }

            SimpleType? returnType;
            if (fn.IsExpressionBody && !fn.HasExplicitReturnType)
            {
                returnType = null; // inferred lazily from the expression body
            }
            else
            {
                returnType = ResolveType(fn.ReturnTypeName, fn.NameSpan,
                    $"return type of '{fn.Name}'") ?? SimpleType.Unit;
            }

            var sig = new FunctionSig
            {
                Decl = fn,
                Name = fn.Name,
                ParamTypes = paramTypes,
                ReturnType = returnType,
            };
            sigs.Add(sig);

            var key = (fn.Name, fn.Params.Count);
            if (_functions.ContainsKey(key))
            {
                Error(SpikeDiagnostics.Duplicate, fn.NameSpan,
                    $"duplicate function '{fn.Name}' with {fn.Params.Count} parameter(s)");
            }
            else
            {
                _functions[key] = sig;
            }
            if (!_byName.TryGetValue(fn.Name, out var list))
            {
                list = new List<FunctionSig>();
                _byName[fn.Name] = list;
            }
            list.Add(sig);
        }

        var boundFunctions = new List<BoundFunction>();
        foreach (var sig in sigs)
        {
            boundFunctions.Add(BindFunction(sig));
        }

        return new BoundModel(boundFunctions);
    }

    private BoundFunction BindFunction(FunctionSig sig)
    {
        var fn = sig.Decl;
        var scope = new Scope();
        scope.Push();
        var boundParams = new List<BoundParameter>();
        for (var i = 0; i < fn.Params.Count; i++)
        {
            var p = fn.Params[i];
            boundParams.Add(new BoundParameter(p.Name, sig.ParamTypes[i], p.Ownership, p.Span));
            if (scope.ExistsInCurrentFrame(p.Name))
            {
                Error(SpikeDiagnostics.Duplicate, p.NameSpan, $"duplicate parameter '{p.Name}'");
            }
            else
            {
                scope.Add(new LocalInfo(p.Name, sig.ParamTypes[i], IsVar: false));
            }
        }

        // Entry-point rule: main must take no parameters and return Unit.
        if (fn.Name == "main")
        {
            if (fn.Params.Count != 0)
            {
                Error(SpikeDiagnostics.InvalidEntryPoint, fn.NameSpan,
                    "entry point 'main' must have no parameters");
            }
            var mainReturn = sig.ReturnType;
            if (mainReturn != null && mainReturn.Value != SimpleType.Unit)
            {
                Error(SpikeDiagnostics.InvalidEntryPoint, fn.NameSpan,
                    "entry point 'main' must return Unit");
            }
        }

        if (fn.IsExpressionBody)
        {
            BoundExpr boundBody;
            if (_inferredBodies.TryGetValue(sig, out var cached))
            {
                boundBody = cached;
            }
            else
            {
                boundBody = fn.ExpressionBody != null
                    ? BindExpr(fn.ExpressionBody, scope)
                    : new BoundIntLiteral(0, fn.Span);
            }
            var returnType = sig.ReturnType ?? boundBody.Type;
            sig.ReturnType = returnType;

            if (fn.HasExplicitReturnType && boundBody.Type != returnType)
            {
                Error(SpikeDiagnostics.TypeMismatch, fn.ExpressionBody?.Span ?? fn.Span,
                    $"expression body of '{fn.Name}' has type {boundBody.Type} but {returnType} is declared");
            }
            if (fn.Name == "main" && returnType != SimpleType.Unit)
            {
                // Already reported above when the return type was known up front.
                if (fn.HasExplicitReturnType)
                {
                    // duplicate would be noise; explicit-main case already errored
                }
                else if (!fn.HasExplicitReturnType)
                {
                    Error(SpikeDiagnostics.InvalidEntryPoint, fn.NameSpan,
                        "entry point 'main' must return Unit");
                }
            }
            scope.Pop();
            return new BoundFunction(fn.Name, fn.NameSpan, fn.Span, boundParams, returnType,
                IsExpressionBody: true, Body: Array.Empty<BoundStmt>(), ExpressionBody: boundBody);
        }

        var body = BindStatements(fn.Body, scope, sig);
        var retType = sig.ReturnType ?? SimpleType.Unit;
        if (retType != SimpleType.Unit && !DefinitelyReturns(body))
        {
            Error(SpikeDiagnostics.MissingReturn, fn.NameSpan,
                $"function '{fn.Name}' must return a value of type {retType} on all paths");
        }
        scope.Pop();
        return new BoundFunction(fn.Name, fn.NameSpan, fn.Span, boundParams, retType,
            IsExpressionBody: false, Body: body, ExpressionBody: null);
    }

    private IReadOnlyList<BoundStmt> BindStatements(
        IReadOnlyList<Stmt> statements, Scope scope, FunctionSig owner)
    {
        var result = new List<BoundStmt>();
        foreach (var stmt in statements)
        {
            if (BindStatement(stmt, scope, owner) is { } bound)
            {
                result.Add(bound);
            }
        }
        return result;
    }

    private BoundStmt? BindStatement(Stmt stmt, Scope scope, FunctionSig owner)
    {
        switch (stmt)
        {
            case LocalDecl local:
            {
                var init = local.Init != null
                    ? BindExpr(local.Init, scope)
                    : new BoundIntLiteral(0, local.Span);
                SimpleType localType;
                if (local.TypeName != null)
                {
                    localType = ResolveType(local.TypeName, local.Span, $"local '{local.Name}'") ?? init.Type;
                    if (init.Type != localType)
                    {
                        Error(SpikeDiagnostics.TypeMismatch, local.Init?.Span ?? local.Span,
                            $"initializer for '{local.Name}' has type {init.Type} but {localType} is declared");
                    }
                }
                else
                {
                    localType = init.Type;
                }
                if (scope.ExistsInCurrentFrame(local.Name))
                {
                    Error(SpikeDiagnostics.Duplicate, local.NameSpan,
                        $"duplicate local '{local.Name}' in the same scope");
                }
                else
                {
                    scope.Add(new LocalInfo(local.Name, localType, local.IsVar));
                }
                return new BoundLocalDecl(local.Name, localType, local.IsVar, init,
                    local.Ownership, local.NameSpan, local.Span);
            }
            case Assign assign:
            {
                var value = BindExpr(assign.Value, scope);
                if (assign.Name.Length == 0 || !scope.TryGet(assign.Name, out var target))
                {
                    Error(SpikeDiagnostics.Unresolved, assign.NameSpan,
                        $"unknown name '{assign.Name}' in assignment");
                }
                else
                {
                    if (!target.IsVar)
                    {
                        Error(SpikeDiagnostics.InvalidAssignment, assign.NameSpan,
                            $"cannot assign to '{assign.Name}' because it is a 'val' (or parameter)");
                    }
                    else if (value.Type != target.Type)
                    {
                        Error(SpikeDiagnostics.TypeMismatch, assign.Value.Span,
                            $"cannot assign {value.Type} to '{assign.Name}' of type {target.Type}");
                    }
                }
                return new BoundAssign(assign.Name, value, assign.NameSpan, assign.Span);
            }
            case Return ret:
            {
                var declared = owner.ReturnType;
                if (ret.Value == null)
                {
                    if (declared != null && declared.Value != SimpleType.Unit)
                    {
                        Error(SpikeDiagnostics.TypeMismatch, ret.Span,
                            $"function '{owner.Name}' must return a value of type {declared.Value}");
                    }
                    return new BoundReturn(null, ret.Span);
                }
                var value = BindExpr(ret.Value, scope);
                if (declared != null)
                {
                    if (declared.Value == SimpleType.Unit)
                    {
                        Error(SpikeDiagnostics.TypeMismatch, ret.Value.Span,
                            $"Unit function '{owner.Name}' cannot return a value");
                    }
                    else if (value.Type != declared.Value)
                    {
                        Error(SpikeDiagnostics.TypeMismatch, ret.Value.Span,
                            $"cannot return {value.Type} from '{owner.Name}' declared to return {declared.Value}");
                    }
                }
                return new BoundReturn(value, ret.Span);
            }
            case IfStmt ifStmt:
            {
                var cond = BindExpr(ifStmt.Cond, scope);
                if (cond.Type != SimpleType.Boolean)
                {
                    Error(SpikeDiagnostics.TypeMismatch, ifStmt.Cond.Span,
                        $"if condition must be Boolean but is {cond.Type}");
                }
                scope.Push();
                var thenBlock = BindStatements(ifStmt.ThenBlock, scope, owner);
                scope.Pop();
                IReadOnlyList<BoundStmt>? elseBlock = null;
                if (ifStmt.ElseBlock != null)
                {
                    scope.Push();
                    elseBlock = BindStatements(ifStmt.ElseBlock, scope, owner);
                    scope.Pop();
                }
                return new BoundIf(cond, thenBlock, elseBlock, ifStmt.Span);
            }
            case BlockStmt block:
            {
                scope.Push();
                var inner = BindStatements(block.Statements, scope, owner);
                scope.Pop();
                return new BoundBlockStmt(inner, block.Span);
            }
            case ExprStmt exprStmt:
                return new BoundExprStmt(BindExpr(exprStmt.Expr, scope), exprStmt.Span);
            default:
                Error(SpikeDiagnostics.Unresolved, stmt.Span, "unsupported statement in spike subset");
                return new BoundExprStmt(new BoundIntLiteral(0, stmt.Span), stmt.Span);
        }
    }

    private static bool DefinitelyReturns(IReadOnlyList<BoundStmt> statements)
    {
        foreach (var stmt in statements)
        {
            if (DefinitelyReturns(stmt))
            {
                return true;
            }
        }
        return false;
    }

    private static bool DefinitelyReturns(BoundStmt stmt) => stmt switch
    {
        BoundReturn => true,
        BoundIf ifStmt => ifStmt.ElseBlock != null
            && DefinitelyReturns(ifStmt.ThenBlock)
            && DefinitelyReturns(ifStmt.ElseBlock),
        BoundBlockStmt block => DefinitelyReturns(block.Statements),
        _ => false,
    };

    private BoundExpr BindExpr(Expr expr, Scope scope)
    {
        switch (expr)
        {
            case IntLiteral lit:
                return new BoundIntLiteral(lit.Value, lit.Span);
            case BoolLiteral lit:
                return new BoundBoolLiteral(lit.Value, lit.Span);
            case NameRef nameRef:
            {
                if (scope.TryGet(nameRef.Name, out var info))
                {
                    return new BoundNameRef(nameRef.Name, info.Type, nameRef.Span);
                }
                Error(SpikeDiagnostics.Unresolved, nameRef.Span, $"unknown name '{nameRef.Name}'");
                return new BoundNameRef(nameRef.Name, SimpleType.Int, nameRef.Span);
            }
            case Call call:
                return BindCall(call, scope);
            case Binary binary:
                return BindBinary(binary, scope);
            case Unary unary:
            {
                var inner = BindExpr(unary.Inner, scope);
                if (unary.Op == "-" && inner.Type == SimpleType.Int)
                {
                    return new BoundUnary(unary.Op, inner, SimpleType.Int, unary.Span);
                }
                if (unary.Op == "!" && inner.Type == SimpleType.Boolean)
                {
                    return new BoundUnary(unary.Op, inner, SimpleType.Boolean, unary.Span);
                }
                Error(SpikeDiagnostics.TypeMismatch, unary.Span,
                    $"unary operator '{unary.Op}' cannot be applied to {inner.Type}");
                var fallback = unary.Op == "!" ? SimpleType.Boolean : SimpleType.Int;
                return new BoundUnary(unary.Op, inner, fallback, unary.Span);
            }
            case IfExpr ifExpr:
            {
                var cond = BindExpr(ifExpr.Cond, scope);
                if (cond.Type != SimpleType.Boolean)
                {
                    Error(SpikeDiagnostics.TypeMismatch, ifExpr.Cond.Span,
                        $"if condition must be Boolean but is {cond.Type}");
                }
                var thenBranch = BindExpr(ifExpr.Then, scope);
                var elseBranch = BindExpr(ifExpr.Else, scope);
                if (thenBranch.Type != elseBranch.Type)
                {
                    Error(SpikeDiagnostics.TypeMismatch, ifExpr.Span,
                        $"if-expression branches have different types: {thenBranch.Type} and {elseBranch.Type}");
                }
                return new BoundIfExpr(cond, thenBranch, elseBranch, thenBranch.Type, ifExpr.Span);
            }
            default:
                Error(SpikeDiagnostics.Unresolved, expr.Span, "unsupported expression in spike subset");
                return new BoundIntLiteral(0, expr.Span);
        }
    }

    private BoundExpr BindBinary(Binary binary, Scope scope)
    {
        var lhs = BindExpr(binary.Lhs, scope);
        var rhs = BindExpr(binary.Rhs, scope);
        var op = binary.Op;

        SimpleType? result = op switch
        {
            "+" or "-" or "*" or "/" or "%" => RequireBothInt(op, lhs, rhs, binary.Span)
                ? SimpleType.Int
                : SimpleType.Int,
            "<" or "<=" or ">" or ">=" => RequireBothInt(op, lhs, rhs, binary.Span)
                ? SimpleType.Boolean
                : SimpleType.Boolean,
            "==" or "!=" =>
                lhs.Type == rhs.Type && lhs.Type != SimpleType.Unit
                    ? SimpleType.Boolean
                    : ErrorEquality(op, lhs, rhs, binary.Span),
            "&&" or "||" => lhs.Type == SimpleType.Boolean && rhs.Type == SimpleType.Boolean
                ? SimpleType.Boolean
                : ErrorLogic(op, lhs, rhs, binary.Span),
            _ => ErrorUnknownOp(op, lhs, rhs, binary.Span),
        };
        return new BoundBinary(op, lhs, rhs, result ?? SimpleType.Int, binary.Span);
    }

    private bool RequireBothInt(string op, BoundExpr lhs, BoundExpr rhs, TextSpan span)
    {
        if (lhs.Type == SimpleType.Int && rhs.Type == SimpleType.Int)
        {
            return true;
        }
        Error(SpikeDiagnostics.TypeMismatch, span,
            $"operator '{op}' requires Int operands but got {lhs.Type} and {rhs.Type}");
        return false;
    }

    private SimpleType ErrorEquality(string op, BoundExpr lhs, BoundExpr rhs, TextSpan span)
    {
        Error(SpikeDiagnostics.TypeMismatch, span,
            $"operator '{op}' requires operands of equal non-Unit types but got {lhs.Type} and {rhs.Type}");
        return SimpleType.Boolean;
    }

    private SimpleType ErrorLogic(string op, BoundExpr lhs, BoundExpr rhs, TextSpan span)
    {
        Error(SpikeDiagnostics.TypeMismatch, span,
            $"operator '{op}' requires Boolean operands but got {lhs.Type} and {rhs.Type}");
        return SimpleType.Boolean;
    }

    private SimpleType ErrorUnknownOp(string op, BoundExpr lhs, BoundExpr rhs, TextSpan span)
    {
        Error(SpikeDiagnostics.TypeMismatch, span,
            $"operator '{op}' is unsupported for {lhs.Type} and {rhs.Type}");
        return SimpleType.Int;
    }

    private BoundExpr BindCall(Call call, Scope scope)
    {
        var args = call.Args.Select(arg => BindExpr(arg, scope)).ToArray();

        // User-declared functions first; builtin println only when not shadowed.
        if (_functions.TryGetValue((call.Name, call.Args.Count), out var sig))
        {
            var returnType = EnsureReturnType(sig, call.Span);
            for (var i = 0; i < args.Length; i++)
            {
                if (args[i].Type != sig.ParamTypes[i])
                {
                    Error(SpikeDiagnostics.TypeMismatch, call.Args[i].Span,
                        $"argument {i + 1} of '{call.Name}' expects {sig.ParamTypes[i]} but got {args[i].Type}");
                }
            }
            return new BoundCall(call.Name, args, sig.ParamTypes.ToArray(),
                IsPrintln: false, returnType, call.Span);
        }

        if (call.Name == "println")
        {
            if (call.Args.Count is 0 or 1)
            {
                var sigTypes = call.Args.Count == 1
                    ? new[] { SimpleType.Int } // placeholder; emitter special-cases println sig
                    : Array.Empty<SimpleType>();
                return new BoundCall(call.Name, args, sigTypes,
                    IsPrintln: true, SimpleType.Unit, call.Span);
            }
            Error(SpikeDiagnostics.Unresolved, call.Span,
                $"'println' expects 0 or 1 argument(s) but got {call.Args.Count}");
            return new BoundCall(call.Name, args, Array.Empty<SimpleType>(),
                IsPrintln: true, SimpleType.Unit, call.Span);
        }

        if (_byName.TryGetValue(call.Name, out var overloads) && overloads.Count > 0)
        {
            Error(SpikeDiagnostics.Unresolved, call.Span,
                $"function '{call.Name}' has no overload taking {call.Args.Count} argument(s)");
        }
        else
        {
            Error(SpikeDiagnostics.Unresolved, call.Span, $"unknown function '{call.Name}'");
        }
        return new BoundCall(call.Name, args, Array.Empty<SimpleType>(),
            IsPrintln: false, SimpleType.Int, call.Span);
    }

    private SimpleType EnsureReturnType(FunctionSig sig, TextSpan callSpan)
    {
        if (sig.ReturnType != null)
        {
            return sig.ReturnType.Value;
        }
        if (_inferring.Contains(sig))
        {
            Error(SpikeDiagnostics.TypeMismatch, callSpan,
                $"cannot infer return type of '{sig.Name}' (recursive inference)");
            return SimpleType.Int;
        }
        _inferring.Add(sig);
        try
        {
            var scope = new Scope();
            scope.Push();
            for (var i = 0; i < sig.Decl.Params.Count; i++)
            {
                scope.Add(new LocalInfo(sig.Decl.Params[i].Name, sig.ParamTypes[i], IsVar: false));
            }
            var bound = sig.Decl.ExpressionBody != null
                ? BindExpr(sig.Decl.ExpressionBody, scope)
                : new BoundIntLiteral(0, sig.Decl.Span);
            scope.Pop();
            _inferredBodies[sig] = bound;
            sig.ReturnType = bound.Type;
            return bound.Type;
        }
        finally
        {
            _inferring.Remove(sig);
        }
    }
}
