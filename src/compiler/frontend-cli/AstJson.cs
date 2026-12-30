using System.Text.Json;
using System.Text.Json.Nodes;
using Kolt.Frontend.Syntax;
using Microsoft.CodeAnalysis.Text;

namespace Kolt.Frontend.Cli;

/// <summary>Deterministic diagnostic JSON view of the stable syntax AST (CLI evidence output).</summary>
internal static class AstJson
{
    private static readonly JsonSerializerOptions Options = new() { WriteIndented = true };

    public static string Write(SourceFile file) => ToNode(file).ToJsonString(Options);

    private static JsonObject ToNode(SourceFile file) => new()
    {
        ["kind"] = "file",
        ["span"] = Span(file.Span),
        ["package"] = file.PackageName,
        ["packageSpan"] = file.PackageSpan is { } packageSpan ? Span(packageSpan) : null,
        ["imports"] = Array(file.Imports.Select(ToNode)),
        ["functions"] = Array(file.Functions.Select(ToNode)),
    };

    private static JsonObject ToNode(ImportDecl import) => new()
    {
        ["kind"] = "import",
        ["path"] = import.Path,
        ["span"] = Span(import.Span),
    };

    private static JsonObject ToNode(FunctionDecl function) => new()
    {
        ["kind"] = "function",
        ["name"] = function.Name,
        ["nameSpan"] = Span(function.NameSpan),
        ["parameters"] = Array(function.Parameters.Select(ToNode)),
        ["returnType"] = function.ReturnType is { } returnType ? ToNode(returnType) : null,
        ["body"] = Array(function.Body.Select(ToNode)),
        ["expressionBody"] = function.ExpressionBody is { } expressionBody ? ToNode(expressionBody) : null,
        ["span"] = Span(function.Span),
    };

    private static JsonObject ToNode(Parameter parameter) => new()
    {
        ["kind"] = "parameter",
        ["name"] = parameter.Name,
        ["nameSpan"] = Span(parameter.NameSpan),
        ["type"] = ToNode(parameter.Type),
        ["ownership"] = Ownership(parameter.Ownership),
        ["ownershipSpan"] = parameter.OwnershipSpan is { } span ? Span(span) : null,
        ["span"] = Span(parameter.Span),
    };

    private static JsonObject ToNode(TypeRef type) => new()
    {
        ["kind"] = "type",
        ["name"] = type.Name,
        ["span"] = Span(type.Span),
    };

    private static JsonObject ToNode(Stmt statement) => statement switch
    {
        LocalDecl local => new JsonObject
        {
            ["kind"] = "local",
            ["name"] = local.Name,
            ["nameSpan"] = Span(local.NameSpan),
            ["declaredType"] = local.DeclaredType is { } type ? ToNode(type) : null,
            ["mutable"] = local.IsMutable,
            ["initializer"] = local.Initializer is { } initializer ? ToNode(initializer) : null,
            ["ownership"] = Ownership(local.Ownership),
            ["ownershipSpan"] = local.OwnershipSpan is { } span ? Span(span) : null,
            ["span"] = Span(local.Span),
        },
        ExpressionStmt expressionStatement => new JsonObject
        {
            ["kind"] = "expressionStatement",
            ["expression"] = ToNode(expressionStatement.Expression),
            ["span"] = Span(expressionStatement.Span),
        },
        AssignmentStmt assignment => new JsonObject
        {
            ["kind"] = "assignment",
            ["target"] = ToNode(assignment.Target),
            ["value"] = ToNode(assignment.Value),
            ["span"] = Span(assignment.Span),
        },
        ReturnStmt returnStatement => new JsonObject
        {
            ["kind"] = "return",
            ["value"] = returnStatement.Value is { } value ? ToNode(value) : null,
            ["span"] = Span(returnStatement.Span),
        },
        IfStmt ifStatement => new JsonObject
        {
            ["kind"] = "if",
            ["condition"] = ToNode(ifStatement.Condition),
            ["then"] = Array(ifStatement.ThenBody.Select(ToNode)),
            ["else"] = ifStatement.ElseBody is { } elseBody ? Array(elseBody.Select(ToNode)) : null,
            ["span"] = Span(ifStatement.Span),
        },
        WhileStmt whileStatement => new JsonObject
        {
            ["kind"] = "while",
            ["condition"] = ToNode(whileStatement.Condition),
            ["body"] = Array(whileStatement.Body.Select(ToNode)),
            ["span"] = Span(whileStatement.Span),
        },
        _ => throw new InvalidOperationException($"unknown statement node {statement.GetType().Name}"),
    };

