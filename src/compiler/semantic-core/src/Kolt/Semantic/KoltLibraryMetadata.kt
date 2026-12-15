/*
 * Direct CLR metadata import for the bounded #61 step-08 separate-compilation slice.
 *
 * Resolves an exported top-level Kolt function declaration (e.g. math.sumSquares)
 * from a separately compiled Kolt library assembly present in the exact target
 * compile-reference set supplied by the caller, through System.Reflection.Metadata
 * and System.Reflection.PortableExecutable only. The logical identity is the
 * KotlinDeclarationIdentity carrier carried by the producer's method metadata
 * (format bir-msgpack/1, decoded by the shared step-06/07 decoder in
 * StdlibMetadata.kt); it is the producer-side identity verbatim, independent of
 * process-local metadata handles, and distinct from the physical CLR identity
 * (assembly/owner/decoded signature). No assembly is loaded or executed, no
 * producer source is consulted, and no declaration is guessed from a name/arity
 * or a runtime twin: a namespace/name matched member without a valid carrier, a
 * malformed carrier, an unsupported signature, or conflicting declarations for
 * the same logical signature are explicit resolution errors, never a fallback.
 * Ordinary CLR members keep the existing step-03 CLR import path and never gain
 * a fabricated Kolt identity here.
 */

package Kolt.Semantic

import System.Exception
import System.IO.File
import System.Reflection.Metadata.*
import System.Reflection.PortableExecutable.PEReader

class MetadataFunctionDeclaration(
    val assemblyName: String,
    val assemblyVersion: String,
    val sourcePath: String,
    val sourcePackage: String,
    val sourceName: String,
    val logicalName: String,
    val owner: String,
    val metadataName: String,
    val declarationId: String,
    val parameterNames: List<String>,
    val parameterTypes: List<LogicalType>,
    val returnType: LogicalType,
    val clrParameterTypes: List<String>,
    val clrReturnType: String,
    val clrSignature: String,
    val logicalSignature: String
)

class MetadataFunctionFamilyResolution(
    val candidates: List<MetadataFunctionDeclaration>,
    val error: String?
)

private class MetadataFunctionCandidate(
    val candidates: List<MetadataFunctionDeclaration>?,
    val error: String?
)

private fun sameMetadataFunctionDeclaration(
    left: MetadataFunctionDeclaration,
    right: MetadataFunctionDeclaration
): Boolean {
    if (left.assemblyName != right.assemblyName || left.assemblyVersion != right.assemblyVersion ||
        left.owner != right.owner || left.metadataName != right.metadataName ||
        left.declarationId != right.declarationId || left.logicalSignature != right.logicalSignature ||
        left.clrSignature != right.clrSignature) {
        return false
    }
    return true
}

private fun metadataSignatureKey(declaration: MetadataFunctionDeclaration): String {
    var key = ""
    var i = 0
    while (i < declaration.parameterTypes.size) {
        if (i > 0) {
            key = key + ","
        }
        key = key + declaration.parameterTypes[i].name
        i = i + 1
    }
    return key + "->" + declaration.returnType.name
}

