using Kolt.Frontend.Syntax;
using Microsoft.CodeAnalysis;
using NUnit.Framework;

namespace Kolt.Frontend.Tests;

[TestFixture]
public sealed class ParserTests
{
    [TestCase("fib.kolt")]
    [TestCase("kernel.kolt")]
    [TestCase("declarations.kolt")]
    [TestCase("soft-keywords.kolt")]
    public void SupportedFixture_ParsesWithoutDiagnostics(string fixture)
    {
        var source = Fixtures.Read("positive", fixture);

        var result = KoltFrontend.Parse(source, fixture);

        Assert.That(result.Diagnostics, Is.Empty, DiagnosticsText(result.Diagnostics));
        Assert.That(result.SourceFile, Is.Not.Null);
    }

    [Test]
    public void Fib_AstCarriesNamesTypesAndSpans()
    {
        var source = Fixtures.Read("positive", "fib.kolt");

        var result = KoltFrontend.Parse(source, "fib.kolt");

        var file = result.SourceFile;
        Assert.That(file, Is.Not.Null);
        Assert.That(file!.Functions.Select(f => f.Name), Is.EqualTo(new[] { "fib", "main" }));

        var fib = file.Functions[0];
        Assert.That(fib.ReturnType?.Name, Is.EqualTo("Int"));
        Assert.That(fib.Parameters, Has.Count.EqualTo(1));
        Assert.That(fib.Parameters[0].Name, Is.EqualTo("n"));
        Assert.That(fib.Parameters[0].Type.Name, Is.EqualTo("Int"));
        Assert.That(Fixtures.TextAt(source, fib.NameSpan), Is.EqualTo("fib"));
        Assert.That(Fixtures.TextAt(source, fib.Parameters[0].NameSpan), Is.EqualTo("n"));
        Assert.That(fib.Body.OfType<IfStmt>(), Is.Not.Empty);

        var main = file.Functions[1];
        Assert.That(main.Parameters, Is.Empty);
        Assert.That(main.ReturnType, Is.Null, "omitted return type is implicit Unit");
        Assert.That(main.Body.Single(), Is.TypeOf<ExpressionStmt>());

        Fixtures.AssertSpanInside(source, file.Span);
        Fixtures.AssertSpanInside(source, fib.Span);
        Fixtures.AssertSpanInside(source, main.Span);
    }

    [Test]
    public void Kernel_ParsesWhileArrayAndMemberAccessSyntax()
    {
        var source = Fixtures.Read("positive", "kernel.kolt");

        var result = KoltFrontend.Parse(source, "kernel.kolt");

        var function = result.SourceFile?.Functions.Single(f => f.Name == "sumSquares");
        Assert.That(function, Is.Not.Null);

        var values = function!.Body.OfType<LocalDecl>().Single(d => d.Name == "values");
        Assert.That(values.Initializer, Is.TypeOf<CallExpr>());
        Assert.That(((CallExpr)values.Initializer!).CalleeName, Is.EqualTo("IntArray"));

        var loop = function.Body.OfType<WhileStmt>().Single();
        Assert.That(loop.Condition, Is.TypeOf<BinaryExpr>());
        Assert.That(((BinaryExpr)loop.Condition).Operator, Is.EqualTo("<"));
        Assert.That(((BinaryExpr)loop.Condition).Right, Is.TypeOf<MemberAccessExpr>());
        Assert.That(((MemberAccessExpr)((BinaryExpr)loop.Condition).Right).MemberName, Is.EqualTo("size"));

        var indexedAssignment = loop.Body.OfType<AssignmentStmt>().First();
        Assert.That(indexedAssignment.Target, Is.TypeOf<IndexExpr>());
        var index = (IndexExpr)indexedAssignment.Target;
        Assert.That(index.Receiver, Is.TypeOf<NameExpr>());
        Assert.That(((NameExpr)index.Receiver).Name, Is.EqualTo("values"));
        Assert.That(Fixtures.TextAt(source, ((MemberAccessExpr)((BinaryExpr)loop.Condition).Right).MemberSpan),
            Is.EqualTo("size"));
    }

