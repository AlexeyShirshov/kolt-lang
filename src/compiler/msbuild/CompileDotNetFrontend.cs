using System.Diagnostics;
using Microsoft.Build.Framework;

namespace Kolt.Build;

public sealed class CompileDotNetFrontend : Microsoft.Build.Utilities.Task
{
    [Required] public string Compiler { get; set; } = "";
    [Required] public string BirDirectory { get; set; } = "";
    [Required] public string ProjectDirectory { get; set; } = "";
    public ITaskItem[] Sources { get; set; } = [];
    public ITaskItem[] CompileReferences { get; set; } = [];

    public override bool Execute()
    {
        if (Sources.Length == 0)
            return true;

        var invocation = new ProcessStartInfo("dotnet")
        {
            UseShellExecute = false,
            WorkingDirectory = ProjectDirectory,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
        };
        invocation.ArgumentList.Add(Compiler);
        invocation.ArgumentList.Add("--emit-bir-dir");
        invocation.ArgumentList.Add(BirDirectory);
        invocation.ArgumentList.Add("--compile-refs");
        invocation.ArgumentList.Add(string.Join(";", CompileReferences.Select(item => item.GetMetadata("FullPath"))));
        foreach (var item in Sources)
            invocation.ArgumentList.Add(item.GetMetadata("FullPath"));

        try
        {
            using var process = Process.Start(invocation)!;
            var stdout = process.StandardOutput.ReadToEndAsync();
            var stderr = process.StandardError.ReadToEndAsync();
            process.WaitForExit();
            var importance = process.ExitCode == 0 ? MessageImportance.Low : MessageImportance.High;
            Log.LogMessage(importance, "{0}", stdout.GetAwaiter().GetResult());
            Log.LogMessage(importance, "{0}", stderr.GetAwaiter().GetResult());
            if (process.ExitCode == 0)
                return true;
            Log.LogError($"Kolt DotNet frontend failed (exit {process.ExitCode}). See the frontend diagnostics above.");
        }
        catch (System.ComponentModel.Win32Exception error)
        {
            Log.LogError($"Could not start the Kolt DotNet frontend: {error.Message}");
        }
        return false;
    }
}
