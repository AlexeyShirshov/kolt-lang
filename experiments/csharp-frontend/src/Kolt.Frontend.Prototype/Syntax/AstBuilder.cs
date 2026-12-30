using System.Collections.Immutable;
using System.Globalization;
using Antlr4.Runtime;
using Antlr4.Runtime.Tree;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Text;
using PT = Kolt.Frontend.Prototype.Grammar.KotlinParser;

namespace Kolt.Frontend.Prototype;

/// <summary>
/// ANTLR-visitor based AST builder for the spike subset. Anything outside the supported
/// constructs produces a spanned "unsupported in spike subset" diagnostic and a
/// placeholder/skip instead of throwing. Imports are intentionally ignored silently
/// (recorded nowhere): the spike has no import resolution semantics.
/// </summary>
public sealed class AstBuilder : Grammar.KotlinParserBaseVisitor<AstNode?>
{
    private readonly string _sourcePath;
    private readonly SourceText _sourceText;
    private readonly List<Diagnostic> _diagnostics = new();

    public AstBuilder(string sourcePath, SourceText sourceText)
    {
        _sourcePath = sourcePath;
        _sourceText = sourceText;
    }

    public ImmutableArray<Diagnostic> Diagnostics => SpikeDiagnostics.ToImmutable(_diagnostics);

    public SourceFile? Build(PT.KotlinFileContext context)
    {
        var result = VisitKotlinFile(context);
        return result as SourceFile;
    }

    public override AstNode? VisitKotlinFile(PT.KotlinFileContext context)
    {
        string? packageName = null;
        var preamble = context.preamble();
        if (preamble?.packageHeader()?.identifier() is { } identifier)
        {
            packageName = identifier.GetText();
        }
        // Imports (preamble.importList()) are ignored silently in this spike.

        var functions = new List<FunctionDecl>();
        foreach (var top in context.topLevelObject() ?? Array.Empty<PT.TopLevelObjectContext>())
        {
            if (top.functionDeclaration() is { } fn)
            {
                if (BuildFunction(fn) is { } decl)
                {
                    functions.Add(decl);
                }
            }
            else if (top.propertyDeclaration() != null || top.fullMultiPropertyDeclaration() != null)
            {
                // Top-level properties are outside the spike subset (locals only).
                AddDiag(SpikeDiagnostics.Unsupported, SpanOf(top),
                    "top-level property is unsupported in spike subset");
            }
            else if (top.classDeclaration() != null || top.objectDeclaration() != null || top.typeAlias() != null)
            {
                AddDiag(SpikeDiagnostics.Unsupported, SpanOf(top),
                    "top-level class/object/type alias is unsupported in spike subset");
            }
        }

        return new SourceFile(packageName, functions, SpanOf(context));
    }

    // ---- helpers -----------------------------------------------------------

    private void AddDiag(DiagnosticDescriptor descriptor, TextSpan span, string message) =>
        _diagnostics.Add(SpikeDiagnostics.Create(descriptor, _sourcePath, _sourceText, span, message));

    private void Unsupported(TextSpan span, string what) =>
        AddDiag(SpikeDiagnostics.Unsupported, span, $"{what} is unsupported in spike subset");

    internal static TextSpan SpanOf(ParserRuleContext? ctx)
    {
        if (ctx?.Start == null || ctx.Stop == null)
        {
            return new TextSpan(0, 0);
        }
        var start = ctx.Start.StartIndex;
        var stop = ctx.Stop.StopIndex;
        if (start < 0)
        {
            return new TextSpan(0, 0);
        }
        if (stop < start)
        {
            stop = start;
        }
        return new TextSpan(start, stop - start + 1);
    }

    private static TextSpan SpanOf(PT.SimpleIdentifierContext? ctx) => SpanOf((ParserRuleContext?)ctx);

    private static string TextOf(ParserRuleContext? ctx) => ctx?.GetText() ?? string.Empty;

