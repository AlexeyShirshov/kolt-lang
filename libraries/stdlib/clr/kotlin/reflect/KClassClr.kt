@file:Suppress("ACTUAL_WITHOUT_EXPECT", "NO_ACTUAL_FOR_EXPECT", "UNCHECKED_CAST", "NOTHING_TO_INLINE", "NO_ACTUAL_CLASS_MEMBER_FOR_EXPECTED_CLASS")

package kotlin.reflect

@kotlin.clr.ClrTypeAlias("System.Object")
@kotlin.clr.ClrCaptureMarker("Kolt.Runtime.CompilerServices.KClassConstruction")
@kotlin.clr.ClrValueRepresentation(
    "Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.kClassMatches",
    "Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.kClassClassifier",
    "Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.kClassComponentMatches",
    "Kolt.Runtime.CompilerServices.KClassSlots",
    "",
)
public actual interface KClass<T : Any> : KDeclarationContainer, KAnnotatedElement, KClassifier {
    @kotlin.clr.ClrValueMember("Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.kClassSimpleName", "Kolt.Runtime.CompilerServices.KClassSlots.koltSimpleName")
    public actual val simpleName: String?

    @kotlin.clr.ClrValueMember("Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.kClassQualifiedName", "Kolt.Runtime.CompilerServices.KClassSlots.koltQualifiedName")
    public actual val qualifiedName: String?

    @SinceKotlin("1.1")
    @kotlin.clr.ClrValueMember("Kolt.Runtime.CompilerServices.ReflectionRuntimeKt.kClassIsInstance", "Kolt.Runtime.CompilerServices.KClassSlots.koltIsInstance")
    public actual fun isInstance(value: Any?): Boolean

    actual override fun equals(other: Any?): Boolean

    actual override fun hashCode(): Int
}
