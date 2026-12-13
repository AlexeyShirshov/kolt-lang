using System.Collections.Immutable;
using Antlr4.Runtime;
using Kolt.Frontend.Parsing;
using Kolt.Frontend.Syntax;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Text;
using GrammarLexer = Kolt.Frontend.Grammar.KotlinLexer;
using GrammarParser = Kolt.Frontend.Grammar.KotlinParser;

namespace Kolt.Frontend;

/// <summary>
/// Result of a syntax parse. <see cref="SourceFile"/> is <see langword="null"/> when the input
/// contains a hard syntax error; an unsupported-but-well-formed construct leaves a recovery tree
/// and always carries a <c>KFE0002</c> diagnostic. Never treat a non-null tree as admission: use
/// <see cref="HasErrors"/> or <see cref="KoltFrontend.CheckExecutable"/>.
/// </summary>
public sealed record ParseResult(SourceFile? SourceFile, ImmutableArray<Diagnostic> Diagnostics)
{
    public bool HasErrors => Diagnostics.Any(d => d.Severity == DiagnosticSeverity.Error);
}

/// <summary>
/// Result of executable-path admission. <see cref="Accepted"/> is true only when the file parses
/// within the supported subset and contains no experimental ownership construct.
/// </summary>
public sealed record ExecutableCheckResult(SourceFile? SourceFile, ImmutableArray<Diagnostic> Diagnostics)
{
    public bool HasErrors => Diagnostics.Any(d => d.Severity == DiagnosticSeverity.Error);

    public bool Accepted => SourceFile is not null && !HasErrors;
}

/// <summary>
/// Entry point of the .NET frontend parser component: authored <c>.kolt</c> text in, a stable
/// syntax AST with source spans and Roslyn diagnostics out. No Kotlin shadow file, JVM frontend,
/// binder or BIR emitter participates.
/// </summary>
public static class KoltFrontend
{
    /// <summary>Parse the supported <c>.kolt</c> syntax subset.</summary>
    public static ParseResult Parse(string sourceText, string sourcePath)
    {
        ArgumentNullException.ThrowIfNull(sourceText);
        ArgumentException.ThrowIfNullOrEmpty(sourcePath);

        var source = SourceText.From(sourceText);
        var diagnostics = new List<Diagnostic>();
        var sawSyntaxError = false;

        try
        {
            var lexer = new GrammarLexer(new AntlrInputStream(sourceText));
            lexer.RemoveErrorListeners();
            lexer.AddErrorListener(new LexerErrorListener(sourcePath, source, diagnostics));

            var tokens = new CommonTokenStream(lexer);
            var parser = new GrammarParser(tokens);
            parser.RemoveErrorListeners();
            parser.AddErrorListener(new ParserErrorListener(sourcePath, source, diagnostics, () => sawSyntaxError = true));

            var tree = parser.kotlinFile();
            sawSyntaxError |= diagnostics.Any(d => d.Id == FrontendDiagnostics.SyntaxErrorId);

            var builder = new AstBuilder(sourcePath, source);
            var ast = builder.Build(tree);
            if (sawSyntaxError)
            {
                // Recovery-node analysis of a malformed file is not meaningful; report the syntax
                // failures only and return no tree.
                var syntaxOnly = diagnostics
                    .Where(d => d.Id == FrontendDiagnostics.SyntaxErrorId)
                    .ToList();
                return new ParseResult(null, FrontendDiagnostics.ToImmutableSorted(syntaxOnly));
            }

            diagnostics.AddRange(builder.Diagnostics);
            return new ParseResult(ast, FrontendDiagnostics.ToImmutableSorted(diagnostics));
        }
        catch (Exception exception) when (exception is not OutOfMemoryException)
        {
            // Malformed input must never throw out of the frontend: surface a spanned error instead.
            var span = new TextSpan(0, sourceText.Length > 0 ? 1 : 0);
            diagnostics.Add(FrontendDiagnostics.Create(
                FrontendDiagnostics.SyntaxError,
                sourcePath,
                source,
                span,
                $"parse failed: {exception.Message}"));
            return new ParseResult(null, FrontendDiagnostics.ToImmutableSorted(diagnostics));
        }
    }

