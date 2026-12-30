using Kolt.Frontend.Syntax;
using NUnit.Framework;

namespace Kolt.Frontend.Tests;

[TestFixture]
public sealed class ExecutablePathTests
{
    [TestCase("fib.kolt")]
    [TestCase("kernel.kolt")]
    [TestCase("declarations.kolt")]
    [TestCase("soft-keywords.kolt")]
    public void SupportedFixture_IsAcceptedForExecutableAdmission(string fixture)
    {
        var source = Fixtures.Read("positive", fixture);

        var result = KoltFrontend.CheckExecutable(source, fixture);

        Assert.That(result.Diagnostics, Is.Empty, DiagnosticsText(result.Diagnostics));
        Assert.That(result.Accepted, Is.True);
        Assert.That(result.SourceFile, Is.Not.Null);
    }

    [Test]
    public void OwnershipModifiers_AreRejectedAtTheirSourcePosition()
    {
        var source = Fixtures.Read("ownership", "executable-rejected.kolt");

        var result = KoltFrontend.CheckExecutable(source, "executable-rejected.kolt");

        Assert.That(result.Accepted, Is.False);
        Assert.That(result.SourceFile, Is.Not.Null, "rejection happens at admission, not by dropping the tree");
        Assert.That(result.Diagnostics.Select(d => d.Id), Is.All.EqualTo(FrontendDiagnostics.OwnershipNotSupportedId),
            "ownership must not be reported as generic unsupported syntax");

        var ownership = result.Diagnostics
            .Where(d => d.Id == FrontendDiagnostics.OwnershipNotSupportedId)
            .ToArray();
        Assert.That(ownership, Has.Length.EqualTo(4));

        var words = ownership.Select(d => Fixtures.TextAt(source, d.Location.SourceSpan)).ToArray();
        Assert.That(words, Is.EquivalentTo(new[] { "move", "borrow", "owned", "borrow" }));
        foreach (var diagnostic in ownership)
        {
            Fixtures.AssertSpanInside(source, diagnostic.Location.SourceSpan);
            Assert.That(diagnostic.GetMessage(), Does.Contain("ownership"));
            Assert.That(diagnostic.GetMessage(), Does.Contain("not supported on the executable path"));
        }
    }

    [Test]
    public void OwnershipWordsUsedAsIdentifiers_AreAccepted()
    {
        var source = Fixtures.Read("positive", "soft-keywords.kolt");

        var result = KoltFrontend.CheckExecutable(source, "soft-keywords.kolt");

        Assert.That(result.Diagnostics, Is.Empty, DiagnosticsText(result.Diagnostics));
        Assert.That(result.Accepted, Is.True);
        var function = result.SourceFile?.Functions.Single(f => f.Name == "owned");
        Assert.That(function, Is.Not.Null);
        Assert.That(function!.Parameters.Select(p => p.Ownership),
            Is.All.EqualTo(OwnershipModifier.None));
    }

    [Test]
    public void MalformedInput_IsNotAccepted_AndDoesNotThrow()
    {
        var source = Fixtures.Read("negative", "malformed.kolt");

        var result = KoltFrontend.CheckExecutable(source, "malformed.kolt");

        Assert.That(result.Accepted, Is.False);
        Assert.That(result.SourceFile, Is.Null);
        Assert.That(result.Diagnostics.Any(d => d.Id == FrontendDiagnostics.SyntaxErrorId), Is.True);
    }

    [Test]
    public void UnsupportedSyntax_IsNotAccepted()
    {
        var source = Fixtures.Read("negative", "class-declaration.kolt");

        var result = KoltFrontend.CheckExecutable(source, "class-declaration.kolt");

        Assert.That(result.Accepted, Is.False);
        Assert.That(result.Diagnostics.Any(d => d.Id == FrontendDiagnostics.UnsupportedSyntaxId), Is.True);
    }

    [Test]
    public void RecoveryTree_IsNeverSuccessfulAdmission()
    {
        var source = Fixtures.Read("negative", "prefix-remainder.kolt");

        var parse = KoltFrontend.Parse(source, "prefix-remainder.kolt");
        var check = KoltFrontend.CheckExecutable(source, "prefix-remainder.kolt");

        Assert.That(parse.SourceFile, Is.Not.Null);
        Assert.That(parse.HasErrors, Is.True);
        Assert.That(check.Accepted, Is.False);
    }

    [Test]
    public void EmptyFile_IsAcceptedWithoutDeclarations()
    {
        var result = KoltFrontend.CheckExecutable(string.Empty, "empty.kolt");

        Assert.That(result.Accepted, Is.True);
        Assert.That(result.SourceFile!.Functions, Is.Empty);
    }

    private static string DiagnosticsText(IEnumerable<Microsoft.CodeAnalysis.Diagnostic> diagnostics) =>
        string.Join(Environment.NewLine, diagnostics.Select(d => $"{d.Id} {d.Location.SourceSpan}: {d.GetMessage()}"));
}
