// Stage-1 test host for issue-61 step 04: metadata inspection and execution of a compiled
// user program assembly. It is test scaffolding only; the compiler path never invokes it.
using System;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;
using System.Runtime.Loader;

sealed class NameProvider : ISignatureTypeProvider<string, object>
{
    public string GetArrayType(string elementType, ArrayShape shape) =>
        elementType + "[" + new string(',', Math.Max(0, shape.Rank - 1)) + "]";
    public string GetByReferenceType(string elementType) => elementType + "&";
    public string GetFunctionPointerType(MethodSignature<string> signature) =>
        "fnptr(" + string.Join(",", signature.ParameterTypes) + "):" + signature.ReturnType;
    public string GetGenericInstantiation(string genericType, ImmutableArray<string> typeArguments) =>
        genericType + "<" + string.Join(",", typeArguments) + ">";
    public string GetGenericMethodParameter(object genericContext, int index) => "!!" + index;
    public string GetGenericTypeParameter(object genericContext, int index) => "!" + index;
    public string GetModifiedType(string modifier, string unmodifiedType, bool isRequired) =>
        (isRequired ? "modreq(" : "modopt(") + modifier + ")" + unmodifiedType;
    public string GetPinnedType(string elementType) => elementType + " pinned";
    public string GetPointerType(string elementType) => elementType + "*";
    public string GetPrimitiveType(PrimitiveTypeCode typeCode) => typeCode switch
    {
        PrimitiveTypeCode.Void => "System.Void",
        PrimitiveTypeCode.Boolean => "System.Boolean",
        PrimitiveTypeCode.Char => "System.Char",
        PrimitiveTypeCode.SByte => "System.SByte",
        PrimitiveTypeCode.Byte => "System.Byte",
        PrimitiveTypeCode.Int16 => "System.Int16",
        PrimitiveTypeCode.UInt16 => "System.UInt16",
        PrimitiveTypeCode.Int32 => "System.Int32",
        PrimitiveTypeCode.UInt32 => "System.UInt32",
        PrimitiveTypeCode.Int64 => "System.Int64",
        PrimitiveTypeCode.UInt64 => "System.UInt64",
        PrimitiveTypeCode.Single => "System.Single",
        PrimitiveTypeCode.Double => "System.Double",
        PrimitiveTypeCode.String => "System.String",
        PrimitiveTypeCode.IntPtr => "System.IntPtr",
        PrimitiveTypeCode.UIntPtr => "System.UIntPtr",
        PrimitiveTypeCode.Object => "System.Object",
        _ => "System." + typeCode,
    };
    public string GetSZArrayType(string elementType) => elementType + "[]";
    public string GetTypeFromDefinition(MetadataReader reader, TypeDefinitionHandle handle, byte rawTypeKind)
    {
        var definition = reader.GetTypeDefinition(handle);
        var name = reader.GetString(definition.Name);
        var ns = reader.GetString(definition.Namespace);
        return string.IsNullOrEmpty(ns) ? name : ns + "." + name;
    }
    public string GetTypeFromReference(MetadataReader reader, TypeReferenceHandle handle, byte rawTypeKind)
    {
        var reference = reader.GetTypeReference(handle);
        var name = reader.GetString(reference.Name);
        var ns = reader.GetString(reference.Namespace);
        return string.IsNullOrEmpty(ns) ? name : ns + "." + name;
    }
    public string GetTypeFromSpecification(MetadataReader reader, object genericContext, TypeSpecificationHandle handle, byte rawTypeKind) =>
        reader.GetTypeSpecification(handle).DecodeSignature(this, genericContext);
}

sealed class DirectoryLoadContext : AssemblyLoadContext
{
    readonly string _directory;
    public DirectoryLoadContext(string directory) : base("stage1-runner", isCollectible: false) => _directory = directory;
    protected override Assembly Load(AssemblyName assemblyName)
    {
        var candidate = Path.Combine(_directory, assemblyName.Name + ".dll");
        return File.Exists(candidate) ? LoadFromAssemblyPath(candidate) : null;
    }
}

