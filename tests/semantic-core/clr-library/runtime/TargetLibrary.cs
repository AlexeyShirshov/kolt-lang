using System;
using System.IO;
using System.Runtime.CompilerServices;

namespace TargetLib
{
    /// <summary>
    /// Runtime-twin fixture: same assembly identity as the compile reference, but it also
    /// exposes Overload(bool) and RuntimeOnly(int). Those declarations are absent from the
    /// selected compile reference and must never be used to bind a source call.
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

        public static int Overload(bool value)
        {
            ProbeSideEffect.Touch("Overload(Boolean)");
            return 41;
        }

        public static int RuntimeOnly(int value)
        {
            ProbeSideEffect.Touch("RuntimeOnly");
            return 42;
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
