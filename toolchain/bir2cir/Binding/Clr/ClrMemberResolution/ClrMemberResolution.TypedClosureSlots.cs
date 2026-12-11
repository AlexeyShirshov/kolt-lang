using Kolt.Bir;
using Kolt.Bir.Lowering;

static partial class ClrMemberResolution
{
    internal static bool MarkDelegateSlot(BirGraphValue construction, TypeNode slotType,
        ReferenceMetadataIndex refs, IReadOnlySet<string> localTypes, bool metadataBuild = false,
        bool sourceProjection = false)
    {
        var previous = construction switch {
            BirNewDelegate value => value.KoltDelegateSlot,
            BirNewClosure value => value.KoltDelegateSlot,
            BirNewBoundDelegate value => value.KoltDelegateSlot,
            BirBoundClrDelegate value => value.KoltDelegateSlot,
            BirClrStaticDelegate value => value.KoltDelegateSlot,
            _ => default,
        };
        if (construction is not (BirNewDelegate or BirNewClosure or BirNewBoundDelegate
            or BirBoundClrDelegate or BirClrStaticDelegate)) return false;
        // Explicit SAM syntax has the same Kotlin type as its storage. Keep
        // that source type until carrier projection chooses both shapes.
        // A parameter selected from CLR metadata already owns a physical slot.
        var slot = sourceProjection ? slotType as TypeNode.Fqn : DelegateFqnOfSlot(slotType, refs, localTypes, metadataBuild);
        if (slot == null) return previous.IsPresent;
        // Only a nominal delegate is a native callback contract. The CLR
        // Func used to store an ordinary Kotlin function is not publication.
        var sourceSlot = slotType;
        while (sourceSlot is TypeNode.Nullable or TypeNode.Oblivious)
            sourceSlot = sourceSlot is TypeNode.Nullable n ? n.Of : ((TypeNode.Oblivious)sourceSlot).Of;
        construction.SourceClrBoundary = sourceSlot is TypeNode.Fqn;
        switch (construction)
        {
            case BirNewDelegate value: value.KoltDelegateSlot = slot; break;
            case BirNewClosure value: value.KoltDelegateSlot = slot; break;
            case BirNewBoundDelegate value: value.KoltDelegateSlot = slot; break;
            case BirBoundClrDelegate value: value.KoltDelegateSlot = slot; break;
            case BirClrStaticDelegate value: value.KoltDelegateSlot = slot; break;
        }
        return true;
    }
}