static class Program
{
    static string ParentName(MetadataReader reader, EntityHandle parent)
    {
        if (parent.Kind == HandleKind.TypeReference)
        {
            var reference = reader.GetTypeReference((TypeReferenceHandle)parent);
            var ns = reader.GetString(reference.Namespace);
            var name = reader.GetString(reference.Name);
            return string.IsNullOrEmpty(ns) ? name : ns + "." + name;
        }
        if (parent.Kind == HandleKind.TypeDefinition)
        {
            var definition = reader.GetTypeDefinition((TypeDefinitionHandle)parent);
            var ns = reader.GetString(definition.Namespace);
            var name = reader.GetString(definition.Name);
            return string.IsNullOrEmpty(ns) ? name : ns + "." + name;
        }
        return parent.Kind.ToString();
    }

    static string DecodeMemberSignature(MetadataReader reader, MemberReference reference)
    {
        var provider = new NameProvider();
        if (reference.GetKind() == MemberReferenceKind.Method)
        {
            var signature = reference.DecodeMethodSignature(provider, null);
            return "(" + string.Join(",", signature.ParameterTypes) + "):" + signature.ReturnType;
        }
        return reference.DecodeFieldSignature(provider, null);
    }

    static int Inspect(string path)
    {
        using var stream = File.OpenRead(path);
        using var pe = new PEReader(stream);
        var reader = pe.GetMetadataReader();
        var assembly = reader.GetAssemblyDefinition();
        Console.WriteLine("ASSEMBLY name=" + reader.GetString(assembly.Name) + " version=" + assembly.Version);
        foreach (var handle in reader.AssemblyReferences)
        {
            var reference = reader.GetAssemblyReference(handle);
            Console.WriteLine("REFASM name=" + reader.GetString(reference.Name) + " version=" + reference.Version);
        }
        var provider = new NameProvider();
        foreach (var typeHandle in reader.TypeDefinitions)
        {
            var type = reader.GetTypeDefinition(typeHandle);
            var ns = reader.GetString(type.Namespace);
            var typeName = reader.GetString(type.Name);
            var full = string.IsNullOrEmpty(ns) ? typeName : ns + "." + typeName;
            foreach (var methodHandle in type.GetMethods())
            {
                var method = reader.GetMethodDefinition(methodHandle);
                var methodName = reader.GetString(method.Name);
                var signature = method.DecodeSignature(provider, null);
                Console.WriteLine(
                    "METHOD type=" + full + " name=" + methodName +
                    " sig=(" + string.Join(",", signature.ParameterTypes) + "):" + signature.ReturnType);
                if (method.RelativeVirtualAddress == 0)
                {
                    continue;
                }
                var body = pe.GetMethodBody(method.RelativeVirtualAddress);
                var il = body.GetILBytes();
                Console.WriteLine(
                    "IL type=" + full + " method=" + methodName +
                    " bytes=" + BitConverter.ToString(il).Replace("-", "").ToLowerInvariant());
                for (var i = 0; i + 4 < il.Length; i++)
                {
                    if (il[i] != 0x28 && il[i] != 0x6F && il[i] != 0x73)
                    {
                        continue;
                    }
                    var token = BitConverter.ToInt32(il, i + 1);
                    try
                    {
                        var handle = System.Reflection.Metadata.Ecma335.MetadataTokens.EntityHandle(token);
                        if (handle.Kind == HandleKind.MemberReference)
                        {
                            var target = reader.GetMemberReference((MemberReferenceHandle)handle);
                            Console.WriteLine(
                                "CALLTOKEN type=" + full + " method=" + methodName +
                                " opcode=" + il[i].ToString("x2") + " token=0x" + token.ToString("x8") +
                                " target=" + ParentName(reader, target.Parent) + "." + reader.GetString(target.Name) +
                                " sig=" + DecodeMemberSignature(reader, target));
                        }
                        else if (handle.Kind == HandleKind.MethodDefinition)
                        {
                            var target = reader.GetMethodDefinition((MethodDefinitionHandle)handle);
                            Console.WriteLine(
                                "CALLTOKEN type=" + full + " method=" + methodName +
                                " opcode=" + il[i].ToString("x2") + " token=0x" + token.ToString("x8") +
                                " target=" + reader.GetString(target.Name));
                        }
                    }
                    catch (Exception)
                    {
                        // The byte scan is diagnostic only; ignore non-token byte patterns.
                    }
                }
            }
        }
        foreach (var handle in reader.MemberReferences)
        {
            var reference = reader.GetMemberReference(handle);
            Console.WriteLine(
                "MEMBERREF parent=" + ParentName(reader, reference.Parent) +
                " name=" + reader.GetString(reference.Name) +
                " sig=" + DecodeMemberSignature(reader, reference));
        }
        return 0;
    }

