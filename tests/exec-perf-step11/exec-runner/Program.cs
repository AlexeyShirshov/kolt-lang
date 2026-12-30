// Step-11 generated-program execution host (identical for every measured path).
//
// Loads one generated library assembly, binds its static (int)->int workload
// method to a typed Func<int,int> delegate (created once, before any timing),
// then:
//   1. runs --warmup-calls untimed invocations (JIT/tiering promotion, excluded),
//   2. forces a blocking GC, snapshots GC.GetTotalAllocatedBytes(true),
//   3. times --calls invocations with a pre-created Stopwatch,
//   4. snapshots allocated bytes again and prints one machine-parseable block.
//
// Compilation/bootstrap/process startup/orchestration are outside the timed
// interval by construction: the timer only brackets the invocation loop and
// the allocation snapshot only brackets the same loop. The host adds no
// per-call work beyond the delegate invocation itself, which is the same
// host code for stage-1, legacy and C# artifacts. Unchecked checksum
// accumulation keeps results observable without allocating.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Runtime.Loader;

sealed class ResolvingContext : AssemblyLoadContext
{
    readonly List<string> _dirs = new List<string>();

    public ResolvingContext(IEnumerable<string> dirs) : base("exec-runner", isCollectible: false)
    {
        foreach (var d in dirs)
            if (!string.IsNullOrEmpty(d)) _dirs.Add(d);
    }

    protected override Assembly Load(AssemblyName assemblyName)
    {
        foreach (var dir in _dirs)
        {
            var candidate = Path.Combine(dir, assemblyName.Name + ".dll");
            if (File.Exists(candidate)) return LoadFromAssemblyPath(candidate);
        }
        return null;
    }

    protected override IntPtr LoadUnmanagedDll(string unmanagedDllName) => IntPtr.Zero;
}

static class Program
{
    static string GetArg(string[] args, string name)
    {
        for (int i = 0; i + 1 < args.Length; i++)
            if (args[i] == name) return args[i + 1];
        throw new ArgumentException("missing required arg " + name);
    }

    static List<string> GetAllArgs(string[] args, string name)
    {
        var values = new List<string>();
        for (int i = 0; i + 1 < args.Length; i++)
            if (args[i] == name) values.Add(args[i + 1]);
        return values;
    }

    static int Main(string[] args)
    {
        try
        {
            string dll = Path.GetFullPath(GetArg(args, "--dll"));
            string typeName = GetArg(args, "--type");
            string methodName = GetArg(args, "--method");
            int input = int.Parse(GetArg(args, "--input"), CultureInfo.InvariantCulture);
            long warmupCalls = long.Parse(GetArg(args, "--warmup-calls"), CultureInfo.InvariantCulture);
            long calls = long.Parse(GetArg(args, "--calls"), CultureInfo.InvariantCulture);

            var dirs = new List<string> { Path.GetDirectoryName(dll) };
            dirs.AddRange(GetAllArgs(args, "--resolve-dir"));
            var context = new ResolvingContext(dirs);
            var asm = context.LoadFromAssemblyPath(dll);
            var type = asm.GetType(typeName, throwOnError: true);
            MethodInfo method = null;
            foreach (var m in type.GetMethods(BindingFlags.Public | BindingFlags.Static))
            {
                if (m.Name != methodName) continue;
                var ps = m.GetParameters();
                if (ps.Length == 1 && ps[0].ParameterType == typeof(int) && m.ReturnType == typeof(int))
                { method = m; break; }
            }
            if (method == null) throw new MissingMethodException(typeName + "." + methodName + "(int):int not found");
            var workload = method.CreateDelegate<Func<int, int>>();

            // Untimed warmup (JIT + tiered-compilation promotion happen here).
            int each = 0;
            long warmChecksum = 0;
            for (long i = 0; i < warmupCalls; i++)
            {
                int r = workload(input);
                if (i == 0) each = r;
                warmChecksum = unchecked(warmChecksum + r);
            }
            if (warmupCalls == 0) each = workload(input);
            long expectedWarm = unchecked(each * warmupCalls);

            GC.Collect(2, GCCollectionMode.Forced, true, true);
            long before = GC.GetTotalAllocatedBytes(true);
            var sw = new Stopwatch();
            sw.Start();
            long checksum = 0;
            for (long i = 0; i < calls; i++)
                checksum = unchecked(checksum + workload(input));
            sw.Stop();
            long allocBytes = GC.GetTotalAllocatedBytes(true) - before;
            long expected = unchecked((long)each * calls);

            Console.WriteLine("EXECRUNNER type=" + typeName + " method=" + methodName +
                " signature=" + method.ReturnType.Name + "(" + method.GetParameters()[0].ParameterType.Name + ")");
            Console.WriteLine("input=" + input.ToString(CultureInfo.InvariantCulture) +
                " result_each=" + each.ToString(CultureInfo.InvariantCulture));
            Console.WriteLine("warmup_calls=" + warmupCalls.ToString(CultureInfo.InvariantCulture) +
                " warmup_checksum=" + warmChecksum.ToString(CultureInfo.InvariantCulture) +
                " warmup_expected=" + expectedWarm.ToString(CultureInfo.InvariantCulture));
            Console.WriteLine("calls=" + calls.ToString(CultureInfo.InvariantCulture) +
                " checksum=" + checksum.ToString(CultureInfo.InvariantCulture) +
                " expected=" + expected.ToString(CultureInfo.InvariantCulture));
            Console.WriteLine("elapsed_ms=" + sw.Elapsed.TotalMilliseconds.ToString("F3", CultureInfo.InvariantCulture));
            Console.WriteLine("elapsed_ticks=" + sw.ElapsedTicks.ToString(CultureInfo.InvariantCulture));
            Console.WriteLine("stopwatch_frequency=" + Stopwatch.Frequency.ToString(CultureInfo.InvariantCulture));
            Console.WriteLine("alloc_bytes=" + allocBytes.ToString(CultureInfo.InvariantCulture));
            Console.WriteLine("framework=" + System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription);
            Console.WriteLine("runtime_version=" + Environment.Version);
            return (checksum == expected && warmChecksum == expectedWarm) ? 0 : 3;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine("EXECRUNNER_ERROR " + ex.GetType().FullName + ": " + ex.Message);
            return 1;
        }
    }
}
