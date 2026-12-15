// Step-12 refusal fixture (permanent candidate deliverable): an ordinary CLR assembly
// whose math.MathKt.sumSquares(int) matches the Kolt logical import shape and carries a
// PRESENT but MALFORMED KotlinDeclarationIdentity carrier (unsupported format string).
// The semantic core must refuse the malformed carrier (KSE0024) with a span diagnostic
// instead of trusting or guessing an identity. Companion to carrierless-library/
using System;

namespace Kolt.Runtime.CompilerServices
{
    public sealed class KotlinDeclarationIdentityAttribute : Attribute
    {
        public KotlinDeclarationIdentityAttribute(string format, byte[] payload) { }
    }
}

namespace math
{
    using Kolt.Runtime.CompilerServices;

    public static class MathKt
    {
        [KotlinDeclarationIdentity("bogus-format", new byte[] { 1, 2, 3 })]
        public static int sumSquares(int n)
        {
            return -1;
        }
    }
}