    static object ParseArgument(string spec, Type parameterType)
    {
        var split = spec.IndexOf(':');
        if (split < 0)
        {
            throw new ArgumentException("argument spec must be int:<n> or bool:<true|false>: " + spec);
        }
        var kind = spec.Substring(0, split);
        var value = spec.Substring(split + 1);
        if (parameterType == typeof(int))
        {
            return int.Parse(value, CultureInfo.InvariantCulture);
        }
        if (parameterType == typeof(bool))
        {
            return bool.Parse(value);
        }
        throw new ArgumentException("unsupported parameter type " + parameterType + " for " + spec);
    }

    static int Run(string directory, string assemblyFile, string typeName, string methodName, string expected, string[] specs)
    {
        var context = new DirectoryLoadContext(Path.GetFullPath(directory));
        var assembly = context.LoadFromAssemblyPath(Path.GetFullPath(Path.Combine(directory, assemblyFile)));
        var type = assembly.GetType(typeName, throwOnError: true);
        // Step 15: select by exact parameter types derived from the argument specs
        // (int:/bool:), never by name alone -- same-name overloads are ambiguous by name.
        MethodInfo method = null;
        var candidates = 0;
        foreach (var candidate in type.GetMethods(BindingFlags.Public | BindingFlags.Static))
        {
            if (candidate.Name != methodName)
            {
                continue;
            }
            var candidateParameters = candidate.GetParameters();
            if (candidateParameters.Length != specs.Length)
            {
                continue;
            }
            var matches = true;
            for (var i = 0; i < specs.Length; i++)
            {
                var kind = specs[i].Substring(0, specs[i].IndexOf(':'));
                if (kind == "int" && candidateParameters[i].ParameterType != typeof(int))
                {
                    matches = false;
                }
                if (kind == "bool" && candidateParameters[i].ParameterType != typeof(bool))
                {
                    matches = false;
                }
            }
            if (matches)
            {
                method = candidate;
                candidates++;
            }
        }
        if (candidates != 1)
        {
            Console.Error.WriteLine("runner: expected exactly one applicable method " + typeName + "." + methodName + " for " + specs.Length + " argument(s), found " + candidates);
            return 2;
        }
        var parameters = method.GetParameters();
        if (parameters.Length != specs.Length)
        {
            Console.Error.WriteLine("runner: argument count mismatch: expected " + parameters.Length + ", got " + specs.Length);
            return 2;
        }
        var arguments = new object[specs.Length];
        for (var i = 0; i < specs.Length; i++)
        {
            arguments[i] = ParseArgument(specs[i], parameters[i].ParameterType);
        }
        var result = method.Invoke(null, arguments);
        string text;
        if (method.ReturnType == typeof(void))
        {
            text = "void";
        }
        else if (result is bool boolean)
        {
            text = boolean ? "true" : "false";
        }
        else if (result is IFormattable formattable)
        {
            text = formattable.ToString(null, CultureInfo.InvariantCulture);
        }
        else
        {
            text = result == null ? "null" : result.ToString();
        }
        Console.WriteLine("RESULT=" + text + " EXPECTED=" + expected);
        return text == expected ? 0 : 1;
    }

    static int Main(string[] args)
    {
        if (args.Length >= 2 && args[0] == "inspect")
        {
            return Inspect(args[1]);
        }
        if (args.Length >= 6 && args[0] == "run")
        {
            return Run(args[1], args[2], args[3], args[4], args[5], args.Skip(6).ToArray());
        }
        Console.Error.WriteLine("usage: Stage1Runner inspect <assembly.dll> | run <dir> <assembly.dll> <type> <method> <expected> [int:<n>|bool:<v>]...");
        return 2;
    }
}
