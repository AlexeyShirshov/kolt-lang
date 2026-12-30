// Step-08 refusal fixture: an ordinary CLR assembly whose math.MathKt.sumSquares(int)
// method matches the Kolt logical import shape by namespace/name/signature but carries
// NO KotlinDeclarationIdentity fact. The semantic core must refuse the missing identity
// fact (KSE0024) instead of fabricating a Kolt declaration identity or guessing.
namespace math
{
    public static class MathKt
    {
        public static int sumSquares(int n)
        {
            return -1;
        }
    }
}