    private static JsonObject ToNode(Expr expression) => expression switch
    {
        IntLiteral intLiteral => new JsonObject
        {
            ["kind"] = "int",
            ["value"] = intLiteral.Value,
            ["span"] = Span(intLiteral.Span),
        },
        BoolLiteral boolLiteral => new JsonObject
        {
            ["kind"] = "bool",
            ["value"] = boolLiteral.Value,
            ["span"] = Span(boolLiteral.Span),
        },
        NameExpr name => new JsonObject
        {
            ["kind"] = "name",
            ["name"] = name.Name,
            ["span"] = Span(name.Span),
        },
        CallExpr call => new JsonObject
        {
            ["kind"] = "call",
            ["callee"] = call.CalleeName,
            ["calleeSpan"] = Span(call.CalleeSpan),
            ["arguments"] = Array(call.Arguments.Select(ToNode)),
            ["span"] = Span(call.Span),
        },
        MemberAccessExpr member => new JsonObject
        {
            ["kind"] = "member",
            ["receiver"] = ToNode(member.Receiver),
            ["member"] = member.MemberName,
            ["memberSpan"] = Span(member.MemberSpan),
            ["span"] = Span(member.Span),
        },
        IndexExpr index => new JsonObject
        {
            ["kind"] = "index",
            ["receiver"] = ToNode(index.Receiver),
            ["index"] = ToNode(index.Index),
            ["span"] = Span(index.Span),
        },
        BinaryExpr binary => new JsonObject
        {
            ["kind"] = "binary",
            ["operator"] = binary.Operator,
            ["left"] = ToNode(binary.Left),
            ["right"] = ToNode(binary.Right),
            ["span"] = Span(binary.Span),
        },
        UnaryExpr unary => new JsonObject
        {
            ["kind"] = "unary",
            ["operator"] = unary.Operator,
            ["operand"] = ToNode(unary.Operand),
            ["span"] = Span(unary.Span),
        },
        IfExpr ifExpression => new JsonObject
        {
            ["kind"] = "ifExpression",
            ["condition"] = ToNode(ifExpression.Condition),
            ["then"] = ToNode(ifExpression.ThenBranch),
            ["else"] = ToNode(ifExpression.ElseBranch),
            ["span"] = Span(ifExpression.Span),
        },
        ErrorExpr error => new JsonObject
        {
            ["kind"] = "error",
            ["span"] = Span(error.Span),
        },
        _ => throw new InvalidOperationException($"unknown expression node {expression.GetType().Name}"),
    };

    private static string Ownership(OwnershipModifier modifier) => modifier switch
    {
        OwnershipModifier.None => "none",
        OwnershipModifier.Owned => "owned",
        OwnershipModifier.Borrow => "borrow",
        OwnershipModifier.Move => "move",
        _ => throw new InvalidOperationException($"unknown ownership modifier {modifier}"),
    };

    private static JsonObject Span(TextSpan span) => new()
    {
        ["start"] = span.Start,
        ["length"] = span.Length,
    };

    private static JsonArray Array(IEnumerable<JsonNode> nodes) =>
        new(nodes.Select(node => (JsonNode?)node).ToArray());
}
