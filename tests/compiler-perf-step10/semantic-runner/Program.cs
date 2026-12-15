// Roslyn semantic-work measurement host for the issue-61 step-10 baseline.
//
// Bounded operation per iteration (no emission, no backend):
//   read the source file and the compile-reference list, parse the source,
//   create a CSharpCompilation over the identical reference list,
//   obtain the semantic model, bind EVERY expression node via
//   SemanticModel.GetOperation, resolve every invocation symbol via
//   GetSymbolInfo, declare every method symbol via GetDeclaredSymbol, and
//   check compilation diagnostics (error count must be 0).
// This is the closest Roslyn counterpart of the Kolt semantic-only CLI form
// (Kolt.Semantic without --emit-bir: parse + bind to the bound model, no BIR
// serialization, no bir2cir/ilemit). It is NOT a full csc compilation.
//
// Usage: SemanticRunner <refs-file> <source.cs> <warmup> <iterations>
// Per iteration prints elapsed wall time (Stopwatch) and managed allocated
// bytes (GC.GetTotalAllocatedBytes(true) delta after a forced blocking GC),
// the same metric definitions as the in-process P2 runner. Warmup iterations
// run the identical operation and are excluded from measured results.
using System.Diagnostics;
using System.Runtime.InteropServices;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

if (args.Length != 4)
{
    Console.WriteLine("usage: SemanticRunner <refs-file> <source.cs> <warmup> <iterations>");
    return 2;
}
var refsFile = Path.GetFullPath(args[0]);
var sourceFile = Path.GetFullPath(args[1]);
var warmup = int.Parse(args[2]);
var iterations = int.Parse(args[3]);
var refPaths = File.ReadAllLines(refsFile).Where(p => p.Length > 0).ToArray();

Console.WriteLine($"HOST framework=\"{RuntimeInformation.FrameworkDescription}\" runtime=\"{Environment.Version}\" refs={refPaths.Length} source=\"{sourceFile}\"");

int RunIteration(string kind, int index, bool measured)
{
    GC.Collect(GC.MaxGeneration, GCCollectionMode.Forced, true, true);
    GC.WaitForPendingFinalizers();
    var before = GC.GetTotalAllocatedBytes(true);
    var sw = Stopwatch.StartNew();
    var refs = new MetadataReference[refPaths.Length];
    for (int i = 0; i < refPaths.Length; i++)
        refs[i] = MetadataReference.CreateFromFile(refPaths[i]);
    var text = File.ReadAllText(sourceFile);
    var tree = CSharpSyntaxTree.ParseText(text);
    var compilation = CSharpCompilation.Create(
        "SemanticWorkload",
        new[] { tree },
        refs,
        new CSharpCompilationOptions(OutputKind.DynamicallyLinkedLibrary));
    var model = compilation.GetSemanticModel(tree);
    var root = tree.GetRoot();
    var expressions = root.DescendantNodes().OfType<ExpressionSyntax>().ToList();
    var bound = 0;
    var typed = 0;
    foreach (var e in expressions)
    {
        var op = model.GetOperation(e);
        if (op != null)
        {
            bound++;
            if (op.Type != null) typed++;
        }
    }
    var invocations = root.DescendantNodes().OfType<InvocationExpressionSyntax>().ToList();
    var invResolved = 0;
    foreach (var inv in invocations)
    {
        if (model.GetSymbolInfo(inv).Symbol != null) invResolved++;
    }
    var declared = 0;
    foreach (var m in root.DescendantNodes().OfType<MethodDeclarationSyntax>())
    {
        if (model.GetDeclaredSymbol(m) != null) declared++;
    }
    var errors = compilation.GetDiagnostics().Count(d => d.Severity == DiagnosticSeverity.Error);
    sw.Stop();
    var after = GC.GetTotalAllocatedBytes(true);
    Console.WriteLine($"ITER kind={kind} index={index} measured={measured} elapsed_ms={sw.Elapsed.TotalMilliseconds:F3} allocated_bytes={after - before} expressions={expressions.Count} bound={bound} typed={typed} invocations={invocations.Count} inv_resolved={invResolved} declared={declared} errors={errors} exit={(errors == 0 ? 0 : 5)}");
    return errors == 0 ? 0 : 5;
}

for (int w = 0; w < warmup; w++)
{
    int rc = RunIteration("warmup", w, false);
    if (rc != 0) return rc;
}
for (int i = 0; i < iterations; i++)
{
    int rc = RunIteration("iter", i, true);
    if (rc != 0) return rc;
}
Console.WriteLine("DONE");
return 0;
