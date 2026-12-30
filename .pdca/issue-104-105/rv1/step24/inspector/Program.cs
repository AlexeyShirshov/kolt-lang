using System;
using System.IO;
using System.Reflection;
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;

// Step 24 metadata probe (not a compiler stage): reads InteropProbe.Reader
// metadata with System.Reflection.Metadata, mirroring the PEReader pattern
// (Context7 /dotnet/docs: PEReader -> ReadOnlySpan<byte> -> PEReader(stream),
// HasMetadata -> GetMetadataReader(), reader.IsAssembly).
internal static class Program
{
    private static int Main(string[] args)
    {
        if (args.Length != 1)
        {
            Console.Error.WriteLine("usage: Step24Inspector <InteropProbe.dll>");
            return 2;
        }

        using var stream = File.OpenRead(args[0]);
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

        bool foundType = false;
        bool foundMethod = false;
        foreach (TypeDefinitionHandle handle in reader.TypeDefinitions)
        {
            TypeDefinition type = reader.GetTypeDefinition(handle);
            string ns = reader.GetString(type.Namespace);
            string name = reader.GetString(type.Name);
            if (ns != "InteropProbe" || name != "Reader")
            {
                continue;
            }

            foundType = true;
            Console.WriteLine($"Type={ns}.{name}");
            Console.WriteLine($"TypeAttributes={type.Attributes}");
            Console.WriteLine($"TypeVisibilityMask={(int)type.Attributes & 7}");
            foreach (MethodDefinitionHandle mh in type.GetMethods())
            {
                MethodDefinition method = reader.GetMethodDefinition(mh);
                string mname = reader.GetString(method.Name);
                if (mname != "ReadAsync")
                {
                    continue;
                }

                foundMethod = true;
                Console.WriteLine($"Method={mname}");
                Console.WriteLine($"MethodAttributes={method.Attributes}");
                Console.WriteLine($"MethodAccessMask={(int)method.Attributes & 7}");
                Console.WriteLine($"MethodIsStatic={((int)method.Attributes & 16) != 0}");
                Console.WriteLine($"MethodGenericParameterCount={method.GetGenericParameters().Count}");
                Console.WriteLine($"ImplAttributes={method.ImplAttributes}");
                Console.WriteLine($"SignatureBlobHex={Convert.ToHexString(reader.GetBlobBytes(method.Signature))}");
            }
        }

        int typeRefRow = 0;
        foreach (TypeReferenceHandle trh in reader.TypeReferences)
        {
            typeRefRow++;
            TypeReference tr = reader.GetTypeReference(trh);
            Console.WriteLine($"TypeRefRow={typeRefRow} Name={reader.GetString(tr.Name)} Namespace={reader.GetString(tr.Namespace)}");
        }
        Console.WriteLine($"FoundType={foundType}");
        Console.WriteLine($"FoundMethod={foundMethod}");
        return foundType && foundMethod ? 0 : 2;
    }
}
