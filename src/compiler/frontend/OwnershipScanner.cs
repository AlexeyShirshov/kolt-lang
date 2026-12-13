using Kolt.Frontend.Syntax;
using Microsoft.CodeAnalysis.Text;

namespace Kolt.Frontend;

/// <summary>
/// Finds every experimental ownership modifier recorded by the parser. The executable-admission
/// path reports these as <c>KFE0003</c>; no ownership semantics are evaluated or erased.
/// </summary>
internal static class OwnershipScanner
{
    public static void Collect(SourceFile file, Action<OwnershipModifier, TextSpan> report)
    {
        foreach (var function in file.Functions)
        {
            foreach (var parameter in function.Parameters)
            {
                Report(parameter.Ownership, parameter.OwnershipSpan, report);
            }
            foreach (var statement in function.Body)
            {
                VisitStatement(statement, report);
            }
            if (function.ExpressionBody is { } expressionBody)
            {
                VisitExpression(expressionBody, report);
            }
        }
    }

    private static void VisitStatement(Stmt statement, Action<OwnershipModifier, TextSpan> report)
    {
        switch (statement)
        {
            case LocalDecl local:
                Report(local.Ownership, local.OwnershipSpan, report);
                if (local.Initializer is { } initializer)
                {
                    VisitExpression(initializer, report);
                }
                break;
            case ExpressionStmt expressionStatement:
                VisitExpression(expressionStatement.Expression, report);
                break;
            case AssignmentStmt assignment:
                VisitExpression(assignment.Target, report);
                VisitExpression(assignment.Value, report);
                break;
            case ReturnStmt { Value: { } value }:
                VisitExpression(value, report);
                break;
            case IfStmt ifStatement:
                VisitExpression(ifStatement.Condition, report);
                foreach (var nested in ifStatement.ThenBody)
                {
                    VisitStatement(nested, report);
                }
                foreach (var nested in ifStatement.ElseBody ?? Array.Empty<Stmt>())
                {
                    VisitStatement(nested, report);
                }
                break;
            case WhileStmt whileStatement:
                VisitExpression(whileStatement.Condition, report);
                foreach (var nested in whileStatement.Body)
                {
                    VisitStatement(nested, report);
                }
                break;
        }
    }

    private static void VisitExpression(Expr expression, Action<OwnershipModifier, TextSpan> report)
    {
        switch (expression)
        {
            case CallExpr call:
                foreach (var argument in call.Arguments)
                {
                    VisitExpression(argument, report);
                }
                break;
            case MemberAccessExpr memberAccess:
                VisitExpression(memberAccess.Receiver, report);
                break;
            case IndexExpr index:
                VisitExpression(index.Receiver, report);
                VisitExpression(index.Index, report);
                break;
            case BinaryExpr binary:
                VisitExpression(binary.Left, report);
                VisitExpression(binary.Right, report);
                break;
            case UnaryExpr unary:
                VisitExpression(unary.Operand, report);
                break;
            case IfExpr ifExpression:
                VisitExpression(ifExpression.Condition, report);
                VisitExpression(ifExpression.ThenBranch, report);
                VisitExpression(ifExpression.ElseBranch, report);
                break;
        }
    }

    private static void Report(
        OwnershipModifier modifier,
        TextSpan? span,
        Action<OwnershipModifier, TextSpan> report)
    {
        if (modifier != OwnershipModifier.None && span is { } ownershipSpan)
        {
            report(modifier, ownershipSpan);
        }
    }
}