    [Test]
    public void Declarations_CarryPackageImportsAndExpressionBodies()
    {
        var source = Fixtures.Read("positive", "declarations.kolt");

        var result = KoltFrontend.Parse(source, "declarations.kolt");

        var file = result.SourceFile;
        Assert.That(file, Is.Not.Null);
        Assert.That(file!.PackageName, Is.EqualTo("sample.frontend"));
        Assert.That(file.Imports.Select(i => i.Path), Is.EqualTo(new[] { "sample.support.helper" }));

        var classify = file.Functions.Single(f => f.Name == "classify");
        Assert.That(classify.IsExpressionBody, Is.True);
        Assert.That(classify.ExpressionBody, Is.TypeOf<IfExpr>());
        Assert.That(classify.ReturnType?.Name, Is.EqualTo("Int"));

        var max = file.Functions.Single(f => f.Name == "max");
        Assert.That(max.IsExpressionBody, Is.False);
        Assert.That(max.Body.OfType<IfStmt>().Single().ElseBody, Is.Not.Null);
    }

    [Test]
    public void OwnershipWords_AreOrdinaryIdentifiers_WithoutCollision()
    {
        var source = Fixtures.Read("positive", "soft-keywords.kolt");

        var result = KoltFrontend.Parse(source, "soft-keywords.kolt");

        Assert.That(result.Diagnostics, Is.Empty, DiagnosticsText(result.Diagnostics));
        var file = result.SourceFile;
        Assert.That(file, Is.Not.Null);
        Assert.That(file!.PackageName, Is.EqualTo("owned.borrow"));
        Assert.That(file.Imports.Single().Path, Is.EqualTo("move.owned.borrow"));

        var function = file.Functions.Single(f => f.Name == "owned");
        Assert.That(function.Parameters.Select(p => p.Name), Is.EqualTo(new[] { "move", "borrow" }));
        Assert.That(function.Parameters.Select(p => p.Ownership),
            Is.All.EqualTo(OwnershipModifier.None), "identifier use must not read as a modifier");

        var owned = function.Body.OfType<LocalDecl>().Single(d => d.Name == "owned");
        Assert.That(owned.Ownership, Is.EqualTo(OwnershipModifier.None));
        var borrow = function.Body.OfType<LocalDecl>().Single(d => d.Name == "borrow");
        Assert.That(borrow.Ownership, Is.EqualTo(OwnershipModifier.None));
    }

    [Test]
    public void OwnershipSyntax_IsRecordedInTheAst_WithoutSemanticAdmission()
    {
        var source = Fixtures.Read("ownership", "executable-rejected.kolt");

        var result = KoltFrontend.Parse(source, "executable-rejected.kolt");

        Assert.That(result.Diagnostics, Is.Empty, DiagnosticsText(result.Diagnostics));
        var function = result.SourceFile?.Functions.Single(f => f.Name == "combine");
        Assert.That(function, Is.Not.Null);

        Assert.That(function!.Parameters[0].Ownership, Is.EqualTo(OwnershipModifier.Move));
        Assert.That(function.Parameters[1].Ownership, Is.EqualTo(OwnershipModifier.Borrow));
        Assert.That(Fixtures.TextAt(source, function.Parameters[0].OwnershipSpan!.Value), Is.EqualTo("move"));
        Assert.That(Fixtures.TextAt(source, function.Parameters[1].OwnershipSpan!.Value), Is.EqualTo("borrow"));

        var locals = function.Body.OfType<LocalDecl>().ToArray();
        Assert.That(locals[0].Ownership, Is.EqualTo(OwnershipModifier.Owned));
        Assert.That(locals[1].Ownership, Is.EqualTo(OwnershipModifier.Borrow));
        Assert.That(Fixtures.TextAt(source, locals[0].OwnershipSpan!.Value), Is.EqualTo("owned"));
        Assert.That(Fixtures.TextAt(source, locals[1].OwnershipSpan!.Value), Is.EqualTo("borrow"));
    }

    [Test]
    public void MalformedInput_ProducesSpannedSyntaxError_AndNoTree()
    {
        var source = Fixtures.Read("negative", "malformed.kolt");

        var result = KoltFrontend.Parse(source, "malformed.kolt");

        Assert.That(result.SourceFile, Is.Null);
        var error = result.Diagnostics.First(d => d.Id == FrontendDiagnostics.SyntaxErrorId);
        Assert.That(error.Severity, Is.EqualTo(DiagnosticSeverity.Error));
        Fixtures.AssertSpanInside(source, error.Location.SourceSpan);
        Assert.That(error.Location.GetLineSpan().StartLinePosition.Line, Is.GreaterThanOrEqualTo(0));
        Assert.That(result.Diagnostics.Select(d => d.Id), Is.All.EqualTo(FrontendDiagnostics.SyntaxErrorId),
            "a malformed file reports its syntax failures, not recovery-node unsupported noise");
    }