    private static Ownership OwnershipOf(PT.OwnershipModifierContext? ctx)
    {
        if (ctx == null)
        {
            return Ownership.None;
        }
        if (ctx.OWNED() != null)
        {
            return Ownership.Owned;
        }
        if (ctx.BORROW() != null)
        {
            return Ownership.Borrow;
        }
        if (ctx.MOVE() != null)
        {
            return Ownership.Move;
        }
        return ctx.GetText() switch
        {
            "owned" => Ownership.Owned,
            "borrow" => Ownership.Borrow,
            "move" => Ownership.Move,
            _ => Ownership.None,
        };
    }

    private string TypeNameOf(PT.TypeContext? ctx)
    {
        if (ctx == null)
        {
            return string.Empty;
        }
        if (ctx.parenthesizedType() is { } paren)
        {
            return TypeNameOf(paren.type());
        }
        if (ctx.typeReference() is { } typeRef)
        {
            if (typeRef.DYNAMIC() != null)
            {
                return "dynamic";
            }
            if (typeRef.userType() is { } userType)
            {
                var parts = userType.simpleUserType() ?? Array.Empty<PT.SimpleUserTypeContext>();
                return string.Join(".", parts.Select(p => p.GetText()));
            }
        }
        // Nullable / function types etc.: raw text (binder/builder will flag unsupported).
        return ctx.GetText();
    }

    private static bool IsSupportedType(string name) => name is "Int" or "Boolean" or "Unit";

    private string CheckedTypeName(PT.TypeContext? ctx)
    {
        var name = TypeNameOf(ctx);
        if (!IsSupportedType(name))
        {
            Unsupported(SpanOf(ctx), $"type '{name}'");
        }
        return name;
    }

    private static Expr Placeholder(TextSpan span) => new IntLiteral(0, span);

    // ---- functions / parameters -------------------------------------------

    private FunctionDecl? BuildFunction(PT.FunctionDeclarationContext ctx)
    {
        var nameCtx = ctx.simpleIdentifier();
        if (nameCtx == null)
        {
            Unsupported(SpanOf(ctx), "function without a name");
            return null;
        }
        if (ctx.receiverType() != null)
        {
            Unsupported(SpanOf(ctx.receiverType()), "extension function (receiver type)");
        }
        if (ctx.typeParameters() != null)
        {
            Unsupported(SpanOf(ctx.typeParameters()), "generic function (type parameters)");
        }

        var name = nameCtx.GetText();
        var nameSpan = SpanOf(nameCtx);

        var parameters = new List<Parameter>();
        var paramsCtx = ctx.functionValueParameters();
        foreach (var p in paramsCtx?.functionValueParameter() ?? Array.Empty<PT.FunctionValueParameterContext>())
        {
            if (p.expression() != null)
            {
                Unsupported(SpanOf(p.expression()), "parameter default value");
            }
            if (p.parameter() is { } paramCtx && BuildParameter(paramCtx) is { } param)
            {
                parameters.Add(param);
            }
        }

        var explicitReturn = ctx.type() != null;
        var returnTypeName = explicitReturn ? CheckedTypeName(ctx.type()) : "Unit";

        var bodyCtx = ctx.functionBody();
        if (bodyCtx == null)
        {
            Unsupported(SpanOf(ctx), $"function '{name}' without a body");
            return new FunctionDecl(name, nameSpan, parameters, returnTypeName,
                Array.Empty<Stmt>(), null, false, explicitReturn, SpanOf(ctx));
        }
        if (bodyCtx.block() is { } block)
        {
            var body = BuildBlock(block);
            return new FunctionDecl(name, nameSpan, parameters, returnTypeName,
                body, null, false, explicitReturn, SpanOf(ctx));
        }
        if (bodyCtx.expression() is { } exprCtx)
        {
            var expr = BuildExpr(exprCtx);
            return new FunctionDecl(name, nameSpan, parameters, returnTypeName,
                Array.Empty<Stmt>(), expr, true, explicitReturn, SpanOf(ctx));
        }
        Unsupported(SpanOf(bodyCtx), "function body");
        return new FunctionDecl(name, nameSpan, parameters, returnTypeName,
            Array.Empty<Stmt>(), null, false, explicitReturn, SpanOf(ctx));
    }

