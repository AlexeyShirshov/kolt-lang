using System.Diagnostics;
using System.Reflection;
using System.Runtime.Loader;
using System.Text;
using System.Text.Json;

long entry = Stopwatch.GetTimestamp();
long entryBytes = GC.GetTotalAllocatedBytes(true);
var spec = JsonSerializer.Deserialize<Spec>(File.ReadAllText(args[0]));
var stages = spec.Stages.Select(s =>
{
    var context = new ToolContext(s.Dll);
    var main = context.LoadFromAssemblyPath(s.Dll).EntryPoint
        ?? throw new InvalidOperationException($"Missing entry point: {s.Dll}");
    return (s, main);
}).ToArray();
int pid = Environment.ProcessId;
var pidOut = Console.Out;
var stderr = Console.Error;
var tap = new MarkerWriter(pidOut);
Console.SetOut(tap);

for (int i = 0; i < spec.Warmup + spec.Iterations; i++)
{
    var dir = Path.Combine(spec.WorkRoot, $"iter-{i:D2}");
    Directory.CreateDirectory(dir);
    bool resetRss = false;
    if (!spec.Cold)
    {
        // Linux reset to current RSS: preserves the resident warmed baseline.
        try { File.WriteAllText("/proc/self/clear_refs", "5"); resetRss = true; }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        { stderr.WriteLine($"RSS reset unavailable: {ex.Message}"); }
    }
    var before = GC.GetTotalAllocatedBytes(true);
    var start = Stopwatch.GetTimestamp();
    var records = new List<object>();
    int exit = 0;
    foreach (var (stage, main) in stages)
    {
        var argv = stage.Args.Select(arg => arg.Replace("{iterDir}", dir)).SelectMany(arg =>
            arg.Contains('*') ? Directory.GetFiles(Path.GetDirectoryName(arg), Path.GetFileName(arg))
                .Order(StringComparer.Ordinal).ToArray() : new[] { arg }).ToArray();
        if (argv.Length == 0) throw new InvalidOperationException("Empty stage");
        tap.Markers.Clear();
        var stageBytes = GC.GetTotalAllocatedBytes(true);
        var stageStart = Stopwatch.GetTimestamp();
        var ret = main.Invoke(null, new object[] { argv });
        var stageEnd = Stopwatch.GetTimestamp();
        var stageAfter = GC.GetTotalAllocatedBytes(true);
        exit = ret is int code ? code : Environment.ExitCode;
        Environment.ExitCode = 0;
        records.Add(new { stage.Name, stage.Dll, argv, exit,
            elapsed_ms = Stopwatch.GetElapsedTime(stageStart, stageEnd).TotalMilliseconds,
            allocated_bytes = stageAfter - stageBytes,
            markers = tap.Markers.Select(m => new {
                line = m.Line, ms = Stopwatch.GetElapsedTime(stageStart, m.Tick).TotalMilliseconds
            }).ToArray() });
        if (exit != 0) break;
    }
    var end = Stopwatch.GetTimestamp();
    var after = GC.GetTotalAllocatedBytes(true);
    var memory = File.ReadLines("/proc/self/status")
        .Where(l => l.StartsWith("VmHWM:") || l.StartsWith("VmRSS:"))
        .ToDictionary(l => l.Split(':')[0], l => long.Parse(l.Split(' ', StringSplitOptions.RemoveEmptyEntries)[1].Trim()) * 1024);
    pidOut.WriteLine("OBS " + JsonSerializer.Serialize(new {
        pid, i, dir, measured = i >= spec.Warmup, exit, records, memory, resetRss,
        runtime = System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription,
        server_gc = System.Runtime.GCSettings.IsServerGC,
        entry_bytes = entryBytes,
        entry_to_end_ms = Stopwatch.GetElapsedTime(entry, end).TotalMilliseconds,
        elapsed_ms = Stopwatch.GetElapsedTime(start, end).TotalMilliseconds,
        allocated_bytes = spec.Cold ? after : after - before
    }));
    pidOut.Flush();
    if (exit != 0) return exit;
}
return 0;

record Spec(bool Cold, int Warmup, int Iterations, string WorkRoot, Stage[] Stages);
record Stage(string Name, string Dll, string[] Args);

sealed class MarkerWriter(TextWriter output) : TextWriter
{
    public override Encoding Encoding => output.Encoding;
    public List<(string Line, long Tick)> Markers { get; } = new();
    public override void WriteLine(string line)
    {
        if (line != null && (line.StartsWith("SELECTION ") || line.StartsWith("PROVENANCE ")
            || line.StartsWith("DIRECT_") || line.StartsWith("OUTCOME ") || line.StartsWith("RESULT ")))
            Markers.Add((line, Stopwatch.GetTimestamp()));
        output.WriteLine(line);
    }
    public override void Write(string text) => output.Write(text);
    public override void Write(char value) => output.Write(value);
}

sealed class ToolContext(string path) : AssemblyLoadContext
{
    private readonly AssemblyDependencyResolver resolver = new(path);
    protected override Assembly Load(AssemblyName name)
    {
        var local = resolver.ResolveAssemblyToPath(name) ??
            Path.Combine(Path.GetDirectoryName(path), name.Name + ".dll");
        return File.Exists(local) ? LoadFromAssemblyPath(local) : null;
    }
}
