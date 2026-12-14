/*
 * Direct CLR metadata import for the bounded #61 step-03 slice.
 *
 * Reads only the exact target compile-reference assemblies explicitly supplied by the caller
 * through System.Reflection.Metadata / System.Reflection.PortableExecutable. It never loads
 * or executes an imported assembly, never scans neighbouring directories or the compiler
 * environment, and never treats a runtime-only assembly as a compile reference.
 *
 * The decoded-signature rules follow the narrow primitive slice of the accepted FIR port:
 * public static non-generic methods whose signatures contain only Int32, Boolean and (for
 * returns) Void. Ordinary CLR members carry their CLR identity (assembly, owner, decoded
 * signature), not a fabricated Kolt source declaration identity.
 */

package Kolt.Semantic

import System.Convert
import System.Exception
import System.IO.File
import System.Reflection.Metadata.*
import System.Reflection.PortableExecutable.PEReader
import System.Text.Encoding

class ClrMethodSymbol(
    val assemblyName: String,
    val assemblyVersion: String,
    val owner: String,
    val methodName: String,
    val supported: Boolean,
    val argumentTypes: List<LogicalType>,
    val returnType: LogicalType,
    val clrArgumentTypes: List<String>,
    val clrReturnType: String,
    // Exact portable CLR declaration identity (owner scope/name + raw signature + raw name);
    // a metadata identity fact, independent of BIR/CIR. Consumed by the temporary BIR bridge
    // so the backend selects this already-chosen MethodDef instead of re-resolving overloads.
    val clrDeclarationKey: String
) {
    fun logicalSignature(): String {
        var text = methodName + "("
        var i = 0
        while (i < argumentTypes.size) {
            if (i > 0) {
                text = text + ", "
            }
            text = text + argumentTypes[i].name
            i = i + 1
        }
        return text + "): " + returnType.name
    }

    fun clrSignature(): String {
        var text = methodName + "("
        var i = 0
        while (i < clrArgumentTypes.size) {
            if (i > 0) {
                text = text + ", "
            }
            text = text + clrArgumentTypes[i]
            i = i + 1
        }
        return text + "): " + clrReturnType
    }

    fun identityKey(): String {
        return assemblyName + "@" + assemblyVersion + "::" + owner + "::" + clrSignature()
    }
}

class ClrImportResolution(
    val importPath: String,
    val memberName: String?,
    val owner: String?,
    val candidates: List<ClrMethodSymbol>,
    val error: String?
)

class ClrImportResolutionSet(
    val resolutions: List<ClrImportResolution>,
    val metadataErrors: List<String>
)

private class ParsedClrImport(
    val importPath: String,
    val owner: String,
    val memberName: String
)

private class ClrImportWork(
    val importPath: String,
    val parsed: ParsedClrImport?,
    val candidates: MutableList<ClrMethodSymbol>,
    var foundOwner: Boolean
)

private class DecodedClrType(
    val supported: Boolean,
    val logical: LogicalType,
    val clrName: String
)

private class DecodedMethodSignature(
    val supported: Boolean,
    val argumentTypes: List<LogicalType>,
    val returnType: LogicalType,
    val clrArgumentTypes: List<String>,
    val clrReturnType: String,
    val rawHeader: Int
)

private fun escapeNominalName(text: String): String {
    var result = ""
    var i = 0
    while (i < text.length) {
        val ch = text.substring(i, i + 1)[0]
        val special = ch == '\\' || ch == '+' || ch == ',' || ch == '[' || ch == ']' || ch == '*' || ch == '&'
        if (special) {
            result = result + "\\"
        }
        result = result + ch.toString()
        i = i + 1
    }
    return result
}

private fun jsonString(text: String): String {
    var result = "\""
    var i = 0
    while (i < text.length) {
        val ch = text.substring(i, i + 1)[0]
        if (ch == '\\') {
            result = result + "\\\\"
        } else if (ch == '"') {
            result = result + "\\\""
        } else if (ch == '\n') {
            result = result + "\\n"
        } else if (ch == '\r') {
            result = result + "\\r"
        } else if (ch == '\t') {
            result = result + "\\t"
        } else {
            result = result + ch.toString()
        }
        i = i + 1
    }
    return result + "\""
}