    private Parameter? BuildParameter(PT.ParameterContext ctx)
    {
        var id = ctx.simpleIdentifier();
        if (id == null)
        {
            Unsupported(SpanOf(ctx), "parameter without a name");
            return null;
        }
        var typeName = CheckedTypeName(ctx.type());
        return new Parameter(id.GetText(), typeName, OwnershipOf(ctx.ownershipModifier()),
            SpanOf(id), SpanOf(ctx));
    }

    // ---- statements ---------------------------------------------------------

    private IReadOnlyList<Stmt> BuildBlock(PT.BlockContext? block)
    {
        if (block?.statements() == null)
        {
            return Array.Empty<Stmt>();
        }
        var result = new List<Stmt>();
        foreach (var stmtCtx in block.statements().statement() ?? Array.Empty<PT.StatementContext>())
        {
            if (BuildStatement(stmtCtx) is { } stmt)
            {
                result.Add(stmt);
            }
        }
        return result;
    }

    private Stmt? BuildStatement(PT.StatementContext ctx)
    {
        if (ctx.declaration() is { } decl)
        {
            return BuildDeclaration(decl);
        }
        if (ctx.assignment() is { } assign)
        {
            return BuildAssign(assign);
        }
        if (ctx.loopStatement() != null)
        {
            Unsupported(SpanOf(ctx.loopStatement()), "loop statement");
            return null;
        }
        if (ctx.blockLevelExpression()?.expression() is { } exprCtx)
        {
            return BuildExpressionStatement(exprCtx);
        }
        Unsupported(SpanOf(ctx), "statement");
        return null;
    }

    private Stmt? BuildDeclaration(PT.DeclarationContext ctx)
    {
        if (ctx.propertyDeclaration() is { } prop)
        {
            return BuildLocal(prop);
        }
        if (ctx.fullMultiPropertyDeclaration() != null)
        {
            Unsupported(SpanOf(ctx), "destructuring declaration");
            return null;
        }
        if (ctx.functionDeclaration() != null)
        {
            Unsupported(SpanOf(ctx), "nested function declaration");
            return null;
        }
        Unsupported(SpanOf(ctx), "declaration");
        return null;
    }

    private LocalDecl? BuildLocal(PT.PropertyDeclarationContext ctx)
    {
        var isVar = ctx.VAR() != null;
        var ownership = OwnershipOf(ctx.ownershipModifier());

        if (ctx.type() != null)
        {
            Unsupported(SpanOf(ctx.type()), "receiver property type");
        }
        if (ctx.getter() != null || ctx.setter() != null)
        {
            Unsupported(SpanOf(ctx), "property accessor (getter/setter)");
        }
        if (ctx.multiVariableDeclaration() != null || ctx.variableDeclaration() == null)
        {
            Unsupported(SpanOf(ctx), "multi-variable declaration");
            return null;
        }
        var varDecl = ctx.variableDeclaration();
        var id = varDecl.simpleIdentifier();
        if (id == null)
        {
            Unsupported(SpanOf(ctx), "local declaration without a name");
            return null;
        }

        string? typeName = null;
        if (varDecl.type() != null)
        {
            typeName = CheckedTypeName(varDecl.type());
        }

        Expr? init = null;
        if (ctx.BY() != null)
        {
            Unsupported(SpanOf(ctx), "delegated property ('by')");
        }
        if (ctx.expression() is { } initCtx)
        {
            init = BuildExpr(initCtx);
        }
        else
        {
            AddDiag(SpikeDiagnostics.DeclarationShape, SpanOf(ctx),
                $"local '{id.GetText()}' requires an initializer in spike subset");
            init = Placeholder(SpanOf(ctx));
        }

        return new LocalDecl(id.GetText(), typeName, isVar, init, ownership,
            SpanOf(id), SpanOf(ctx));
    }

