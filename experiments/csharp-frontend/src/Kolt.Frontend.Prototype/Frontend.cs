using System.Collections.Immutable;
using Antlr4.Runtime;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Text;
using GrammarLexer = Kolt.Frontend.Prototype.Grammar.KotlinLexer;
using GrammarParser = Kolt.Frontend.Prototype.Grammar.KotlinParser;

namespace Kolt.Frontend.Prototype;

public sealed record CompileResult(
    SourceFile? SourceFileAst,
    BoundModel? BoundModel,
    string? BirJson,
    ImmutableArray<Diagnostic> Diagnostics,
    bool Success);

public sealed record ParseResult(
    SourceFile? SourceFileAst,
    ImmutableArray<Diagnostic> Diagnostics);

/// <summary>Facade for the spike frontend: parse -> bind -> emit BIR, stopping at the first failing stage.</summary>
public static class Frontend
{
    public static CompileResult Compile(
        string sourceText, string sourcePath, string fileClass, string? stdlibRefPath)
    {
        var parse = Parse(sourceText, sourcePath);
        if (parse.SourceFileAst == null || HasErrors(parse.Diagnostics))
        {
            return new CompileResult(null, null, null, parse.Diagnostics, Success: false);
        }

        var codeText = SourceText.From(sourceText);
        var bind = Binder.Bind(parse.SourceFileAst, sourcePath, codeText);
        if (bind.Model == null || HasErrors(bind.Diagnostics))
        {
            return new CompileResult(parse.SourceFileAst, null, null, bind.Diagnostics, Success: false);
        }

        try
        {
            var bir = BirEmitter.Emit(bind.Model, new BirEmitOptions(fileClass, stdlibRefPath));
            return new CompileResult(parse.SourceFileAst, bind.Model, bir, bind.Diagnostics, Success: true);
        }
        catch (Exception ex)
        {
            var diagnostic = SpikeDiagnostics.Create(
                SpikeDiagnostics.Backend, sourcePath, codeText, new TextSpan(0, sourceText.Length > 0 ? 1 : 0),
                ex.Message);
            var diagnostics = bind.Diagnostics.Add(diagnostic);
            return new CompileResult(parse.SourceFileAst, bind.Model, null, diagnostics, Success: false);
        }
    }

    public static ParseResult Parse(string sourceText, string sourcePath)
    {
        var codeText = SourceText.From(sourceText);
        var diagnostics = new List<Diagnostic>();
        try
        {
            var input = new AntlrInputStream(sourceText);
            var lexer = new GrammarLexer(input);
            lexer.RemoveErrorListeners();
            lexer.AddErrorListener(new SpikeLexerErrorListener(sourcePath, codeText, diagnostics));

            var tokens = new CommonTokenStream(lexer);
            var parser = new GrammarParser(tokens);
            parser.RemoveErrorListeners();
            parser.AddErrorListener(new SpikeParserErrorListener(sourcePath, codeText, diagnostics));
            var tree = parser.kotlinFile();

            var builder = new AstBuilder(sourcePath, codeText);
            var ast = builder.Build(tree);
            diagnostics.AddRange(builder.Diagnostics);
            if (HasErrors(diagnostics) || ast == null)
            {
                return new ParseResult(null, SpikeDiagnostics.ToImmutable(diagnostics));
            }
            return new ParseResult(ast, SpikeDiagnostics.ToImmutable(diagnostics));
        }
        catch (Exception ex)
        {
            // Malformed input must never throw out of the frontend: surface it as a spanned error.
            var span = new TextSpan(0, sourceText.Length > 0 ? 1 : 0);
            diagnostics.Add(SpikeDiagnostics.Create(
                SpikeDiagnostics.SyntaxError, sourcePath, codeText, span,
                $"parse failed: {ex.Message}"));
            return new ParseResult(null, SpikeDiagnostics.ToImmutable(diagnostics));
        }
    }

    private static bool HasErrors(IEnumerable<Diagnostic> diagnostics) =>
        diagnostics.Any(d => d.Severity == DiagnosticSeverity.Error);

    private sealed class SpikeParserErrorListener : BaseErrorListener
    {
        private readonly string _sourcePath;
        private readonly SourceText _sourceText;
        private readonly List<Diagnostic> _diagnostics;

        public SpikeParserErrorListener(string sourcePath, SourceText sourceText, List<Diagnostic> diagnostics)
        {
            _sourcePath = sourcePath;
            _sourceText = sourceText;
            _diagnostics = diagnostics;
        }

        public override void SyntaxError(
            TextWriter outputStream, IRecognizer recognizer, IToken offendingToken, int line, int charPositionInLine,
            string msg, RecognitionException e)
        {
            TextSpan span;
            if (offendingToken != null && offendingToken.StartIndex >= 0 && _sourceText.Length > 0)
            {
                var start = offendingToken.StartIndex;
                var length = Math.Max(1, offendingToken.StopIndex - start + 1);
                span = SpikeDiagnostics.Clamp(new TextSpan(start, length), _sourceText.Length);
            }
            else
            {
                span = SpanAt(line, charPositionInLine);
            }
            _diagnostics.Add(SpikeDiagnostics.Create(
                SpikeDiagnostics.SyntaxError, _sourcePath, _sourceText, span, msg));
        }

        private TextSpan SpanAt(int line, int charPositionInLine)
        {
            if (line >= 1 && line <= _sourceText.Lines.Count)
            {
                var lineObj = _sourceText.Lines[line - 1];
                var offset = lineObj.Start + Math.Max(0, charPositionInLine);
                return SpikeDiagnostics.Clamp(new TextSpan(offset, 1), _sourceText.Length);
            }
            return new TextSpan(0, _sourceText.Length > 0 ? 1 : 0);
        }
    }

    // Lexer symbols are int (char codes) in this ANTLR runtime, so the lexer listener
    // only gets a line/column and produces a 1-char span there.
    private sealed class SpikeLexerErrorListener : IAntlrErrorListener<int>
    {
        private readonly string _sourcePath;
        private readonly SourceText _sourceText;
        private readonly List<Diagnostic> _diagnostics;

        public SpikeLexerErrorListener(string sourcePath, SourceText sourceText, List<Diagnostic> diagnostics)
        {
            _sourcePath = sourcePath;
            _sourceText = sourceText;
            _diagnostics = diagnostics;
        }

        public void SyntaxError(
            TextWriter outputStream, IRecognizer recognizer, int offendingSymbol, int line, int charPositionInLine,
            string msg, RecognitionException e)
        {
            TextSpan span;
            if (line >= 1 && line <= _sourceText.Lines.Count)
            {
                var lineObj = _sourceText.Lines[line - 1];
                var offset = lineObj.Start + Math.Max(0, charPositionInLine);
                span = SpikeDiagnostics.Clamp(new TextSpan(offset, 1), _sourceText.Length);
            }
            else
            {
                span = new TextSpan(0, _sourceText.Length > 0 ? 1 : 0);
            }
            _diagnostics.Add(SpikeDiagnostics.Create(
                SpikeDiagnostics.SyntaxError, _sourcePath, _sourceText, span, msg));
        }
    }
}
