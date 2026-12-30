// Step 45 IL/metadata inspector (auxiliary evidence code, not product; from accepted Step 41/44).
// Lists methods with attribute type names and all TypeReference names, so the
// executed metadata can be checked for a SuppressGCTransition reference.
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;

internal static class Program
{
    private static string TypeName(MetadataReader md, EntityHandle h)
    {
        if (h.Kind == HandleKind.TypeReference)
        {
            var tr = md.GetTypeReference((TypeReferenceHandle)h);
            string ns = md.GetString(tr.Namespace);
            return (ns.Length > 0 ? ns + "." : "") + md.GetString(tr.Name);
        }
        if (h.Kind == HandleKind.TypeSpecification)
            return "<typespec>";
        return "<" + h.Kind + ">";
    }

    private static string AttrName(MetadataReader md, CustomAttributeHandle cah)
    {
        var ca = md.GetCustomAttribute(cah);
        if (ca.Constructor.Kind == HandleKind.MemberReference)
        {
            var mr = md.GetMemberReference((MemberReferenceHandle)ca.Constructor);
            return TypeName(md, mr.Parent);
        }
        return "<ctor:" + ca.Constructor.Kind + ">";
    }

    private static int Main(string[] args)
    {
        if (args.Length < 1) { Console.Error.WriteLine("usage: inspector <assembly>"); return 2; }
        using var fs = File.OpenRead(args[0]);
        using var pe = new PEReader(fs);
        var md = pe.GetMetadataReader();
        Console.WriteLine("assembly=" + Path.GetFileName(args[0]));
        var typeRefs = new SortedSet<string>();
        foreach (var trh in md.TypeReferences)
        {
            var tr = md.GetTypeReference(trh);
            typeRefs.Add((md.GetString(tr.Namespace) + "." + md.GetString(tr.Name)).TrimStart('.'));
        }
        Console.WriteLine("typerefs-containing-Suppress:");
        int suppressRefs = 0;
        foreach (var n in typeRefs)
            if (n.IndexOf("Suppress", StringComparison.OrdinalIgnoreCase) >= 0)
            { Console.WriteLine("  " + n); suppressRefs++; }
        Console.WriteLine("suppress-typeref-count=" + suppressRefs);
        foreach (var tdh in md.TypeDefinitions)
        {
            var td = md.GetTypeDefinition(tdh);
            string tname = md.GetString(td.Name);
            foreach (var mdh in td.GetMethods())
            {
                var m = md.GetMethodDefinition(mdh);
                string mname = md.GetString(m.Name);
                var attrs = new List<string>();
                foreach (var cah in m.GetCustomAttributes()) attrs.Add(AttrName(md, cah));
                Console.WriteLine($"type={tname} method={mname} rva={m.RelativeVirtualAddress} attrs=[{string.Join(",", attrs)}] implattrs=0x{(int)m.Attributes:X} pinvokeImplBit2000={(((int)m.Attributes & 0x2000) != 0)}");
                // Dump DllImportAttribute constructor blob hex for binding facts.
                foreach (var cah in m.GetCustomAttributes())
                {
                    if (AttrName(md, cah).EndsWith("DllImportAttribute"))
                    {
                        var blob = md.GetBlobBytes(md.GetCustomAttribute(cah).Value);
                        Console.WriteLine("  dllimport-blob=" + BitConverter.ToString(blob).Replace("-", ""));
                    }
                }
            }
        }
        // Reflection view of the executed binding. System.Reflection.Metadata
        // does not surface the ImplMap table; reflection reconstructs
        // DllImportAttribute from it, which is the binding the runtime uses.
        var asm = Assembly.LoadFrom(Path.GetFullPath(args[0]));
        var progType = asm.GetType("Program");
        Console.WriteLine("reflection-type=" + (progType == null ? "<null>" : progType.FullName));
        if (progType != null)
        {
            foreach (var mi in progType.GetMethods(BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Static | BindingFlags.Instance))
            {
                var cad = new List<string>();
                foreach (var d in mi.GetCustomAttributesData())
                    cad.Add(d.AttributeType.FullName);
                Console.WriteLine($"refl method={mi.Name} attrs=0x{(int)mi.Attributes:X} pinvokeImplBit2000={(((int)mi.Attributes & 0x2000) != 0)} implflags=0x{(int)mi.GetMethodImplementationFlags():X} customattrs=[{string.Join(",", cad)}]");
            }
        }
        return 0;
    }
}
