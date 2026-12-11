using Kolt.Bir.Lowering;

static partial class ClrMemberResolution
{
    public static void CheckStamped(BirFileDeclaration root, string file) => root.Visit(node => {
        switch (node)
        {
            case BirCallStatic value: value.KoltDeclarationIdentityBound = default; break;
            case BirCallInstance value: value.KoltDeclarationIdentityBound = default; break;
            case BirNewDelegate value: value.KoltDeclarationIdentityBound = default; break;
            case BirNewBoundDelegate value: value.KoltDeclarationIdentityBound = default; break;
            case BirConstrainedCall value: value.KoltDeclarationIdentityBound = default; break;
        }
        if (ForeignDeclarationFacts.Read(node) is { } facts)
            RequireForeignDeclarationStamp(facts.Kind, facts.HasParameterStamp, facts.MemberRef != null, facts.DeclaredReturn != null, file);
    });
}