    private Assign? BuildAssign(PT.AssignmentContext ctx)
    {
        var op = ctx.assignmentOperator();
        if (op == null || op.ASSIGNMENT() == null)
        {
            Unsupported(SpanOf(op ?? (ParserRuleContext)ctx), "compound assignment");
        }

        var value = ctx.expression() != null ? BuildExpr(ctx.expression()) : Placeholder(SpanOf(ctx));

        var atomic = ctx.prefixUnaryExpression() != null ? UnwrapPrefix(ctx.prefixUnaryExpression()) : null;
        var id = atomic?.simpleIdentifier();
        if (id == null)
        {
            Unsupported(SpanOf(ctx.prefixUnaryExpression() ?? (ParserRuleContext)ctx),
                "assignment to a non-name target");
            return new Assign(string.Empty, value, SpanOf(ctx), SpanOf(ctx));
        }
        return new Assign(id.GetText(), value, SpanOf(id), SpanOf(ctx));
    }

    private Stmt? BuildExpressionStatement(PT.ExpressionContext exprCtx)
    {
        var atomic = UnwrapExpression(exprCtx);
        if (atomic?.jumpExpression() is { } jump)
        {
            if (jump.RETURN() != null)
            {
                var value = jump.expression() != null ? BuildExpr(jump.expression()) : null;
                return new Return(value, SpanOf(exprCtx));
            }
            Unsupported(SpanOf(jump), "jump expression (throw/continue/break/return@)");
            return null;
        }
        if (atomic?.ifExpression() is { } ifCtx)
        {
            var (cond, thenBlock, elseBlock) = ParseIfBranches(ifCtx);
            return new IfStmt(cond, thenBlock, elseBlock, SpanOf(exprCtx));
        }
        return new ExprStmt(BuildExpr(exprCtx), SpanOf(exprCtx));
    }

    private (Expr Cond, IReadOnlyList<Stmt> ThenBlock, IReadOnlyList<Stmt>? ElseBlock) ParseIfBranches(
        PT.IfExpressionContext ctx)
    {
        var cond = ctx.expression() != null ? BuildExpr(ctx.expression()) : Placeholder(SpanOf(ctx));
        var bodies = ctx.controlStructureBody() ?? Array.Empty<PT.ControlStructureBodyContext>();
        IReadOnlyList<Stmt> thenBlock = bodies.Length > 0
            ? BranchToStmts(bodies[0])
            : Array.Empty<Stmt>();
        IReadOnlyList<Stmt>? elseBlock = null;
        if (ctx.ELSE() != null)
        {
            elseBlock = bodies.Length > 1 ? BranchToStmts(bodies[1]) : Array.Empty<Stmt>();
        }
        return (cond, thenBlock, elseBlock);
    }

    private IReadOnlyList<Stmt> BranchToStmts(PT.ControlStructureBodyContext? body)
    {
        if (body == null)
        {
            return Array.Empty<Stmt>();
        }
        if (body.block() != null)
        {
            return BuildBlock(body.block());
        }
        if (body.statement() is { } stmtCtx && BuildStatement(stmtCtx) is { } stmt)
        {
            return new[] { stmt };
        }
        return Array.Empty<Stmt>();
    }