private fun buildMetadataFunctionCandidates(
    reader: MetadataReader,
    typeDefinition: TypeDefinition,
    packageName: String,
    functionName: String,
    assemblyName: String,
    assemblyVersion: String,
    referencePath: String
): MetadataFunctionCandidate {
    val namespaceText = reader.GetString(typeDefinition.Namespace)
    val typeNameText = reader.GetString(typeDefinition.Name)
    val fullOwner = sanitizeMetadataName(joinMetadataName(namespaceText, typeNameText))
    val candidates = mutableListOf<MetadataFunctionDeclaration>()
    var matchedMethods = 0
    var unsupportedMethods = 0
    for (methodHandle in typeDefinition.GetMethods()) {
        val method = reader.GetMethodDefinition(methodHandle)
        val rawMethodName = reader.GetString(method.Name)
        if (rawMethodName != functionName) {
            continue
        }
        val attributes = method.Attributes.value__
        val access = attributes and 7
        val isPublic = access == 6
        val isStatic = (attributes and 16) != 0
        val isSpecial = ((attributes and 2048) != 0) || ((attributes and 4096) != 0)
        val genericParameterCount = method.GetGenericParameters().Count
        if (!isPublic || !isStatic || isSpecial || genericParameterCount != 0) {
            continue
        }
        matchedMethods = matchedMethods + 1
        val carrier = findDeclarationIdentityCarrier(reader, method.GetCustomAttributes())
        if (carrier.error != null) {
            return MetadataFunctionCandidate(
                null,
                "Kolt library function '" + sanitizeMetadataName(packageName + "." + functionName) +
                    "' declaration identity carrier is malformed in " + assemblyName + ": " + carrier.error
            )
        }
        if (!carrier.found || carrier.declarationId.length == 0) {
            return MetadataFunctionCandidate(
                null,
                "Kolt library function '" + sanitizeMetadataName(packageName + "." + functionName) +
                    "' has no KotlinDeclarationIdentity carrier in " + assemblyName +
                    " (missing identity fact; refusing to guess)"
            )
        }
        val decoded = decodeStdlibStaticFunctionSignature(reader, method)
        if (!decoded.supported) {
            unsupportedMethods = unsupportedMethods + 1
            continue
        }
        val safeMethodName = sanitizeMetadataName(rawMethodName)
        val safePackage = sanitizeMetadataName(packageName)
        val safeSourceName = safeMethodName
        val logicalName = if (safePackage.length == 0) safeSourceName else safePackage + "." + safeSourceName
        val parameterNames = stdlibParameterNames(reader, method, decoded.parameterBaseTypes.size)
        val parameterTypes = mutableListOf<LogicalType>()
        var parameterIndex = 0
        while (parameterIndex < decoded.parameterLogicalTypes.size) {
            var parameterType = decoded.parameterLogicalTypes[parameterIndex]
            if (parameterType.name == "Any" && stdlibParameterNullable(reader, method, parameterIndex)) {
                parameterType = logicalAnyType()
            }
            parameterTypes.add(parameterType)
            parameterIndex = parameterIndex + 1
        }
        var logicalSignature = logicalName + "("
        parameterIndex = 0
        while (parameterIndex < parameterTypes.size) {
            if (parameterIndex > 0) {
                logicalSignature = logicalSignature + ", "
            }
            var parameterName = "p" + parameterIndex.toString()
            if (parameterIndex < parameterNames.size) {
                parameterName = parameterNames[parameterIndex]
            }
            logicalSignature = logicalSignature + parameterName + ": " + parameterTypes[parameterIndex].name
            parameterIndex = parameterIndex + 1
        }
        logicalSignature = logicalSignature + "): " + decoded.returnType.name
        var clrSignature = safeMethodName + "("
        parameterIndex = 0
        while (parameterIndex < decoded.clrParameterTypes.size) {
            if (parameterIndex > 0) {
                clrSignature = clrSignature + ", "
            }
            clrSignature = clrSignature + decoded.clrParameterTypes[parameterIndex]
            parameterIndex = parameterIndex + 1
        }
        clrSignature = clrSignature + "): " + decoded.clrReturnType
        candidates.add(
            MetadataFunctionDeclaration(
                assemblyName,
                assemblyVersion,
                referencePath,
                safePackage,
                safeSourceName,
                logicalName,
                fullOwner,
                safeMethodName,
                carrier.declarationId,
                parameterNames,
                parameterTypes,
                decoded.returnType,
                decoded.clrParameterTypes,
                decoded.clrReturnType,
                clrSignature,
                logicalSignature
            )
        )
    }
    if (candidates.size == 0 && unsupportedMethods > 0) {
        return MetadataFunctionCandidate(
            null,
            "Kolt library function '" + sanitizeMetadataName(packageName + "." + functionName) +
                "' has no supported signature in " + assemblyName
        )
    }
    if (matchedMethods == 0) {
        return MetadataFunctionCandidate(null, null)
    }
    return MetadataFunctionCandidate(candidates, null)
}

