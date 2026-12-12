using System.Collections.Immutable;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Text;

namespace Kolt.Frontend.Prototype;

/// <summary>
/// Diagnostic descriptors for the spike. Ids are stable and distinct per kind:
/// KSP0001 syntax error, KSP0002 unsupported construct in spike subset,
/// KSP0003 unknown name/function/type (unresolved), KSP0004 type mismatch,
/// KSP0005 duplicate definition, KSP0006 invalid assignment target,
/// KSP0007 missing definite return, KSP0008 invalid entry point (main),
/// KSP0009 missing initializer / declaration shape, KSP0010 backend/stdlib failure.
/// </summary>
public static class SpikeDiagnostics
{
    public static readonly DiagnosticDescriptor SyntaxError = new(
        "KSP0001", "Syntax error", "{0}", "Syntax", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor Unsupported = new(
        "KSP0002", "Unsupported construct", "{0}", "Syntax", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor Unresolved = new(
        "KSP0003", "Unresolved reference", "{0}", "Semantic", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor TypeMismatch = new(
        "KSP0004", "Type mismatch", "{0}", "Semantic", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor Duplicate = new(
        "KSP0005", "Duplicate definition", "{0}", "Semantic", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor InvalidAssignment = new(
        "KSP0006", "Invalid assignment", "{0}", "Semantic", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor MissingReturn = new(
        "KSP0007", "Missing return", "{0}", "Semantic", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor InvalidEntryPoint = new(
        "KSP0008", "Invalid entry point", "{0}", "Semantic", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor DeclarationShape = new(
        "KSP0009", "Invalid declaration", "{0}", "Syntax", DiagnosticSeverity.Error, true);
    public static readonly DiagnosticDescriptor Backend = new(
        "KSP0010", "Backend error", "{0}", "Backend", DiagnosticSeverity.Error, true);

    public static Diagnostic Create(
        DiagnosticDescriptor descriptor, string sourcePath, SourceText sourceText, TextSpan span, string message)
    {
        var clamped = Clamp(span, sourceText.Length);
        LinePositionSpan lineSpan;
        try
        {
            lineSpan = sourceText.Lines.GetLinePositionSpan(clamped);
        }
        catch
        {
            lineSpan = new LinePositionSpan(new LinePosition(0, 0), new LinePosition(0, 0));
        }
        var location = Location.Create(sourcePath, clamped, lineSpan);
        return Diagnostic.Create(descriptor, location, message);
    }

    public static TextSpan Clamp(TextSpan span, int textLength)
    {
        if (textLength <= 0)
        {
            return new TextSpan(0, 0);
        }
        var start = Math.Clamp(span.Start, 0, textLength - 1);
        var length = Math.Clamp(span.Length, 0, textLength - start);
        // Keep at least a 1-char span inside a non-empty text when the caller asked for one.
        if (span.Length > 0 && length == 0)
        {
            length = 1;
        }
        return new TextSpan(start, length);
    }

    public static ImmutableArray<Diagnostic> ToImmutable(List<Diagnostic> diagnostics) =>
        diagnostics.Count == 0 ? ImmutableArray<Diagnostic>.Empty : diagnostics.ToImmutableArray();
}
