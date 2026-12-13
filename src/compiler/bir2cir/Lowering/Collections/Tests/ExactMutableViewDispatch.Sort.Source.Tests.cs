using Kolt.Bir;
using Kolt.Bir.Lowering;
using Kolt.Cir;

static partial class ExactMutableViewDispatch
{
    // Step 9 route-B guard: the exact-view sort rewrite must produce a guarded
    // direct mechanism (direct IList get/set + general compare) with the
    // incumbent call retained exactly once as fallback, and must decline
    // shapes it cannot prove. Baseline assertions elsewhere are unchanged.
    internal static void SelfTestSortSource()
    {
        static void Require(bool value, string message)
        { if (!value) throw new InvalidOperationException("Exact-view sort dispatch: " + message); }
        using var refs = ReferenceMetadataIndex.Build([typeof(object).Assembly.Location], runtimeStdlibBuild: true);
        var longType = new TypeNode.Fqn("kotlin.Long");
        BirCallStatic SortCall(string method, TypeNode element, int argCount)
        {
            var args = new List<IBirExpression>();
            for (var index = 0; index < argCount; index++)
                args.Add(new BirLocal { Name = "arg" + index });
            return new BirCallStatic {
                Owner = new TypeNode.Fqn("kotlin.collections.MutableCollectionsKt"),
                Method = method,
                TypeArgs = new[] { element, element },
                Sig = argCount == 1
                    ? new TypeNode[] { new TypeNode.Fqn("kotlin.Any") }
                    : new TypeNode[] { new TypeNode.Fqn("kotlin.Any"), new TypeNode.Fqn("kotlin.Comparator$star") },
                Ret = new TypeNode.Fqn("kotlin.Unit"),
                Args = args.ToArray(),
            };
        }

        // Natural arm: rewrites to a guarded block whose direct branch reads
        // and writes through exact IList slots and compares through the
        // general IComparable face; the incumbent call survives once.
        var naturalCall = SortCall("sort", longType, 1);
        Require(TryExactSort(naturalCall, refs, type => type, out var rewritten) && rewritten != null,
            "natural sort on an invariant element was not rewritten");
        var methods = new List<string>();
        var incumbentUses = 0;
        ((BirGraphValue)rewritten).Visit(node =>
        {
            if (node is BirCallInstance call) methods.Add(call.Method.OrDefault());
            if (ReferenceEquals(node, naturalCall)) incumbentUses++;
        });
        Require(methods.Contains("get_Count") && methods.Contains("get_Item") && methods.Contains("set_Item"),
            "direct branch lost its exact Count/get_Item/set_Item slots");
        Require(methods.Contains("CompareTo"), "natural arm lost its general IComparable.CompareTo compare");
        Require(incumbentUses == 1, "incumbent sort call was not retained exactly once as fallback");

        // Projected element: never rewrite.
        var projected = SortCall("sort", new TypeNode.Projection("out", longType), 1);
        Require(!TryExactSort(projected, refs, type => type, out _),
            "projected element sort was rewritten");

        // sortWith without a resolvable comparator face declines.
        var withComparator = SortCall("sortWith", longType, 2);
        Require(!TryExactSort(withComparator, refs, type => type, out _),
            "sortWith rewrote without a comparator compare face in this reference universe");

        // Unrelated static calls are untouched.
        var other = SortCall("sort", longType, 1);
        other.Method = "shuffle";
        Require(!TryExactSort(other, refs, type => type, out _), "non-sort call was rewritten");
        Console.WriteLine("[exact sort dispatch] self-test OK (natural direct slots + IComparable compare + single incumbent fallback, projected/comparatorless declines)");
    }
}
