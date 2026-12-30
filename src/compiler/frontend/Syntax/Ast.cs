using Microsoft.CodeAnalysis.Text;

namespace Kolt.Frontend.Syntax;

/// <summary>
/// Experimental ownership vocabulary recognized by the adapted grammar (#49, promoted by #59).
/// The parser only records the modifier; no ownership semantics are defined and the final
/// syntax is not frozen. The executable-admission path rejects any non-<see cref="None"/> value.
/// </summary>
public enum OwnershipModifier
{
    None,
    Owned,
    Borrow,
    Move,
}

/// <summary>Base type for every syntax-tree node; each node carries its authored source span.</summary>
public abstract record AstNode(TextSpan Span);

/// <summary>A parsed .kolt file: package and imports (unresolved), functions and their bodies.</summary>
public sealed record SourceFile(
    string? PackageName,
    TextSpan? PackageSpan,
    IReadOnlyList<ImportDecl> Imports,
    IReadOnlyList<FunctionDecl> Functions,
    TextSpan Span) : AstNode(Span);

/// <summary>An import declaration. Paths are carried as authored; resolution belongs to later stages.</summary>
public sealed record ImportDecl(string Path, TextSpan Span) : AstNode(Span);

/// <summary>
/// A top-level function. <see cref="ReturnType"/> is <see langword="null"/> when the source
/// omits it (implicit <c>Unit</c>).
/// </summary>
public sealed record FunctionDecl(
    string Name,
    TextSpan NameSpan,
    IReadOnlyList<Parameter> Parameters,
    TypeRef? ReturnType,
    IReadOnlyList<Stmt> Body,
    Expr? ExpressionBody,
    TextSpan Span) : AstNode(Span)
{
    public bool IsExpressionBody => ExpressionBody is not null;
}

/// <summary>A value parameter with its authored type and optional experimental ownership modifier.</summary>
public sealed record Parameter(
    string Name,
    TextSpan NameSpan,
    TypeRef Type,
    OwnershipModifier Ownership,
    TextSpan? OwnershipSpan,
    TextSpan Span) : AstNode(Span);

/// <summary>
/// A simple named type reference. Only dotted names without generic arguments, nullability or
/// function-type syntax are part of the supported subset; complex type syntax is rejected with a
/// diagnostic and recovered as raw source text.
/// </summary>
public sealed record TypeRef(string Name, TextSpan Span) : AstNode(Span);

public abstract record Stmt(TextSpan Span) : AstNode(Span);

/// <summary>
/// A local <c>val</c>/<c>var</c> declaration. <see cref="Initializer"/> is <see langword="null"/>
/// when the source omits it; definite assignment is a later semantic stage.
/// </summary>
public sealed record LocalDecl(
    string Name,
    TextSpan NameSpan,
    TypeRef? DeclaredType,
    bool IsMutable,
    Expr? Initializer,
    OwnershipModifier Ownership,
    TextSpan? OwnershipSpan,
    TextSpan Span) : Stmt(Span);

public sealed record ExpressionStmt(Expr Expression, TextSpan Span) : Stmt(Span);

/// <summary>An assignment with <c>=</c>; <see cref="Target"/> is a name or index expression.</summary>
public sealed record AssignmentStmt(Expr Target, Expr Value, TextSpan Span) : Stmt(Span);

public sealed record ReturnStmt(Expr? Value, TextSpan Span) : Stmt(Span);

public sealed record IfStmt(
    Expr Condition,
    IReadOnlyList<Stmt> ThenBody,
    IReadOnlyList<Stmt>? ElseBody,
    TextSpan Span) : Stmt(Span);

public sealed record WhileStmt(Expr Condition, IReadOnlyList<Stmt> Body, TextSpan Span) : Stmt(Span);

public abstract record Expr(TextSpan Span) : AstNode(Span);

public sealed record IntLiteral(long Value, TextSpan Span) : Expr(Span);

public sealed record BoolLiteral(bool Value, TextSpan Span) : Expr(Span);

public sealed record NameExpr(string Name, TextSpan Span) : Expr(Span);

/// <summary>A call whose callee is a simple name (the supported call form).</summary>
public sealed record CallExpr(
    string CalleeName,
    TextSpan CalleeSpan,
    IReadOnlyList<Expr> Arguments,
    TextSpan Span) : Expr(Span);

public sealed record MemberAccessExpr(
    Expr Receiver,
    string MemberName,
    TextSpan MemberSpan,
    TextSpan Span) : Expr(Span);

public sealed record IndexExpr(Expr Receiver, Expr Index, TextSpan Span) : Expr(Span);

public sealed record BinaryExpr(string Operator, Expr Left, Expr Right, TextSpan Span) : Expr(Span);

public sealed record UnaryExpr(string Operator, Expr Operand, TextSpan Span) : Expr(Span);

public sealed record IfExpr(Expr Condition, Expr ThenBranch, Expr ElseBranch, TextSpan Span) : Expr(Span);

/// <summary>
/// Recovery node produced only where an unsupported expression was rejected. A tree containing
/// this node is never a successful parse: the corresponding diagnostic is always present.
/// </summary>
public sealed record ErrorExpr(TextSpan Span) : Expr(Span);
