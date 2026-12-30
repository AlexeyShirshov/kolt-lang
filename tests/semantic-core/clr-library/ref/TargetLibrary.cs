using System;
using System.IO;
using System.Runtime.CompilerServices;

namespace TargetLib
{
    /// <summary>
    /// Compile-reference fixture for the semantic-core step-03 target metadata slice.
    /// Every public static method has a narrow primitive signature. The bodies and module
    /// initializer touch a marker file if the assembly is ever loaded or executed; metadata-only
    /// reading must never produce that marker.
    /// </summary>
    public static class MathOps
    {
        public static int Add(int left, int right)
        {
            ProbeSideEffect.Touch("Add");
            return left + right;
        }

        public static int Choose(int value)
        {
            ProbeSideEffect.Touch("Choose(Int)");
            return 10;
        }

        public static int Choose(bool value)
        {
            ProbeSideEffect.Touch("Choose(Boolean)");
            return value ? 20 : 21;
        }

        public static int Pick(bool value)
        {
            ProbeSideEffect.Touch("Pick(Boolean)");
            return value ? 30 : 31;
        }

        public static int Overload(int value)
        {
            ProbeSideEffect.Touch("Overload(Int)");
            return 40;
        }

        public static void Noop(int value)
        {
            ProbeSideEffect.Touch("Noop");
        }
    }

    public static class Other
    {
        public static int Choose(int value)
        {
            ProbeSideEffect.Touch("Other.Choose");
            return 50;
        }
    }

    internal static class ProbeSideEffect
    {
        [ModuleInitializer]
        internal static void OnModuleLoad()
        {
            Touch("module-load");
        }

        internal static void Touch(string what)
        {
            var path = Environment.GetEnvironmentVariable("KOLT_SEMANTIC_METADATA_MARKER");
            if (!string.IsNullOrEmpty(path))
            {
                File.AppendAllText(path, what + "\n");
            }
        }
    }
}
