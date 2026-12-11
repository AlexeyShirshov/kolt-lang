@file:Suppress("ACTUAL_WITHOUT_EXPECT", "NO_ACTUAL_FOR_EXPECT", "UNCHECKED_CAST", "NOTHING_TO_INLINE", "NO_ACTUAL_CLASS_MEMBER_FOR_EXPECTED_CLASS")

package kotlin.reflect

@kotlin.clr.ClrTypeAlias("System.Object")
@kotlin.clr.ClrValueRepresentation(
    "Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.declarationContainerMatches",
    "Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.declarationContainerClassifier",
    "Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.declarationContainerComponentMatches",
    "Kolt.Runtime.CompilerServices.KDeclarationContainerSlots",
    "",
)
public interface KDeclarationContainer {
    @kotlin.clr.ClrValueMember("Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.declarationContainerMembers", "Kolt.Runtime.CompilerServices.KDeclarationContainerSlots.koltMembers")
    public val members: Collection<KCallable<*>>
}
