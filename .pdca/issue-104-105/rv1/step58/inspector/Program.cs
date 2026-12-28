using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;

// Step 58 inspector (read-only probe, not a compiler stage; successor of the Step 57 inspector).
// mode=metadata: PEReader/MetadataReader dump of assembly, type and
//   method definitions (signature blobs, parameter counts, RVA,
//   impl attributes) and the ImplMap table (P/Invoke import name,
//   scope library and flags). Loads and executes nothing.
// mode=il: loads the assembly by reflection (metadata only, no method
//   is invoked) and dumps each method's IL byte length/hex plus every
//   resolved call/callvirt target name found in the IL stream. This is
//   the generated-IL evidence for the managed caller/adapter and host:
//   generated managedCaller must P/Invoke kernel with separate outcome/
//   payload out parameters and branch on the outcome code only;
//   generated ContainedAdjust must call Body and catch
//   System.Exception (common handler, Step 58 containment rule; no fixture
//   type-name matching); the host must call
//   GetFunctionPointerForDelegate.
internal static class Program
{
    private static int Main(string[] args)
    {
        if (args.Length != 2 || (args[1] != "metadata" && args[1] != "il"))
        {
            Console.Error.WriteLine("usage: Step58Inspector <dll> <metadata|il>");
            return 2;
        }
        if (args[1] == "metadata")
        {
            return Metadata(args[0]);
        }
        return Il(args[0]);
    }

    private static int Metadata(string path)
    {
        using var stream = File.OpenRead(path);
        using var peReader = new PEReader(stream);
        if (!peReader.HasMetadata)
        {
            Console.Error.WriteLine("no CLI metadata");
            return 2;
        }
        MetadataReader reader = peReader.GetMetadataReader();
        Console.WriteLine($"IsAssembly={reader.IsAssembly}");
        AssemblyDefinition asm = reader.GetAssemblyDefinition();
        Console.WriteLine($"AssemblyName={reader.GetString(asm.Name)}");
        Console.WriteLine($"AssemblyVersion={asm.Version}");

        var methodNames = new Dictionary<int, string>();
        int row = 0;
        foreach (TypeDefinitionHandle handle in reader.TypeDefinitions)
        {
            row++;
            TypeDefinition type = reader.GetTypeDefinition(handle);
            string ns = reader.GetString(type.Namespace);
            string name = reader.GetString(type.Name);
            Console.WriteLine($"TypeDef row={row} Type={ns}.{name} Attributes={type.Attributes}");
            foreach (MethodDefinitionHandle mh in type.GetMethods())
            {
                MethodDefinition method = reader.GetMethodDefinition(mh);
                string mname = reader.GetString(method.Name);
                int mrow = MetadataTokens.GetRowNumber(mh);
                methodNames[mrow] = mname;
                int paramCount = method.GetParameters().Count;
                Console.WriteLine(
                    $"MethodDef row={mrow} Type={ns}.{name} Method={mname} " +
                    $"Attributes={method.Attributes} ImplAttributes={method.ImplAttributes} " +
                    $"RVA={method.RelativeVirtualAddress} ParamCount={paramCount} " +
                    $"GenericParameterCount={method.GetGenericParameters().Count} " +
                    $"SignatureBlobHex={Convert.ToHexString(reader.GetBlobBytes(method.Signature))}");
            }
        }

        return 0;
    }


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

    private static int Il(string path)
    {
        Assembly asm = Assembly.LoadFrom(Path.GetFullPath(path));
        Console.WriteLine($"IlAssembly={asm.GetName().Name} Location={asm.Location}");
        int rc = 0;
        foreach (Type type in asm.GetTypes())
        {
            Console.WriteLine($"IlType={type.FullName}");
            foreach (MethodInfo method in type.GetMethods(
                BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Static | BindingFlags.Instance |
                BindingFlags.DeclaredOnly))
            {
                MethodBody body = method.GetMethodBody();
                foreach (CustomAttributeData cad in method.GetCustomAttributesData())
                {
                    string cadName = cad.AttributeType.FullName;
                    if (cadName != null && (cadName.Contains("DllImport") || cadName.Contains("UnmanagedCallConv")))
                    {
                        string ctorArgs = string.Join(",", cad.ConstructorArguments);
                        var named = new List<string>();
                        foreach (CustomAttributeNamedArgument na in cad.NamedArguments)
                        {
                            named.Add(na.MemberName + "=" + FlattenTypedValue(na.TypedValue));
                        }
                        Console.WriteLine(
                            $"IlMethodAttr={type.FullName}.{method.Name} Attr={cadName} CtorArgs=[{ctorArgs}] NamedArgs=[{string.Join(";", named)}]");
                    }
                }
                if (body == null)
                {
                    Console.WriteLine($"IlMethod={type.FullName}.{method.Name} IL=null");
                    continue;
                }
                byte[] il = body.GetILAsByteArray();
                Console.WriteLine(
                    $"IlMethod={type.FullName}.{method.Name} ILLen={il.Length} " +
                    $"ILHex={Convert.ToHexString(il)}");
                Module module = method.Module;
                for (int i = 0; i + 4 < il.Length; i++)
                {
                    byte op = il[i];
                    if (op != 0x28 && op != 0x6F) // call / callvirt
                    {
                        continue;
                    }
                    int token = BitConverter.ToInt32(il, i + 1);
                    string resolved;
                    try
                    {
                        MemberInfo member = module.ResolveMember(token);
                        resolved = member == null ? "?" : member.DeclaringType.FullName + "." + member.Name;
                    }
                    catch (Exception ex)
                    {
                        resolved = "unresolved:0x" + token.ToString("x8") + ":" + ex.GetType().Name;
                    }
                    Console.WriteLine(
                        $"IlCall from={type.FullName}.{method.Name} at IL_{i:x4} op={(op == 0x28 ? "call" : "callvirt")} token=0x{token:x8} target={resolved}");
                }
            }
        }
        return rc;
    }
}
