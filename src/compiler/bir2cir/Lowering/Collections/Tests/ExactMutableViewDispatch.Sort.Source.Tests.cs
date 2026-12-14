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
        // Step 12: a primitive element witness (Long here) takes the typed
        // buffers + primitive CompareTo(T) arm instead — sized typed buffers,
        // no copy-in object cast, BirNativeInstance CompareTo(Int64).
        // Step 13: that arm allocates exactly one sized typed scratch and
        // ping-pongs against the list's own storage (direct get/set_Item in
        // both directions, parity-conditional copy-back).
        var naturalCall = SortCall("sort", longType, 1);
        Require(TryExactSort(naturalCall, refs, type => type, out var rewritten) && rewritten != null,
            "natural sort on an invariant element was not rewritten");
        var methods = new List<string>();
        var nativeMethods = new List<string>();
        var typedSizedBuffers = 0;
        var incumbentUses = 0;
        ((BirGraphValue)rewritten).Visit(node =>
        {
            if (node is BirCallInstance call) methods.Add(call.Method.OrDefault());
            if (node is BirNativeInstance native) nativeMethods.Add(native.Method.OrDefault());
            if (node is BirNewArraySized sized && sized.Elem.OrDefault() is TypeNode.Fqn { Name: "System.Int64" }) typedSizedBuffers++;
            if (ReferenceEquals(node, naturalCall)) incumbentUses++;
        });
        Require(methods.Contains("get_Count") && methods.Contains("get_Item") && methods.Contains("set_Item"),
            "direct branch lost its exact Count/get_Item/set_Item slots");
        Require(methods.Contains("CompareTo") || nativeMethods.Contains("CompareTo"),
            "natural arm lost its CompareTo compare (general or primitive-typed)");
        Require(nativeMethods.Contains("CompareTo") && typedSizedBuffers == 1,
            "primitive natural arm lost its typed CompareTo + single sized scratch (Step 13)");
        Require(incumbentUses == 1, "incumbent sort call was not retained exactly once as fallback");

        // Step 12: Int natural arm takes the typed Int32 buffers + CompareTo.
        var naturalIntCall = SortCall("sort", new TypeNode.Fqn("kotlin.Int"), 1);
        Require(TryExactSort(naturalIntCall, refs, type => type, out var rewrittenInt) && rewrittenInt != null,
            "natural Int sort was not rewritten");
        var nativeInt = false; var typedIntBuffers = 0;
        ((BirGraphValue)rewrittenInt).Visit(node =>
        {
            if (node is BirNativeInstance native && native.Method.OrDefault() == "CompareTo"
                && native.Type.OrDefault() is TypeNode.Fqn { Name: "System.Int32" }) nativeInt = true;
            if (node is BirNewArraySized sized && sized.Elem.OrDefault() is TypeNode.Fqn { Name: "System.Int32" }) typedIntBuffers++;
        });
        Require(nativeInt && typedIntBuffers == 1,
            "natural Int arm lost its typed CompareTo(Int32) + single sized scratch (Step 13)");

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
