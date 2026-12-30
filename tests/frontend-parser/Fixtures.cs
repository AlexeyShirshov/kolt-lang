using Microsoft.CodeAnalysis.Text;
using NUnit.Framework;

namespace Kolt.Frontend.Tests;

internal static class Fixtures
{
    public static string Read(params string[] parts) => File.ReadAllText(Path(parts));

    public static string Path(params string[] parts) =>
        System.IO.Path.Combine([TestContext.CurrentContext.TestDirectory, "fixtures", .. parts]);

    public static string TextAt(string source, TextSpan span) => source.Substring(span.Start, span.Length);

    public static void AssertSpanInside(string source, TextSpan span)
    {
        Assert.That(span.Start, Is.GreaterThanOrEqualTo(0), "span start");
        Assert.That(span.Length, Is.GreaterThanOrEqualTo(0), "span length");
        Assert.That(span.Start + span.Length, Is.LessThanOrEqualTo(source.Length),
            $"span {span} is outside source length {source.Length}");
    }
}