private fun primitiveKeySlot(clrName: String): String {
    if (clrName == "System.Int32") {
        return "primitive:8"
    }
    if (clrName == "System.Boolean") {
        return "primitive:2"
    }
    if (clrName == "System.Void") {
        return "primitive:1"
    }
    return ""
}

private fun buildClrDeclarationKey(
    rawMethodName: String,
    rawOwnerFullName: String,
    assemblyFullName: String,
    decoded: DecodedMethodSignature
): String {
    if (!decoded.supported) {
        return ""
    }
    val returnSlot = primitiveKeySlot(decoded.clrReturnType)
    if (returnSlot.length == 0) {
        return ""
    }
    var parameterSlots = ""
    var parameterIndex = 0
    while (parameterIndex < decoded.clrArgumentTypes.size) {
        val slot = primitiveKeySlot(decoded.clrArgumentTypes[parameterIndex])
        if (slot.length == 0) {
            return ""
        }
        parameterSlots = parameterSlots + slot.length.toString() + ":" + slot
        parameterIndex = parameterIndex + 1
    }
    val shape = decoded.rawHeader.toString() + ":" + decoded.clrArgumentTypes.size.toString() + ":" + parameterSlots
    val leaves = "[" + jsonString(assemblyFullName) + "," + jsonString(escapeNominalName(rawOwnerFullName)) + "]"
    val declaration = "0:" + returnSlot.length.toString() + ":" + returnSlot + ":" + shape + "|" + leaves
    return Convert.ToBase64String(Encoding.UTF8.GetBytes(rawMethodName)) + ":" + declaration
}

fun sanitizeMetadataName(text: String): String {
    var result = ""
    var i = 0
    while (i < text.length) {
        val ch = text.substring(i, i + 1)[0]
        val safe = (ch >= 'a' && ch <= 'z') ||
            (ch >= 'A' && ch <= 'Z') ||
            (ch >= '0' && ch <= '9') ||
            ch == '_' || ch == '.' || ch == '$' || ch == '`' || ch == '+' || ch == '-'
        if (safe) {
            result = result + ch
        } else {
            result = result + "_"
        }
        i = i + 1
    }
    return result
}

private fun baseName(path: String): String {
    var slash = -1
    var i = 0
    while (i < path.length) {
        if (path.substring(i, i + 1) == "/") {
            slash = i
        }
        i = i + 1
    }
    if (slash >= 0 && slash + 1 < path.length) {
        return path.substring(slash + 1, path.length)
    }
    return path
}

private fun parseClrImportPath(importPath: String): ParsedClrImport? {
    var lastDot = -1
    var i = 0
    while (i < importPath.length) {
        if (importPath.substring(i, i + 1) == ".") {
            lastDot = i
        }
        i = i + 1
    }
    if (lastDot <= 0 || lastDot >= importPath.length - 1) {
        return null
    }
    val owner = importPath.substring(0, lastDot)
    val memberName = importPath.substring(lastDot + 1, importPath.length)
    if (owner.length == 0 || memberName.length == 0) {
        return null
    }
    return ParsedClrImport(importPath, owner, memberName)
}

private fun decodeClrType(code: SignatureTypeCode, allowVoid: Boolean): DecodedClrType {
    if (code == SignatureTypeCode.Int32) {
        return DecodedClrType(true, logicalIntType(), "System.Int32")
    }
    if (code == SignatureTypeCode.Boolean) {
        return DecodedClrType(true, logicalBooleanType(), "System.Boolean")
    }
    if (allowVoid && code == SignatureTypeCode.Void) {
        return DecodedClrType(true, logicalUnitType(), "System.Void")
    }
    return DecodedClrType(false, logicalUnitType(), "<unsupported>")
}

