using Kolt.Bir;
using Kolt.Bir.Lowering;
using Kolt.Cir;

static partial class ExactMutableViewDispatch
{
    // Step 11 mutation-parity guard: the exact-view sort rewrite must carry
    // the incumbent iterator's live-count writeback check — a BirThrow of a
    // freshly constructed System.InvalidOperationException, with the live
    // get_Count read consulted in the writeback (in addition to the initial
    // size capture). Additions-only; baseline assertions elsewhere unchanged.
    internal static void SelfTestSortMutationSource()
    {
        static void Require(bool value, string message)
        { if (!value) throw new InvalidOperationException("Exact-view sort mutation guard: " + message); }
        using var refs = ReferenceMetadataIndex.Build([typeof(object).Assembly.Location], runtimeStdlibBuild: true);
        var longType = new TypeNode.Fqn("kotlin.Long");
        var args = new List<IBirExpression> { new BirLocal { Name = "arg0" } };
        var naturalCall = new BirCallStatic {
            Owner = new TypeNode.Fqn("kotlin.collections.MutableCollectionsKt"),
            Method = "sort",
            TypeArgs = new[] { longType, longType },
            Sig = new TypeNode[] { new TypeNode.Fqn("kotlin.Any") },
            Ret = new TypeNode.Fqn("kotlin.Unit"),
            Args = args.ToArray(),
        };
        Require(TryExactSort(naturalCall, refs, type => type, out var rewritten) && rewritten != null,
            "natural sort on an invariant element was not rewritten");
        var countReads = 0;
        var throwCount = 0;
        var throwsInvalidOperation = false;
        ((BirGraphValue)rewritten).Visit(node =>
        {
            if (node is BirCallInstance call && call.Method.OrDefault() == "get_Count") countReads++;
            if (node is BirThrow) throwCount++;
            if (node is BirNew construction
                && construction.Type.OrDefault() is TypeNode.Fqn { Name: "System.InvalidOperationException" })
                throwsInvalidOperation = true;
        });
        Require(throwsInvalidOperation, "writeback lacks the InvalidOperationException construction");
        Require(throwCount >= 1, "writeback lacks a throw statement");
        Require(countReads >= 2, "writeback lacks the live-count read beyond the initial size capture");
        Console.WriteLine("[exact sort mutation guard] self-test OK (live-count writeback check + InvalidOperationException throw)");
    }
}
