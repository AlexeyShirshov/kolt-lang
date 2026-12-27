#!/usr/bin/env python3
"""Preserve first failed attempt logs, then fix:
- host DllImport: SuppressGCTransition is not a DllImportAttribute
  property in .NET (it is the CallConvSuppressGCTransition callconv);
  ordinary P/Invoke = DllImport(Cdecl) with NO suppress callconv.
- inspector: MetadataTokens is in System.Reflection.Metadata.Ecma335;
  MetadataReader has no ImplMap/ModuleReferences shortcuts here, so
  P/Invoke import evidence comes from reflection attribute data in
  IL mode (DllImportAttribute ctor/named args) plus IL call tokens.
"""
import os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
FF = STEP + "/logs/first-failed"
os.makedirs(FF, exist_ok=True)
for name in ("build-inspector.log", "build-host.log", "compile-mixedsync.log"):
    src = STEP + "/logs/" + name
    if os.path.isfile(src):
        shutil.copyfile(src, FF + "/" + name)
print("preserved first-failed logs:", sorted(os.listdir(FF)))

# --- fix host ---
p = STEP + "/host/Program.cs"
t = open(p, encoding="utf-8").read()
old = """,\n        SuppressGCTransition = false)]"""
assert t.count(old) == 5, t.count(old)
t = t.replace(old, ")]")
t = t.replace(
    "using System.Runtime.InteropServices;",
    "using System.Runtime.InteropServices;\nusing System.Runtime.CompilerServices;")
# Explicit non-suppressing Cdecl callconv on the entry P/Invoke only:
# CallConvCdecl without CallConvSuppressGCTransition = ordinary P/Invoke.
t = t.replace(
    '''    [DllImport("libmixedsync.so", EntryPoint = "caller",
        CallingConvention = CallingConvention.Cdecl)]''',
    '''    [DllImport("libmixedsync.so", EntryPoint = "caller",
        CallingConvention = CallingConvention.Cdecl)]
    [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]''')
open(p, "w", encoding="utf-8").write(t)
print("host fixed, SuppressGCTransition=true occurrences:", t.count("SuppressGCTransition = true"))

# --- fix inspector ---
p = STEP + "/inspector-il/Program.cs"
t = open(p, encoding="utf-8").read()
t = t.replace("using System.Reflection.PortableExecutable;",
              "using System.Reflection.Metadata.Ecma335;\nusing System.Reflection.PortableExecutable;")
start = t.index("        foreach (ModuleReferenceHandle mrh in reader.ModuleReferences)")
end = t.index("        return 0;\n    }\n\n    private static int Il")
t = t[:start] + t[end:]
# IL mode: also dump DllImport/UnmanagedCallConv attribute data per method.
t = t.replace(
    """                byte[] il = body.GetILAsByteArray();""",
    """                foreach (CustomAttributeData cad in method.GetCustomAttributesData())
                {
                    string cadName = cad.AttributeType.FullName;
                    if (cadName != null && (cadName.Contains("DllImport") || cadName.Contains("UnmanagedCallConv")))
                    {
                        string ctorArgs = string.Join(",", cad.ConstructorArguments);
                        var named = new List<string>();
                        foreach (CustomAttributeNamedArgument na in cad.NamedArguments)
                        {
                            named.Add(na.MemberName + "=" + na.TypedValue.Value);
                        }
                        Console.WriteLine(
                            $"IlMethodAttr={type.FullName}.{method.Name} Attr={cadName} CtorArgs=[{ctorArgs}] NamedArgs=[{string.Join(";", named)}]");
                    }
                }
                byte[] il = body.GetILAsByteArray();""")
open(p, "w", encoding="utf-8").write(t)
print("inspector fixed")

# --- fix runner host-metadata expectation (ImplMap section removed) ---
p = STEP + "/run_step40.py"
t = open(p, encoding="utf-8").read()
t = t.replace('''    if rc != 0 or "ImplMap" not in out or "ImportName=caller" not in out:
        failures.append("inspect-host-metadata")''',
'''    if rc != 0 or "Method=NativeCaller" not in out:
        failures.append("inspect-host-metadata")''')
t = t.replace('''    if rc2 != 0 or "target=SyncProbe.Adjust" not in out2 \\
            or ".NativeCaller" not in out2:
        failures.append("inspect-host-il")''',
'''    if rc2 != 0 or "target=SyncProbe.Adjust" not in out2 \\
            or ".NativeCaller" not in out2 \\
            or "DllImportAttribute" not in out2 \\
            or "CallConvSuppressGCTransition" in out2:
        failures.append("inspect-host-il")''')
open(p, "w", encoding="utf-8").write(t)
print("runner fixed")