private fun decodeMethodSignature(reader: MetadataReader, method: MethodDefinition): DecodedMethodSignature {
    val blobReader = reader.GetBlobReader(method.Signature)
    val header = blobReader.ReadSignatureHeader()
    val rawHeader = header.RawValue.toInt()
    val callingConvention = rawHeader and 15
    if (callingConvention != 0) {
        return DecodedMethodSignature(false, emptyList(), logicalUnitType(), emptyList(), "<unsupported>", rawHeader)
    }
    if (header.IsInstance || header.IsGeneric || header.HasExplicitThis) {
        return DecodedMethodSignature(false, emptyList(), logicalUnitType(), emptyList(), "<unsupported>", rawHeader)
    }
    val parameterCount = blobReader.ReadCompressedInteger()
    if (parameterCount < 0 || parameterCount > 16) {
        return DecodedMethodSignature(false, emptyList(), logicalUnitType(), emptyList(), "<unsupported>", rawHeader)
    }
    val returnDecoded = decodeClrType(blobReader.ReadSignatureTypeCode(), true)
    if (!returnDecoded.supported) {
        return DecodedMethodSignature(false, emptyList(), logicalUnitType(), emptyList(), "<unsupported>", rawHeader)
    }
    val argumentTypes = mutableListOf<LogicalType>()
    val clrArgumentTypes = mutableListOf<String>()
    var supported = true
    var i = 0
    while (i < parameterCount) {
        val parameterDecoded = decodeClrType(blobReader.ReadSignatureTypeCode(), false)
        if (!parameterDecoded.supported) {
            supported = false
        }
        argumentTypes.add(parameterDecoded.logical)
        clrArgumentTypes.add(parameterDecoded.clrName)
        i = i + 1
    }
    if (!supported || blobReader.RemainingBytes != 0) {
        return DecodedMethodSignature(false, emptyList(), logicalUnitType(), emptyList(), "<unsupported>", rawHeader)
    }
    return DecodedMethodSignature(
        true,
        argumentTypes,
        returnDecoded.logical,
        clrArgumentTypes,
        returnDecoded.clrName,
        rawHeader
    )
}

private fun decodeMethodSymbol(
    reader: MetadataReader,
    method: MethodDefinition,
    assemblyName: String,
    assemblyFullName: String,
    assemblyVersion: String,
    rawOwner: String,
    owner: String,
    rawMethodName: String
): ClrMethodSymbol? {
    val decoded = decodeMethodSignature(reader, method)
    return ClrMethodSymbol(
        assemblyName,
        assemblyVersion,
        owner,
        sanitizeMetadataName(rawMethodName),
        decoded.supported,
        decoded.argumentTypes,
        decoded.returnType,
        decoded.clrArgumentTypes,
        decoded.clrReturnType,
        buildClrDeclarationKey(rawMethodName, rawOwner, assemblyFullName, decoded)
    )
}

private fun addCandidate(target: MutableList<ClrMethodSymbol>, candidate: ClrMethodSymbol) {
    val key = candidate.identityKey()
    var i = 0
    while (i < target.size) {
        if (target[i].identityKey() == key) {
            return
        }
        i = i + 1
    }
    target.add(candidate)
}