private fun readMetadataFunctionCandidate(
    reader: MetadataReader,
    packageName: String,
    functionName: String,
    referencePath: String
): MetadataFunctionCandidate {
    val assemblyDefinition = reader.GetAssemblyDefinition()
    val assemblyName = sanitizeMetadataName(reader.GetString(assemblyDefinition.Name))
    val assemblyVersion = sanitizeMetadataName(assemblyDefinition.Version.toString())
    val merged = mutableListOf<MetadataFunctionDeclaration>()
    for (typeHandle in reader.TypeDefinitions) {
        val typeDefinition = reader.GetTypeDefinition(typeHandle)
        if (typeDefinition.IsNested) {
            continue
        }
        val visibility = typeDefinition.Attributes.value__ and 7
        if (visibility != 1) {
            continue
        }
        val namespaceText = reader.GetString(typeDefinition.Namespace)
        if (namespaceText != packageName) {
            continue
        }
        val candidate = buildMetadataFunctionCandidates(
            reader, typeDefinition, packageName, functionName, assemblyName, assemblyVersion, referencePath
        )
        if (candidate.error != null) {
            return candidate
        }
        val candidateList = candidate.candidates
        if (candidateList != null) {
            var candidateIndex = 0
            while (candidateIndex < candidateList.size) {
                var duplicate = false
                var existingIndex = 0
                while (existingIndex < merged.size) {
                    if (sameMetadataFunctionDeclaration(merged[existingIndex], candidateList[candidateIndex])) {
                        duplicate = true
                    }
                    existingIndex = existingIndex + 1
                }
                if (!duplicate) {
                    merged.add(candidateList[candidateIndex])
                }
                candidateIndex = candidateIndex + 1
            }
        }
    }
    return MetadataFunctionCandidate(merged, null)
}

fun resolveMetadataFunctionFamily(
    referencePaths: List<String>,
    packageName: String,
    functionName: String
): MetadataFunctionFamilyResolution {
    val selected = mutableListOf<MetadataFunctionDeclaration>()
    var conflict = ""
    var readErrorCount = 0
    var referenceIndex = 0
    while (referenceIndex < referencePaths.size) {
        val referencePath = referencePaths[referenceIndex]
        if (referencePath.length > 0) {
            try {
                val stream = File.OpenRead(referencePath)
                try {
                    val peReader = PEReader(stream)
                    try {
                        val reader = peReader.GetMetadataReader()
                        if (reader.IsAssembly) {
                            val candidate = readMetadataFunctionCandidate(
                                reader, packageName, functionName, referencePath
                            )
                            if (candidate.error != null) {
                                if (conflict.length == 0) {
                                    conflict = candidate.error
                                }
                            } else {
                                val declarations = candidate.candidates
                                if (declarations != null) {
                                    var copyIndex = 0
                                    while (copyIndex < declarations.size) {
                                        var duplicate = false
                                        var existingIndex = 0
                                        while (existingIndex < selected.size) {
                                            if (sameMetadataFunctionDeclaration(
                                                    selected[existingIndex], declarations[copyIndex]
                                                )
                                            ) {
                                                duplicate = true
                                            }
                                            existingIndex = existingIndex + 1
                                        }
                                        if (!duplicate) {
                                            selected.add(declarations[copyIndex])
                                        }
                                        copyIndex = copyIndex + 1
                                    }
                                }
                            }
                        }
                    } finally {
                        peReader.Dispose()
                    }
                } finally {
                    stream.Dispose()
                }
            } catch (exception: Exception) {
                readErrorCount = readErrorCount + 1
            }
        }
        referenceIndex = referenceIndex + 1
    }
    if (conflict.length > 0) {
        return MetadataFunctionFamilyResolution(emptyList(), conflict)
    }
    var i = 0
    while (i < selected.size) {
        var j = i + 1
        while (j < selected.size) {
            if (metadataSignatureKey(selected[i]) == metadataSignatureKey(selected[j]) &&
                !sameMetadataFunctionDeclaration(selected[i], selected[j])) {
                return MetadataFunctionFamilyResolution(
                    emptyList(),
                    "conflicting Kolt library function declarations for '" +
                        sanitizeMetadataName(packageName + "." + functionName) +
                        "': same logical signature (" + metadataSignatureKey(selected[i]) +
                        ") with different declaration identities or assemblies"
                )
            }
            j = j + 1
        }
        i = i + 1
    }
    return MetadataFunctionFamilyResolution(selected, null)
}
