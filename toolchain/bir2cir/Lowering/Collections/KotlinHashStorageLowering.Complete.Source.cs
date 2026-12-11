using Kolt.Bir;
using Kolt.Bir.Lowering;
using Kolt.Cir;

static partial class KotlinHashStorageLowering
{
    const string ComparerAlias = "Kolt.Runtime.CompilerServices.NativeHashComparer";
    static readonly TypeNode ComparerParameter = new TypeNode.Tv("method", 0);
    static readonly TypeNode.Fn ReferenceComparerSlot = new(false, new TypeNode.Fqn(ComparerAlias, [ComparerParameter]), []);
    static readonly TypeNode.Fn RuntimeComparerSlot = new(false,
        new TypeNode.Fqn("System.Collections.Generic.IEqualityComparer`1", [ComparerParameter]), []);

    internal static void RequestComparer(BirNewClr construction) => construction.KotlinHashStorageSignature = true;

    // Close generated native signatures at their final value-representation
    // clock. Presence, not the marker's boolean value, requests completion.
    internal static void Complete(BirGraphValue root)
    {
        void Walk(BirGraphValue node)
        {
            if (node == null || node is IBirExecutablePayload) return;
            node.VisitOwnChildSlots((_, role, slot) => {
                if (role != BirGenericFrameRole.FrozenSourceFact) Walk(slot.Value);
            });
            if (node is BirNewClr construction && construction.KotlinHashStorageSignature.IsPresent)
            {
                construction.KotlinHashStorageSignature = default;
                var key = ((TypeNode.Fqn)construction.Type.Value).Args[0];
                var comparer = new TypeNode.Fqn(ComparerAlias, [BirGraphValue.CopyType(key)]);
                var call = LocalRuntimeStaticCalls.KotlinGenericCall("Kolt.Runtime.CompilerServices.KotlinHashComparerKt",
                    "kotlinHashComparer", ReferenceComparerSlot, RuntimeComparerSlot, [BirGraphValue.CopyType(key)],
                    BirGraphValue.CopyType(comparer));
                construction.ArgTypes = construction.ArgTypes.Value.Append(comparer).ToArray();
                construction.Args = construction.Args.Value.Append<IBirExpression>(call).ToArray();
            }
        }
        Walk(root);
    }
}
