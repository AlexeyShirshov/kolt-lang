#!/usr/bin/env python3
import os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
FF = STEP + "/logs/first-failed3"
os.makedirs(FF, exist_ok=True)
for name in ("il-inspector-host.log", "mixed-summary.log", "run-mixed-seed7.log"):
    src = STEP + "/logs/" + name
    if os.path.isfile(src):
        shutil.copyfile(src, FF + "/pre-expand-" + name)
print("preserved pre-expand copies:", sorted(os.listdir(FF)))

p = STEP + "/inspector-il/Program.cs"
t = open(p, encoding="utf-8").read()
old = """                        string ctorArgs = string.Join(",", cad.ConstructorArguments);
                        var named = new List<string>();
                        foreach (CustomAttributeNamedArgument na in cad.NamedArguments)
                        {
                            named.Add(na.MemberName + "=" + na.TypedValue.Value);
                        }"""
new = """                        string ctorArgs = string.Join(",", cad.ConstructorArguments);
                        var named = new List<string>();
                        foreach (CustomAttributeNamedArgument na in cad.NamedArguments)
                        {
                            named.Add(na.MemberName + "=" + FlattenTypedValue(na.TypedValue));
                        }"""
assert old in t
t = t.replace(old, new)
helper = """
    private static string FlattenTypedValue(CustomAttributeTypedArgument value)
    {
        if (value.ArgumentType != null && value.ArgumentType.IsArray
            && value.Value is System.Collections.IEnumerable items && !(value.Value is string))
        {
            var parts = new List<string>();
            foreach (object item in items)
            {
                if (item is CustomAttributeTypedArgument inner)
                {
                    parts.Add(FlattenTypedValue(inner));
                }
                else
                {
                    parts.Add(item == null ? "null" : item.ToString());
                }
            }
            return "[" + string.Join(";", parts) + "]";
        }
        if (value.Value is Type typeValue)
        {
            return typeValue.FullName;
        }
        return value.Value == null ? "null" : value.Value.ToString();
    }
"""
anchor = "    private static int Il(string path)"
assert anchor in t
t = t.replace(anchor, helper + "\n" + anchor, 1)
open(p, "w", encoding="utf-8").write(t)
print("inspector: expand nested attribute typed values (CallConvs)")

p = STEP + "/run_step40.py"
t = open(p, encoding="utf-8").read()
old = '''            or "CallConvSuppressGCTransition" in out2:'''
new = '''            or "CallConvSuppressGCTransition" in out2 \\
            or "CallConvCdecl" not in out2:'''
assert old in t
t = t.replace(old, new)
open(p, "w", encoding="utf-8").write(t)
print("runner: require CallConvCdecl in IL attr evidence")