private fun processReference(
    reader: MetadataReader,
    work: List<ClrImportWork>,
    metadataErrors: MutableList<String>,
    referencePath: String
) {
    if (!reader.IsAssembly) {
        metadataErrors.add(
            "target compile reference is not an assembly: " + sanitizeMetadataName(baseName(referencePath))
        )
        return
    }
    val assemblyDefinition = reader.GetAssemblyDefinition()
    val rawAssemblyName = reader.GetString(assemblyDefinition.Name)
    val assemblyName = sanitizeMetadataName(rawAssemblyName)
    val assemblyFullName = assemblyDefinition.GetAssemblyName().FullName
    val assemblyVersion = sanitizeMetadataName(assemblyDefinition.Version.toString())
    for (typeHandle in reader.TypeDefinitions) {
        val typeDefinition = reader.GetTypeDefinition(typeHandle)
        if (typeDefinition.IsNested) {
            continue
        }
        val typeAttributes = typeDefinition.Attributes.value__
        val visibility = typeAttributes and 7
        if (visibility != 1) {
            continue
        }
        val namespaceText = reader.GetString(typeDefinition.Namespace)
        val nameText = reader.GetString(typeDefinition.Name)
        val fullName = if (namespaceText.length == 0) nameText else namespaceText + "." + nameText
        var workIndex = 0
        while (workIndex < work.size) {
            val item = work[workIndex]
            val parsed = item.parsed
            if (parsed != null && parsed.owner == fullName) {
                item.foundOwner = true
                val sanitizedOwner = sanitizeMetadataName(fullName)
                for (methodHandle in typeDefinition.GetMethods()) {
                    val methodDefinition = reader.GetMethodDefinition(methodHandle)
                    val methodNameText = reader.GetString(methodDefinition.Name)
                    if (methodNameText != parsed.memberName) {
                        continue
                    }
                    val methodAttributes = methodDefinition.Attributes.value__
                    val access = methodAttributes and 7
                    val isPublic = access == 6
                    val isStatic = (methodAttributes and 16) != 0
                    val isSpecial = ((methodAttributes and 2048) != 0) || ((methodAttributes and 4096) != 0)
                    val genericParameterCount = methodDefinition.GetGenericParameters().Count
                    if (!isPublic || !isStatic || isSpecial || genericParameterCount != 0) {
                        continue
                    }
                    val symbol = decodeMethodSymbol(
                        reader,
                        methodDefinition,
                        assemblyName,
                        assemblyFullName,
                        assemblyVersion,
                        fullName,
                        sanitizedOwner,
                        methodNameText
                    )
                    if (symbol != null) {
                        addCandidate(item.candidates, symbol)
                    }
                }
            }
            workIndex = workIndex + 1
        }
    }
}

fun resolveClrImports(importPaths: List<String>, referencePaths: List<String>): ClrImportResolutionSet {
    val work = mutableListOf<ClrImportWork>()
    var importIndex = 0
    while (importIndex < importPaths.size) {
        val importPath = importPaths[importIndex]
        work.add(ClrImportWork(importPath, parseClrImportPath(importPath), mutableListOf<ClrMethodSymbol>(), false))
        importIndex = importIndex + 1
    }

    val metadataErrors = mutableListOf<String>()
    var referenceIndex = 0
    while (referenceIndex < referencePaths.size) {
        val referencePath = referencePaths[referenceIndex]
        if (referencePath.length > 0) {
            try {
                val stream = File.OpenRead(referencePath)
                try {
                    val peReader = PEReader(stream)
                    try {
                        val metadataReader = peReader.GetMetadataReader()
                        processReference(metadataReader, work, metadataErrors, referencePath)
                    } finally {
                        peReader.Dispose()
                    }
                } finally {
                    stream.Dispose()
                }
            } catch (exception: Exception) {
                metadataErrors.add(
                    "target compile reference could not be read: " + sanitizeMetadataName(baseName(referencePath))
                )
            }
        }
        referenceIndex = referenceIndex + 1
    }

    val resolutions = mutableListOf<ClrImportResolution>()
    var i = 0
    while (i < work.size) {
        val item = work[i]
        val parsed = item.parsed
        if (parsed == null) {
            resolutions.add(
                ClrImportResolution(
                    item.importPath,
                    null,
                    null,
                    emptyList(),
                    "unresolved or unsupported CLR member import '" + sanitizeMetadataName(item.importPath) +
                        "' (expected Namespace.Type.Member)"
                )
            )
        } else if (!item.foundOwner) {
            resolutions.add(
                ClrImportResolution(
                    item.importPath,
                    parsed.memberName,
                    null,
                    emptyList(),
                    "CLR type '" + sanitizeMetadataName(parsed.owner) +
                        "' was not found in target compile references"
                )
            )
        } else if (item.candidates.size == 0) {
            resolutions.add(
                ClrImportResolution(
                    item.importPath,
                    parsed.memberName,
                    sanitizeMetadataName(parsed.owner),
                    emptyList(),
                    "public static CLR member '" + sanitizeMetadataName(parsed.memberName) +
                        "' was not found in type '" + sanitizeMetadataName(parsed.owner) +
                        "' in target compile references"
                )
            )
        } else {
            resolutions.add(
                ClrImportResolution(
                    item.importPath,
                    parsed.memberName,
                    item.candidates[0].owner,
                    item.candidates,
                    null
                )
            )
        }
        i = i + 1
    }
    return ClrImportResolutionSet(resolutions, metadataErrors)
}