    private Expr BranchToExpr(PT.ControlStructureBodyContext? body)
    {
        if (body == null)
        {
            return Placeholder(new TextSpan(0, 0));
        }
        var stmts = BranchToStmts(body);
        if (stmts.Count == 1 && stmts[0] is ExprStmt exprStmt)
        {
            return exprStmt.Expr;
        }
        if (stmts.Count == 1 && stmts[0] is Return ret)
        {
            if (ret.Value != null)
            {
                return ret.Value;
            }
            Unsupported(SpanOf(body), "bare return in if-expression branch");
            return Placeholder(SpanOf(body));
        }
        if (stmts.Count == 0)
        {
            Unsupported(SpanOf(body), "empty if-expression branch");
            return Placeholder(SpanOf(body));
        }
        Unsupported(SpanOf(body), "multi-statement if-expression branch");
        foreach (var stmt in stmts)
        {
            if (stmt is ExprStmt es)
            {
                return es.Expr;
            }
            if (stmt is Return r && r.Value != null)
            {
                return r.Value;
            }
        }
        return Placeholder(SpanOf(body));
    }

    // Unwrap single-chain expression contexts down to an atomic expression, if any.
    private static PT.AtomicExpressionContext? UnwrapExpression(PT.ExpressionContext? ctx)
    {
        if (ctx == null || ctx.equalityOperation() != null || ctx.CONJ() != null || ctx.DISJ() != null
            || ctx.comparison() != null)
        {
            return null;
        }
        return ctx.infixExpression() != null ? UnwrapInfix(ctx.infixExpression()) : null;
    }

    private static PT.AtomicExpressionContext? UnwrapInfix(PT.InfixExpressionContext? ctx)
    {
        if (ctx == null || ctx.multiplicativeOperation() != null || ctx.additiveOperator() != null
            || (ctx.infixExpression()?.Length ?? 0) > 0
            || (ctx.typeOperation()?.Length ?? 0) > 0
            || ctx.simpleIdentifier() != null || ctx.ELVIS() != null
            || ctx.inOperator() != null || ctx.isOperator() != null
            || ctx.RANGE() != null || ctx.RANGE_UNTIL() != null)
        {
            return null;
        }
        return ctx.prefixUnaryExpression() != null ? UnwrapPrefix(ctx.prefixUnaryExpression()) : null;
    }

    private static PT.AtomicExpressionContext? UnwrapPrefix(PT.PrefixUnaryExpressionContext? ctx)
    {
        if (ctx == null || (ctx.prefixUnaryOperation()?.Length ?? 0) > 0)
        {
            return null;
        }
        return UnwrapPostfix(ctx.postfixUnaryExpression());
    }

    private static PT.AtomicExpressionContext? UnwrapPostfix(PT.PostfixUnaryExpressionContext? ctx)
    {
        if (ctx == null
            || (ctx.postfixCallChain()?.Length ?? 0) > 0
            || (ctx.postfixUnaryOperation()?.Length ?? 0) > 0)
        {
            return null;
        }
        return ctx.atomicExpression();
    }

    // ---- expressions --------------------------------------------------------

    public Expr BuildExpr(PT.ExpressionContext? ctx)
    {
        if (ctx == null)
        {
            return Placeholder(new TextSpan(0, 0));
        }
        if (ctx.equalityOperation() is { } eq)
        {
            var op = eq.GetText();
            if (op is not ("==" or "!="))
            {
                Unsupported(SpanOf(eq), $"equality operator '{op}'");
            }
            var operands = ctx.expression() ?? Array.Empty<PT.ExpressionContext>();
            var lhs = operands.Length > 0 ? BuildExpr(operands[0]) : Placeholder(SpanOf(ctx));
            var rhs = operands.Length > 1 ? BuildExpr(operands[1]) : Placeholder(SpanOf(ctx));
            return new Binary(op, lhs, rhs, SpanOf(ctx));
        }
        if (ctx.CONJ() != null || ctx.DISJ() != null)
        {
            var op = ctx.CONJ() != null ? "&&" : "||";
            var operands = ctx.expression() ?? Array.Empty<PT.ExpressionContext>();
            var lhs = operands.Length > 0 ? BuildExpr(operands[0]) : Placeholder(SpanOf(ctx));
            var rhs = operands.Length > 1 ? BuildExpr(operands[1]) : Placeholder(SpanOf(ctx));
            return new Binary(op, lhs, rhs, SpanOf(ctx));
        }
        if (ctx.comparison() is { } comparison)
        {
            return BuildComparison(comparison);
        }
        if (ctx.infixExpression() is { } infix)
        {
            return BuildInfix(infix);
        }
        Unsupported(SpanOf(ctx), "expression");
        return Placeholder(SpanOf(ctx));
    }