    [Test]
    public void UnterminatedBlock_ProducesSyntaxErrorAtEnd()
    {
        const string source = "fun main() {\n";

        var result = KoltFrontend.Parse(source, "unterminated.kolt");

        Assert.That(result.SourceFile, Is.Null);
        Assert.That(result.Diagnostics.Any(d => d.Id == FrontendDiagnostics.SyntaxErrorId), Is.True);
        Assert.That(result.Diagnostics.All(d => d.Location.SourceSpan.Start + d.Location.SourceSpan.Length <= source.Length),
            Is.True);
    }

    [Test]
    public void LexerError_ProducesSpannedSyntaxError_AndNoTree()
    {
        var source = Fixtures.Read("negative", "lexer-error.kolt");

        var result = KoltFrontend.Parse(source, "lexer-error.kolt");

        Assert.That(result.SourceFile, Is.Null);
        var error = result.Diagnostics.FirstOrDefault(d => d.Id == FrontendDiagnostics.SyntaxErrorId);
        Assert.That(error, Is.Not.Null, DiagnosticsText(result.Diagnostics));
        Fixtures.AssertSpanInside(source, error!.Location.SourceSpan);
    }

    [Test]
    public void EmptyFile_ParsesToAnEmptyTree()
    {
        var result = KoltFrontend.Parse(string.Empty, "empty.kolt");

        Assert.That(result.Diagnostics, Is.Empty);
        Assert.That(result.SourceFile, Is.Not.Null);
        Assert.That(result.SourceFile!.Functions, Is.Empty);
        Assert.That(result.SourceFile.Imports, Is.Empty);
        Assert.That(result.SourceFile.PackageName, Is.Null);
    }

    [TestCase("class-declaration.kolt")]
    [TestCase("for-loop.kolt")]
    [TestCase("unsupported-types.kolt")]
    [TestCase("named-argument.kolt")]
    [TestCase("string-literal.kolt")]
    [TestCase("compound-assignment.kolt")]
    [TestCase("reference-equality.kolt")]
    public void UnsupportedConstructs_ReportLocatedKfe0002(string fixture)
    {
        var source = Fixtures.Read("negative", fixture);

        var result = KoltFrontend.Parse(source, fixture);

        Assert.That(result.SourceFile, Is.Not.Null, "well-formed unsupported input keeps a recovery tree");
        var unsupported = result.Diagnostics.Where(d => d.Id == FrontendDiagnostics.UnsupportedSyntaxId).ToArray();
        Assert.That(unsupported, Is.Not.Empty, DiagnosticsText(result.Diagnostics));
        Assert.That(unsupported.All(d => d.Severity == DiagnosticSeverity.Error), Is.True);
        foreach (var diagnostic in unsupported)
        {
            Fixtures.AssertSpanInside(source, diagnostic.Location.SourceSpan);
            Assert.That(diagnostic.GetMessage(), Does.Contain("not supported"));
        }
        Assert.That(result.HasErrors, Is.True);
    }

    [Test]
    public void ValidPrefix_DoesNotHideUnsupportedRemainder()
    {
        var source = Fixtures.Read("negative", "prefix-remainder.kolt");

        var result = KoltFrontend.Parse(source, "prefix-remainder.kolt");

        Assert.That(result.SourceFile, Is.Not.Null);
        Assert.That(result.SourceFile!.Functions.Select(f => f.Name), Is.EqualTo(new[] { "healthy" }));
        var unsupported = result.Diagnostics.Single(d => d.Id == FrontendDiagnostics.UnsupportedSyntaxId);
        Assert.That(unsupported.GetMessage(), Does.Contain("class declaration"));
        Fixtures.AssertSpanInside(source, unsupported.Location.SourceSpan);
        Assert.That(result.HasErrors, Is.True);
    }

    [Test]
    public void Diagnostics_AreOrderedBySourceSpan()
    {
        const string source = "class A\n\nclass B\n";

        var result = KoltFrontend.Parse(source, "two-classes.kolt");

        var starts = result.Diagnostics.Select(d => d.Location.SourceSpan.Start).ToArray();
        Assert.That(starts, Is.Ordered);
        Assert.That(result.Diagnostics, Has.Length.EqualTo(2));
    }

    private static string DiagnosticsText(IEnumerable<Diagnostic> diagnostics) =>
        string.Join(Environment.NewLine, diagnostics.Select(d => $"{d.Id} {d.Location.SourceSpan}: {d.GetMessage()}"));
}
