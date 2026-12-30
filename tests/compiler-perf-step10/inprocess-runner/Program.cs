// In-process measurement host for the issue-61 step-10 compiler-cost baseline.
//
// Loads each compiler tool assembly into its own AssemblyLoadContext, invokes the tool's
// entry point (assembly EntryPoint, or the type named in the spec) repeatedly in this
// process, and measures, per invocation segment:
//   - elapsed wall time of the Main invocation (Stopwatch), and
//   - managed allocated bytes during the invocation
//     (GC.GetTotalAllocatedBytes(true) difference after a forced blocking GC).
// Warmup iterations run the identical pipeline before measured iterations so tool JIT
// and static initialization are excluded from the measured segments by construction.
// Console output of the tools is redirected to TextWriter.Null during each invocation
// (allocations for formatting still occur in the caller and are counted); the host's own
// ITER result lines go to the original stdout. Exit codes: void Main tools report via
// Environment.ExitCode (captured and reset per invocation); int Main tools via return.
//
// Spec JSON: { "warmup": int, "iterations": int, "workRoot": path,
//              "stages": [{ "name": str, "dll": path, "type": optional str, "args": [str] }] }
// Argument templates may contain {iterDir} (replaced per iteration) and at most one '*'
// glob per argument (expanded sorted at invocation time). Each iteration runs in a fresh
// subdirectory of workRoot, so output artifacts never collide across iterations.
using System.Diagnostics;
using System.Reflection;
using System.Runtime.Loader;
using System.Text.Json;

var specPath = args[0];
using var doc = JsonDocument.Parse(File.ReadAllText(specPath));
var root = doc.RootElement;
var warmup = root.GetProperty("warmup").GetInt32();
var iterations = root.GetProperty("iterations").GetInt32();
var workRoot = root.GetProperty("workRoot").GetString();
Directory.CreateDirectory(workRoot);

var origOut = Console.Out;
var origErr = Console.Error;
var stages = new List<(string Name, MethodInfo Main, string[] Template)>();
foreach (var s in root.GetProperty("stages").EnumerateArray())
{
    var dll = Path.GetFullPath(s.GetProperty("dll").GetString());
    var ctx = new ToolContext(dll);
    var asm = ctx.LoadFromAssemblyPath(dll);
    MethodInfo main;
    if (s.TryGetProperty("type", out var typeProp))
    {
        var t = asm.GetType(typeProp.GetString(), throwOnError: true);
        main = t.GetMethod("Main", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
    }
    else main = asm.EntryPoint;
    if (main == null) { origOut.WriteLine($"ERROR no Main for {dll}"); return 3; }
    var template = s.GetProperty("args").EnumerateArray().Select(a => a.GetString()).ToArray();
    var name = s.GetProperty("name").GetString();
    stages.Add((name, main, template));
    origOut.WriteLine($"STAGE_LOADED name={name} assembly=\"{asm.FullName}\" main={main.DeclaringType.FullName}.{main.Name} returns={main.ReturnType.Name}");
}

void RunIteration(string kind, int index, bool measured)
{
    var iterDir = Path.Combine(workRoot, $"{kind}-{index:D2}");
    Directory.CreateDirectory(iterDir);
    var results = new List<string>();
    foreach (var (name, main, template) in stages)
    {
        var argv = template
            .Select(a => a.Replace("{iterDir}", iterDir))
            .SelectMany(a => a.Contains('*')
                ? Directory.GetFiles(Path.GetDirectoryName(a), Path.GetFileName(a)).OrderBy(p => p, StringComparer.Ordinal).ToArray()
                : new[] { a })
            .ToArray();
        GC.Collect(GC.MaxGeneration, GCCollectionMode.Forced, true, true);
        GC.WaitForPendingFinalizers();
        var before = GC.GetTotalAllocatedBytes(true);
        var sw = Stopwatch.StartNew();
        object ret = null;
        Exception error = null;
        Environment.ExitCode = 0;
        try
        {
            Console.SetOut(TextWriter.Null);
            Console.SetError(TextWriter.Null);
            ret = main.Invoke(null, new object[] { argv });
        }
        catch (Exception ex)
        {
            error = ex.InnerException ?? ex;
        }
        finally
        {
            sw.Stop();
            Console.SetOut(origOut);
            Console.SetError(origErr);
        }
        var after = GC.GetTotalAllocatedBytes(true);
        var exit = main.ReturnType == typeof(void) ? Environment.ExitCode : (ret is int i ? i : -1);
        Environment.ExitCode = 0;
        if (error != null)
        {
            origOut.WriteLine($"ERROR kind={kind} index={index} stage={name} {error.GetType().FullName}: {error.Message}");
            Environment.Exit(4);
        }
        results.Add($"stage={name} elapsed_ms={sw.Elapsed.TotalMilliseconds:F3} allocated_bytes={after - before} exit={exit}");
    }
    origOut.WriteLine($"ITER kind={kind} index={index} measured={measured} " + string.Join(" ", results));
}

for (int w = 0; w < warmup; w++) RunIteration("warmup", w, false);
for (int i = 0; i < iterations; i++) RunIteration("iter", i, true);
origOut.WriteLine("DONE");
return 0;

sealed class ToolContext : AssemblyLoadContext
{
    private readonly AssemblyDependencyResolver _resolver;
    public ToolContext(string mainPath) : base("tool-" + Path.GetFileName(mainPath), isCollectible: false)
    {
        _resolver = new AssemblyDependencyResolver(mainPath);
    }
    protected override Assembly Load(AssemblyName assemblyName)
    {
        var path = _resolver.ResolveAssemblyToPath(assemblyName);
        return path != null ? LoadFromAssemblyPath(path) : null;
    }
    protected override IntPtr LoadUnmanagedDll(string unmanagedDllName)
    {
        var path = _resolver.ResolveUnmanagedDllToPath(unmanagedDllName);
        return path != null ? LoadUnmanagedDllFromPath(path) : IntPtr.Zero;
    }
}