    private Expr BuildComparison(PT.ComparisonContext ctx)
    {
        var op = ctx.comparisonOperator()?.GetText() ?? string.Empty;
        var operands = ctx.infixExpression() ?? Array.Empty<PT.InfixExpressionContext>();
        var lhs = operands.Length > 0 ? BuildInfix(operands[0]) : Placeholder(SpanOf(ctx));
        var rhs = operands.Length > 1 ? BuildInfix(operands[1]) : Placeholder(SpanOf(ctx));
        return new Binary(op, lhs, rhs, SpanOf(ctx));
    }

    private Expr BuildInfix(PT.InfixExpressionContext ctx)
    {
        if (ctx.multiplicativeOperation() is { } mult)
        {
            var operands = ctx.infixExpression() ?? Array.Empty<PT.InfixExpressionContext>();
            var lhs = operands.Length > 0 ? BuildInfix(operands[0]) : Placeholder(SpanOf(ctx));
            var rhs = operands.Length > 1 ? BuildInfix(operands[1]) : Placeholder(SpanOf(ctx));
            return new Binary(mult.GetText(), lhs, rhs, SpanOf(ctx));
        }
        if (ctx.additiveOperator() is { } add)
        {
            var operands = ctx.infixExpression() ?? Array.Empty<PT.InfixExpressionContext>();
            var lhs = operands.Length > 0 ? BuildInfix(operands[0]) : Placeholder(SpanOf(ctx));
            var rhs = operands.Length > 1 ? BuildInfix(operands[1]) : Placeholder(SpanOf(ctx));
            return new Binary(add.GetText(), lhs, rhs, SpanOf(ctx));
        }
        var nested = ctx.infixExpression() ?? Array.Empty<PT.InfixExpressionContext>();
        if (nested.Length > 0
            || ctx.simpleIdentifier() != null || ctx.ELVIS() != null
            || ctx.inOperator() != null || ctx.isOperator() != null
            || ctx.RANGE() != null || ctx.RANGE_UNTIL() != null)
        {
            Unsupported(SpanOf(ctx), "range/elvis/infix-call/in/is expression");
            var first = nested.Length > 0 ? BuildInfix(nested[0]) : Placeholder(SpanOf(ctx));
            if (nested.Length > 1)
            {
                _ = BuildInfix(nested[1]);
            }
            return first;
        }

        var expr = ctx.prefixUnaryExpression() != null
            ? BuildPrefixUnary(ctx.prefixUnaryExpression())
            : Placeholder(SpanOf(ctx));
        if ((ctx.typeOperation()?.Length ?? 0) > 0)
        {
            Unsupported(SpanOf(ctx), "type operation ('as'/'is' cast)");
        }
        return expr;
    }

    private Expr BuildPrefixUnary(PT.PrefixUnaryExpressionContext ctx)
    {
        var expr = ctx.postfixUnaryExpression() != null
            ? BuildPostfix(ctx.postfixUnaryExpression())
            : Placeholder(SpanOf(ctx));
        var ops = ctx.prefixUnaryOperation() ?? Array.Empty<PT.PrefixUnaryOperationContext>();
        for (var i = ops.Length - 1; i >= 0; i--)
        {
            var op = ops[i];
            if (op.SUB() != null)
            {
                expr = new Unary("-", expr, SpanOf(ctx));
            }
            else if (op.EXCL() != null && op.EXCL_EXCL() == null)
            {
                expr = new Unary("!", expr, SpanOf(ctx));
            }
            else
            {
                Unsupported(SpanOf(op), $"prefix operator '{op.GetText()}'");
            }
        }
        return expr;
    }

