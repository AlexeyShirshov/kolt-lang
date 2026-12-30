using System.Collections;
using System.Globalization;
using System.Reflection;
using System.Text;

namespace Kolt.Frontend.Prototype;

/// <summary>
/// Resolves the canonical declaration id of <c>kotlin.io.ConsoleKt.println</c> from a
/// stdlib reference assembly by reading its
/// <c>Kolt.Runtime.CompilerServices.KotlinDeclarationIdentityAttribute</c>.
/// </summary>
public static class StdlibIdentity
{
    private static readonly Dictionary<string, string> Cache = new(StringComparer.OrdinalIgnoreCase);
    private static readonly Lock CacheLock = new();

    public static string ResolvePrintlnDeclarationId(string stdlibRefPath)
    {
        var fullPath = Path.GetFullPath(stdlibRefPath);
        lock (CacheLock)
        {
            if (Cache.TryGetValue(fullPath, out var cached))
            {
                return cached;
            }
        }

        if (!File.Exists(fullPath))
        {
            throw new InvalidOperationException($"stdlib reference assembly not found: '{fullPath}'");
        }

        var frameworkRefs = DiscoverFrameworkRefDlls();
        var resolverPaths = new List<string>(frameworkRefs) { fullPath };
        var resolver = new PathAssemblyResolver(resolverPaths);
        // Ref-pack based resolution: the core assembly present there is System.Runtime.
        const string coreAssemblyName = "System.Runtime";
        using var loadContext = new MetadataLoadContext(resolver, coreAssemblyName);
        var assembly = loadContext.LoadFromAssemblyPath(fullPath);
        var type = assembly.GetType("kotlin.io.ConsoleKt")
            ?? throw new InvalidOperationException(
                $"type 'kotlin.io.ConsoleKt' not found in stdlib reference assembly '{fullPath}'");
        var method = type.GetMethods()
            .FirstOrDefault(m => m.Name == "println" && m.GetParameters().Length == 1)
            ?? throw new InvalidOperationException(
                "method 'println' with 1 parameter not found on 'kotlin.io.ConsoleKt'");

        const string attributeName = "Kolt.Runtime.CompilerServices.KotlinDeclarationIdentityAttribute";
        var attribute = method.GetCustomAttributesData()
            .FirstOrDefault(a => a.AttributeType.FullName == attributeName)
            ?? throw new InvalidOperationException(
                $"method 'kotlin.io.ConsoleKt.println' has no {attributeName}");
        var args = attribute.ConstructorArguments;
        if (args.Count < 2)
        {
            throw new InvalidOperationException(
                $"{attributeName} on 'println' has {args.Count} constructor argument(s), expected at least 2");
        }

        var format = Convert.ToString(args[0].Value, CultureInfo.InvariantCulture);
        if (format != "bir-msgpack/1")
        {
            throw new InvalidOperationException(
                $"KotlinDeclarationIdentityAttribute arg0 is '{format}', expected 'bir-msgpack/1'");
        }

        var id = DecodeDeclarationId(args[1].Value);
        lock (CacheLock)
        {
            Cache[fullPath] = id;
        }
        return id;
    }

    private static string DecodeDeclarationId(object? value)
    {
        if (value is string text)
        {
            return text;
        }
        var bytes = value switch
        {
            byte[] b => b,
            IEnumerable enumerable => enumerable.Cast<object?>().Select(ElementToByte).ToArray(),
            _ => throw new InvalidOperationException(
                $"KotlinDeclarationIdentityAttribute arg1 has unexpected type '{value?.GetType().FullName}', expected byte[] or string"),
        };
        return DecodeMsgpackDeclarationId(bytes);
    }

    private static byte ElementToByte(object? element)
    {
        // Reflection over custom-attribute data boxes array elements as
        // CustomAttributeTypedArgument values; accept those plus plain numbers.
        var raw = element is CustomAttributeTypedArgument typed ? typed.Value : element;
        return Convert.ToByte(raw, CultureInfo.InvariantCulture);
    }

