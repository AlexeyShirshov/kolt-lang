using Microsoft.CodeAnalysis.Text;

namespace Kolt.Frontend.Prototype;

/// <summary>Experimental ownership vocabulary from the adapted grammar (issue #49 spike).</summary>
public enum Ownership
{
    None,
    Owned,
    Borrow,
    Move,
}

/// <summary>Base type for every AST node; each node carries its source <see cref="Span"/>.</summary>
public abstract record AstNode(TextSpan Span);

public sealed record SourceFile(
    string? PackageName,
    IReadOnlyList<FunctionDecl> Functions,
    TextSpan Span) : AstNode(Span);

public sealed record FunctionDecl(
    string Name,
    TextSpan NameSpan,
    IReadOnlyList<Parameter> Params,
    string ReturnTypeName,
    IReadOnlyList<Stmt> Body,
    Expr? ExpressionBody,
    bool IsExpressionBody,
    bool HasExplicitReturnType,
    TextSpan Span) : AstNode(Span);

public sealed record Parameter(
    string Name,
    string TypeName,
    Ownership Ownership,
    TextSpan NameSpan,
    TextSpan Span) : AstNode(Span);

public abstract record Stmt(TextSpan Span) : AstNode(Span);

public sealed record LocalDecl(
    string Name,
    string? TypeName,
    bool IsVar,
    Expr? Init,
    Ownership Ownership,
    TextSpan NameSpan,
    TextSpan Span) : Stmt(Span);

public sealed record Assign(
    string Name,
    Expr Value,
    TextSpan NameSpan,
    TextSpan Span) : Stmt(Span);

public sealed record Return(
    Expr? Value,
    TextSpan Span) : Stmt(Span);

public sealed record IfStmt(
    Expr Cond,
    IReadOnlyList<Stmt> ThenBlock,
    IReadOnlyList<Stmt>? ElseBlock,
    TextSpan Span) : Stmt(Span);

public sealed record BlockStmt(
    IReadOnlyList<Stmt> Statements,
    TextSpan Span) : Stmt(Span);

public sealed record ExprStmt(
    Expr Expr,
    TextSpan Span) : Stmt(Span);

public abstract record Expr(TextSpan Span) : AstNode(Span);

public sealed record IntLiteral(long Value, TextSpan Span) : Expr(Span);

public sealed record BoolLiteral(bool Value, TextSpan Span) : Expr(Span);

public sealed record NameRef(string Name, TextSpan Span) : Expr(Span);

public sealed record Call(
    string Name,
    IReadOnlyList<Expr> Args,
    TextSpan Span) : Expr(Span);

public sealed record Binary(
    string Op,
    Expr Lhs,
    Expr Rhs,
    TextSpan Span) : Expr(Span);

public sealed record Unary(
    string Op,
    Expr Inner,
    TextSpan Span) : Expr(Span);

public sealed record IfExpr(
    Expr Cond,
    Expr Then,
    Expr Else,
    TextSpan Span) : Expr(Span);
