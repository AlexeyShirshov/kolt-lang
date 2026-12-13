using System.Collections.Immutable;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Text;

namespace Kolt.Frontend;

/// <summary>
/// Stable diagnostic descriptors of the .NET frontend parser component.
/// </summary>
public static class FrontendDiagnostics
{
    public const string SyntaxErrorId = "KFE0001";
    public const string UnsupportedSyntaxId = "KFE0002";
    public const string OwnershipNotSupportedId = "KFE0003";

    public static readonly DiagnosticDescriptor SyntaxError = new(
        SyntaxErrorId,
        "Syntax error",
        "{0}",
        "Syntax",
        DiagnosticSeverity.Error,
        isEnabledByDefault: true);

    public static readonly DiagnosticDescriptor UnsupportedSyntax = new(
        UnsupportedSyntaxId,
        "Unsupported syntax",
        "{0}",
        "Syntax",
        DiagnosticSeverity.Error,
        isEnabledByDefault: true);

    public static readonly DiagnosticDescriptor OwnershipNotSupported = new(
        OwnershipNotSupportedId,
        "Ownership syntax is not supported on the executable path",
        "{0}",
        "Syntax",
        DiagnosticSeverity.Error,
        isEnabledByDefault: true);

    internal static Diagnostic Create(
        DiagnosticDescriptor descriptor,
        string sourcePath,
        SourceText sourceText,
        TextSpan span,
        string message)
    {
        var clamped = Clamp(span, sourceText.Length);
        LinePositionSpan lineSpan;
        try
        {
            lineSpan = sourceText.Lines.GetLinePositionSpan(clamped);
        }
        catch (ArgumentOutOfRangeException)
        {
            lineSpan = new LinePositionSpan(new LinePosition(0, 0), new LinePosition(0, 0));
        }

        return Diagnostic.Create(descriptor, Location.Create(sourcePath, clamped, lineSpan), message);
    }

    internal static TextSpan Clamp(TextSpan span, int textLength)
    {
        if (textLength <= 0)
        {
            return new TextSpan(0, 0);
        }

        var start = Math.Clamp(span.Start, 0, textLength);
        var length = Math.Clamp(span.Length, 0, textLength - start);
        return new TextSpan(start, length);
    }

    internal static ImmutableArray<Diagnostic> ToImmutableSorted(List<Diagnostic> diagnostics)
    {
        if (diagnostics.Count == 0)
        {
            return ImmutableArray<Diagnostic>.Empty;
        }

        return diagnostics
            .OrderBy(d => d.Location.SourceSpan.Start)
            .ThenBy(d => d.Location.SourceSpan.Length)
            .ThenBy(d => d.Id, StringComparer.Ordinal)
            .ToImmutableArray();
    }
}