    internal static string DecodeMsgpackDeclarationId(byte[] bytes)
    {
        var pos = 0;
        var mapCount = ReadMapHeader(bytes, ref pos);
        if (mapCount <= 0)
        {
            throw new InvalidOperationException("declaration-id msgpack payload is an empty map, expected key 0");
        }

        var key = ReadUnsigned(bytes, ref pos, "map key");
        if (key != 0)
        {
            throw new InvalidOperationException($"declaration-id msgpack payload key is {key}, expected 0");
        }

        if (pos >= bytes.Length)
        {
            throw new InvalidOperationException("declaration-id msgpack payload ends before the value for key 0");
        }
        var marker = bytes[pos];
        if (marker == 0xc4) // bin8
        {
            pos++;
            var length = ReadByte(bytes, ref pos, "bin8 length");
            if (length != 32)
            {
                throw new InvalidOperationException(
                    $"declaration-id msgpack bin8 length is {length}, expected 32 digest bytes");
            }
            EnsureAvailable(bytes, pos, length, "bin8 digest");
            var digest = bytes.AsSpan(pos, length);
            return "kolt-declaration-v1:" + Convert.ToHexString(digest).ToLowerInvariant();
        }
        if ((marker & 0xe0) == 0xa0 || marker is 0xd9 or 0xda or 0xdb) // fixstr / str8 / str16 / str32
        {
            int length = (marker & 0xe0) == 0xa0
                ? marker & 0x1f
                : marker switch
                {
                    0xd9 => ReadByte(bytes, ref pos, "str8 length"),
                    0xda => ReadU16(bytes, ref pos, "str16 length"),
                    _ => ReadU32(bytes, ref pos, "str32 length"),
                };
            // For fixstr the marker byte itself must be consumed.
            if ((marker & 0xe0) == 0xa0)
            {
                pos++;
            }
            EnsureAvailable(bytes, pos, length, "string value");
            return Encoding.UTF8.GetString(bytes, pos, length);
        }
        throw new InvalidOperationException(
            $"declaration-id msgpack value has unexpected marker 0x{marker:x2}, expected bin8 (0xc4) or a string");
    }

    private static long ReadMapHeader(byte[] bytes, ref int pos)
    {
        var marker = ReadByte(bytes, ref pos, "map header");
        if ((marker & 0xf0) == 0x80)
        {
            return marker & 0x0f;
        }
        if (marker == 0xde)
        {
            return ReadU16(bytes, ref pos, "map16 count");
        }
        if (marker == 0xdf)
        {
            return ReadU32(bytes, ref pos, "map32 count");
        }
        throw new InvalidOperationException(
            $"declaration-id msgpack payload starts with 0x{marker:x2}, expected a map header (0x80|n)");
    }

    private static ulong ReadUnsigned(byte[] bytes, ref int pos, string what)
    {
        var marker = ReadByte(bytes, ref pos, what);
        return marker switch
        {
            >= 0x00 and <= 0x7f => (ulong)marker,
            0xcc => (ulong)ReadByte(bytes, ref pos, what),
            0xcd => (ulong)ReadU16(bytes, ref pos, what),
            0xce => (ulong)ReadU32(bytes, ref pos, what),
            0xcf => ReadU64(bytes, ref pos, what),
            _ => throw new InvalidOperationException(
                $"declaration-id msgpack {what} has unexpected marker 0x{marker:x2}"),
        };
    }

    private static byte ReadByte(byte[] bytes, ref int pos, string what)
    {
        EnsureAvailable(bytes, pos, 1, what);
        return bytes[pos++];
    }

    private static int ReadU16(byte[] bytes, ref int pos, string what)
    {
        EnsureAvailable(bytes, pos, 2, what);
        var value = (bytes[pos] << 8) | bytes[pos + 1];
        pos += 2;
        return value;
    }

    private static int ReadU32(byte[] bytes, ref int pos, string what)
    {
        EnsureAvailable(bytes, pos, 4, what);
        var value = (bytes[pos] << 24) | (bytes[pos + 1] << 16) | (bytes[pos + 2] << 8) | bytes[pos + 3];
        pos += 4;
        if (value < 0)
        {
            throw new InvalidOperationException($"declaration-id msgpack {what} is too large");
        }
        return value;
    }