    private Expr BuildPostfix(PT.PostfixUnaryExpressionContext ctx)
    {
        var expr = ctx.atomicExpression() != null
            ? BuildAtomic(ctx.atomicExpression())
            : Placeholder(SpanOf(ctx));

        foreach (var postOp in ctx.postfixUnaryOperation() ?? Array.Empty<PT.PostfixUnaryOperationContext>())
        {
            Unsupported(SpanOf(postOp), $"postfix operation '{postOp.GetText()}' (member access/index/++/!!)");
        }

        foreach (var chain in ctx.postfixCallChain() ?? Array.Empty<PT.PostfixCallChainContext>())
        {
            if (chain.annotatedLambda() != null)
            {
                Unsupported(SpanOf(chain.annotatedLambda()), "lambda argument");
            }
            foreach (var suffix in chain.callSuffixWithoutLambda()
                         ?? Array.Empty<PT.CallSuffixWithoutLambdaContext>())
            {
                if (suffix.typeArguments() != null)
                {
                    Unsupported(SpanOf(suffix.typeArguments()), "type arguments in call");
                }
                var argsCtx = suffix.valueArguments();
                if (argsCtx == null)
                {
                    Unsupported(SpanOf(suffix), "call without arguments");
                    continue;
                }
                var args = new List<Expr>();
                foreach (var argCtx in argsCtx.valueArgument() ?? Array.Empty<PT.ValueArgumentContext>())
                {
                    if (argCtx.simpleIdentifier() != null)
                    {
                        Unsupported(SpanOf(argCtx), "named argument");
                    }
                    if (argCtx.MULT() != null)
                    {
                        Unsupported(SpanOf(argCtx), "spread argument");
                    }
                    args.Add(argCtx.expression() != null
                        ? BuildExpr(argCtx.expression())
                        : Placeholder(SpanOf(argCtx)));
                }
                if (expr is NameRef nameRef)
                {
                    expr = new Call(nameRef.Name, args, SpanOf(ctx));
                }
                else
                {
                    Unsupported(SpanOf(ctx), "call on a non-name expression");
                }
            }
        }
        return expr;
    }

    private Expr BuildAtomic(PT.AtomicExpressionContext ctx)
    {
        if (ctx.parenthesizedExpression() is { } paren)
        {
            return paren.expression() != null ? BuildExpr(paren.expression()) : Placeholder(SpanOf(ctx));
        }
        if (ctx.literalConstant() is { } literal)
        {
            return BuildLiteral(literal);
        }
        if (ctx.simpleIdentifier() is { } id)
        {
            return new NameRef(id.GetText(), SpanOf(id));
        }
        if (ctx.ifExpression() is { } ifCtx)
        {
            return BuildIfExpr(ifCtx);
        }
        if (ctx.jumpExpression() is { } jump)
        {
            // Returns are handled at statement level; anywhere else they have no value.
            if (jump.RETURN() != null)
            {
                Unsupported(SpanOf(jump), "return used as a value expression");
            }
            else
            {
                Unsupported(SpanOf(jump), "jump expression (throw/continue/break)");
            }
            return Placeholder(SpanOf(ctx));
        }
        Unsupported(SpanOf(ctx), "atomic expression");
        return Placeholder(SpanOf(ctx));
    }

    private Expr BuildIfExpr(PT.IfExpressionContext ctx)
    {
        var (cond, _, _) = ParseIfBranchesForExpr(ctx, out var thenExpr, out var elseExpr);
        return new IfExpr(cond, thenExpr, elseExpr, SpanOf(ctx));
    }