    /// <summary>
    /// Parse and apply executable-path admission. Experimental ownership modifiers are rejected
    /// here with a source-located <c>KFE0003</c>; ownership semantics are not implemented and the
    /// final ownership syntax is not frozen.
    /// </summary>
    public static ExecutableCheckResult CheckExecutable(string sourceText, string sourcePath)
    {
        var parse = Parse(sourceText, sourcePath);
        var diagnostics = parse.Diagnostics.ToBuilder();

        if (parse.SourceFile is { } ast)
        {
            var source = SourceText.From(sourceText);
            OwnershipScanner.Collect(ast, (modifier, span) =>
                diagnostics.Add(FrontendDiagnostics.Create(
                    FrontendDiagnostics.OwnershipNotSupported,
                    sourcePath,
                    source,
                    span,
                    $"ownership modifier '{AstBuilder.OwnershipWord(modifier)}' is not supported on the executable path; ownership semantics are not implemented")));
        }

        return new ExecutableCheckResult(parse.SourceFile, FrontendDiagnostics.ToImmutableSorted(diagnostics.ToList()));
    }
}

internal sealed class ParserErrorListener : BaseErrorListener
{
    private readonly string _sourcePath;
    private readonly SourceText _sourceText;
    private readonly List<Diagnostic> _diagnostics;
    private readonly Action _markSyntaxError;

    public ParserErrorListener(
        string sourcePath,
        SourceText sourceText,
        List<Diagnostic> diagnostics,
        Action markSyntaxError)
    {
        _sourcePath = sourcePath;
        _sourceText = sourceText;
        _diagnostics = diagnostics;
        _markSyntaxError = markSyntaxError;
    }

    public override void SyntaxError(
        TextWriter output,
        IRecognizer recognizer,
        IToken? offendingSymbol,
        int line,
        int charPositionInLine,
        string message,
        RecognitionException? exception)
    {
        _markSyntaxError();
        var span = offendingSymbol is { StartIndex: >= 0 }
            ? new TextSpan(
                offendingSymbol.StartIndex,
                Math.Max(0, offendingSymbol.StopIndex - offendingSymbol.StartIndex + 1))
            : SpanAt(line, charPositionInLine);
        Add(span, message);
    }

    private void Add(TextSpan span, string message) =>
        _diagnostics.Add(FrontendDiagnostics.Create(
            FrontendDiagnostics.SyntaxError,
            _sourcePath,
            _sourceText,
            span,
            message));

    private TextSpan SpanAt(int line, int charPositionInLine)
    {
        if (line >= 1 && line <= _sourceText.Lines.Count)
        {
            var lineObject = _sourceText.Lines[line - 1];
            var offset = lineObject.Start + Math.Max(0, charPositionInLine);
            return new TextSpan(offset, offset < _sourceText.Length ? 1 : 0);
        }
        return new TextSpan(0, 0);
    }
}

internal sealed class LexerErrorListener : IAntlrErrorListener<int>
{
    private readonly string _sourcePath;
    private readonly SourceText _sourceText;
    private readonly List<Diagnostic> _diagnostics;

    public LexerErrorListener(string sourcePath, SourceText sourceText, List<Diagnostic> diagnostics)
    {
        _sourcePath = sourcePath;
        _sourceText = sourceText;
        _diagnostics = diagnostics;
    }

    public void SyntaxError(
        TextWriter output,
        IRecognizer recognizer,
        int offendingSymbol,
        int line,
        int charPositionInLine,
        string message,
        RecognitionException? exception)
    {
        TextSpan span;
        if (line >= 1 && line <= _sourceText.Lines.Count)
        {
            var lineObject = _sourceText.Lines[line - 1];
            var offset = lineObject.Start + Math.Max(0, charPositionInLine);
            span = new TextSpan(offset, offset < _sourceText.Length ? 1 : 0);
        }
        else
        {
            span = new TextSpan(0, 0);
        }

        _diagnostics.Add(FrontendDiagnostics.Create(
            FrontendDiagnostics.SyntaxError,
            _sourcePath,
            _sourceText,
            span,
            message));
    }
}