    private static ulong ReadU64(byte[] bytes, ref int pos, string what)
    {
        EnsureAvailable(bytes, pos, 8, what);
        ulong value = 0;
        for (var i = 0; i < 8; i++)
        {
            value = (value << 8) | bytes[pos + i];
        }
        pos += 8;
        return value;
    }

    private static void EnsureAvailable(byte[] bytes, int pos, int count, string what)
    {
        if (pos < 0 || count < 0 || pos + count > bytes.Length)
        {
            throw new InvalidOperationException(
                $"declaration-id msgpack payload is truncated while reading {what}");
        }
    }

    /// <summary>
    /// Framework reference dlls for a MetadataLoadContext: env <c>KOLT_SPIKE_REFPACK</c>
    /// (a ref-pack directory) if set, otherwise the highest 10.x
    /// <c>Microsoft.NETCore.App.Ref/*/ref/net10.0</c> under the dotnet root found via
    /// <c>DOTNET_ROOT</c>/PATH, <c>~/.dotnet</c>, <c>/usr/share/dotnet</c> or
    /// <c>/usr/lib/dotnet</c>.
    /// </summary>
    internal static IReadOnlyList<string> DiscoverFrameworkRefDlls()
    {
        var envDir = Environment.GetEnvironmentVariable("KOLT_SPIKE_REFPACK");
        if (!string.IsNullOrWhiteSpace(envDir) && Directory.Exists(envDir))
        {
            var dlls = Directory.GetFiles(envDir, "*.dll").OrderBy(p => p, StringComparer.Ordinal).ToArray();
            if (dlls.Length > 0)
            {
                return dlls;
            }
        }

        string? bestDir = null;
        Version? bestVersion = null;
        foreach (var root in CandidateDotnetRoots())
        {
            var packs = Path.Combine(root, "packs", "Microsoft.NETCore.App.Ref");
            if (!Directory.Exists(packs))
            {
                continue;
            }
            foreach (var versionDir in Directory.GetDirectories(packs))
            {
                if (!Version.TryParse(Path.GetFileName(versionDir), out var version) || version.Major != 10)
                {
                    continue;
                }
                var refDir = Path.Combine(versionDir, "ref", "net10.0");
                if (!Directory.Exists(refDir))
                {
                    continue;
                }
                if (bestVersion == null || version > bestVersion)
                {
                    bestVersion = version;
                    bestDir = refDir;
                }
            }
        }

        if (bestDir == null)
        {
            throw new InvalidOperationException(
                "could not locate a Microsoft.NETCore.App.Ref 'ref/net10.0' directory for the highest 10.x pack " +
                "(set KOLT_SPIKE_REFPACK to a ref-pack directory)");
        }
        return Directory.GetFiles(bestDir, "*.dll").OrderBy(p => p, StringComparer.Ordinal).ToArray();
    }

    private static IEnumerable<string> CandidateDotnetRoots()
    {
        var seen = new HashSet<string>(StringComparer.Ordinal);
        var roots = new List<string>();
        void Add(string? root)
        {
            if (!string.IsNullOrWhiteSpace(root) && seen.Add(root))
            {
                roots.Add(root);
            }
        }

        Add(Environment.GetEnvironmentVariable("DOTNET_ROOT"));
        var pathVar = Environment.GetEnvironmentVariable("PATH") ?? string.Empty;
        foreach (var entry in pathVar.Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries))
        {
            if (File.Exists(Path.Combine(entry, "dotnet")) || File.Exists(Path.Combine(entry, "dotnet.exe")))
            {
                Add(entry);
            }
        }
        var home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        if (!string.IsNullOrEmpty(home))
        {
            Add(Path.Combine(home, ".dotnet"));
        }
        Add("/usr/share/dotnet");
        Add("/usr/lib/dotnet");
        return roots;
    }
}