    private (Expr Cond, Expr Then, Expr Else) ParseIfBranchesForExpr(
        PT.IfExpressionContext ctx, out Expr thenExpr, out Expr elseExpr)
    {
        var cond = ctx.expression() != null ? BuildExpr(ctx.expression()) : Placeholder(SpanOf(ctx));
        var bodies = ctx.controlStructureBody() ?? Array.Empty<PT.ControlStructureBodyContext>();
        thenExpr = bodies.Length > 0 ? BranchToExpr(bodies[0]) : Placeholder(SpanOf(ctx));
        if (ctx.ELSE() == null || bodies.Length < 2)
        {
            Unsupported(SpanOf(ctx), "if-expression without an else branch");
            elseExpr = Placeholder(SpanOf(ctx));
        }
        else
        {
            elseExpr = BranchToExpr(bodies[1]);
        }
        return (cond, thenExpr, elseExpr);
    }

    private Expr BuildLiteral(PT.LiteralConstantContext ctx)
    {
        var span = SpanOf(ctx);
        if (ctx.BooleanLiteral() is { } boolToken)
        {
            return new BoolLiteral(boolToken.GetText() == "true", span);
        }
        if (ctx.IntegerLiteral() is { } intToken)
        {
            return new IntLiteral(ParseDecimal(intToken.GetText(), span), span);
        }
        if (ctx.HexLiteral() is { } hexToken)
        {
            return new IntLiteral(ParseBased(hexToken.GetText(), 16, span), span);
        }
        if (ctx.BinLiteral() is { } binToken)
        {
            return new IntLiteral(ParseBased(binToken.GetText(), 2, span), span);
        }
        if (ctx.LongLiteral() is { } longToken)
        {
            Unsupported(span, "long literal");
            return new IntLiteral(ParseLongLike(longToken.GetText(), span), span);
        }
        if (ctx.UnsignedLiteral() is { } unsignedToken)
        {
            Unsupported(span, "unsigned literal");
            return new IntLiteral(ParseLongLike(unsignedToken.GetText(), span), span);
        }
        // RealLiteral, string/char/null literals and anything else: unsupported.
        Unsupported(span, "literal");
        return Placeholder(span);
    }

    private long ParseDecimal(string text, TextSpan span)
    {
        var clean = text.Replace("_", string.Empty);
        if (long.TryParse(clean, NumberStyles.Integer, CultureInfo.InvariantCulture, out var value))
        {
            return value;
        }
        Unsupported(span, $"integer literal '{text}'");
        return 0;
    }

    private long ParseBased(string text, int radix, TextSpan span)
    {
        var clean = text.Replace("_", string.Empty);
        if (clean.StartsWith("0x", StringComparison.OrdinalIgnoreCase)
            || clean.StartsWith("0b", StringComparison.OrdinalIgnoreCase))
        {
            clean = clean.Substring(2);
        }
        try
        {
            return Convert.ToInt64(clean, radix);
        }
        catch
        {
            Unsupported(span, $"integer literal '{text}'");
            return 0;
        }
    }

    private long ParseLongLike(string text, TextSpan span)
    {
        var clean = text.Replace("_", string.Empty);
        if (clean.EndsWith("L", StringComparison.OrdinalIgnoreCase))
        {
            clean = clean.Substring(0, clean.Length - 1);
        }
        if (clean.EndsWith("u", StringComparison.OrdinalIgnoreCase))
        {
            clean = clean.Substring(0, clean.Length - 1);
            if (clean.EndsWith("L", StringComparison.OrdinalIgnoreCase))
            {
                clean = clean.Substring(0, clean.Length - 1);
            }
        }
        if (clean.StartsWith("0x", StringComparison.OrdinalIgnoreCase))
        {
            return ParseBased(clean, 16, span);
        }
        if (clean.StartsWith("0b", StringComparison.OrdinalIgnoreCase))
        {
            return ParseBased(clean, 2, span);
        }
        return ParseDecimal(clean, span);
    }
}
