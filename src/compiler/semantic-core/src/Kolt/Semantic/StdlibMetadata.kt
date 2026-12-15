/*
 * Direct CLR metadata import for the bounded #61 step-06 IntArray slice.
 *
 * Resolves the exact kotlin.IntArray declaration facts used by the slice from the
 * explicitly supplied target compile references only, through System.Reflection.Metadata
 * and System.Reflection.PortableExecutable. The binding declarations come from the
 * Kolt.Private.Stdlib binding assembly selected by SDK/MSBuild: the type, the IntArray(Int)
 * constructor, the size property getter, and the indexed get/set members are matched by
 * decoded CLR metadata signatures and validated through their KotlinDeclarationIdentity
 * carriers (format bir-msgpack/1). No declaration is guessed from a source name/arity,
 * CLR layout or method body, and no assembly is loaded or executed. A missing, unreadable,
 * malformed, incomplete or conflicting declaration is an explicit resolution error reported
 * by the binder, never a fallback.
 */

package Kolt.Semantic

import System.Convert
import System.Exception
import System.IO.File
import System.Reflection.Metadata.*
import System.Reflection.Metadata.Ecma335.MetadataTokens
import System.Reflection.PortableExecutable.PEReader

class StdlibMemberDeclaration(
    val assemblyName: String,
    val assemblyVersion: String,
    val owner: String,
    val sourceName: String,
    val metadataName: String,
    val declarationId: String,
    val logicalSignature: String,
    val isConstructor: Boolean
)

class IntArrayDeclarations(
    val assemblyName: String,
    val assemblyVersion: String,
    val sourcePath: String,
    val owner: String,
    val typeDeclarationId: String,
    val constructorDecl: StdlibMemberDeclaration,
    val sizeGetterDecl: StdlibMemberDeclaration,
    val getDecl: StdlibMemberDeclaration,
    val setDecl: StdlibMemberDeclaration
)

class IntArrayResolution(
    val declarations: IntArrayDeclarations?,
    val error: String?
)

private class DecodedCarrier(
    val found: Boolean,
    val format: String,
    val declarationId: String,
    val error: String?
)

private class DecodedStdlibSignature(
    val supported: Boolean,
    val hasThis: Boolean,
    val parameterTypes: List<LogicalType>,
    val returnType: LogicalType
)

private class MemberMatch(
    val count: Int,
    val declarationId: String,
    val logicalSignature: String
)

private class IntArrayCandidate(
    val declarations: IntArrayDeclarations?,
    val error: String?
)

private fun joinMetadataName(namespaceText: String, nameText: String): String {
    if (namespaceText.length == 0) {
        return nameText
    }
    return namespaceText + "." + nameText
}

private fun hexLowerOfByte(value: Int): String {
    val digits = "0123456789abcdef"
    val high = (value shr 4) and 15
    val low = value and 15
    return digits.substring(high, high + 1) + digits.substring(low, low + 1)
}

private fun decodeDeclarationIdentityAttribute(reader: MetadataReader, attribute: CustomAttribute): DecodedCarrier {
    val blob = reader.GetBlobReader(attribute.Value)
    val prolog = Convert.ToInt32(blob.ReadUInt16())
    if (prolog != 1) {
        return DecodedCarrier(true, "", "", "malformed KotlinDeclarationIdentity attribute prolog")
    }
    val formatLength = blob.ReadCompressedInteger()
    if (formatLength < 0 || formatLength > blob.RemainingBytes) {
        return DecodedCarrier(true, "", "", "malformed KotlinDeclarationIdentity format length")
    }
    val format = blob.ReadUTF8(formatLength)
    if (format != "bir-msgpack/1") {
        return DecodedCarrier(true, format, "", "unsupported declaration identity format '" + sanitizeMetadataName(format) + "'")
    }
    val payloadLength = Convert.ToInt32(blob.ReadUInt32())
    if (payloadLength < 0 || payloadLength > blob.RemainingBytes) {
        return DecodedCarrier(true, format, "", "malformed KotlinDeclarationIdentity payload length")
    }
    val payloadStart = blob.Offset
    val mapMarker = Convert.ToInt32(blob.ReadByte())
    if (mapMarker < 0x80 || mapMarker > 0x8F) {
        return DecodedCarrier(true, format, "", "declaration identity payload is not a fixmap")
    }
    val mapCount = mapMarker and 0x0F
    if (mapCount < 1 || mapCount > 10) {
        return DecodedCarrier(true, format, "", "declaration identity payload has an invalid field count")
    }
    val keyMarker = Convert.ToInt32(blob.ReadByte())
    if (keyMarker != 0) {
        return DecodedCarrier(true, format, "", "declaration identity payload does not start with key 0")
    }
    val valueMarker = Convert.ToInt32(blob.ReadByte())
    var declarationId = ""
    if (valueMarker == 0xC4) {
        val length = Convert.ToInt32(blob.ReadByte())
        if (length != 32) {
            return DecodedCarrier(true, format, "", "declaration identity digest is not 32 bytes")
        }
        var hex = ""
        var i = 0
        while (i < 32) {
            val value = Convert.ToInt32(blob.ReadByte())
            hex = hex + hexLowerOfByte(value)
            i = i + 1
        }
        declarationId = "kolt-declaration-v1:" + hex
    } else {
        var textLength = -1
        if (valueMarker >= 0xA0 && valueMarker <= 0xBF) {
            textLength = valueMarker and 0x1F
        } else if (valueMarker == 0xD9) {
            textLength = Convert.ToInt32(blob.ReadByte())
        } else if (valueMarker == 0xDA) {
            val high = Convert.ToInt32(blob.ReadByte())
            val low = Convert.ToInt32(blob.ReadByte())
            textLength = (high shl 8) or low
        }
        if (textLength < 0 || textLength > blob.RemainingBytes) {
            return DecodedCarrier(true, format, "", "declaration identity text value is malformed")
        }
        declarationId = blob.ReadUTF8(textLength)
        if (declarationId.length == 0) {
            return DecodedCarrier(true, format, "", "declaration identity text value is empty")
        }
    }
    val consumedPayload = blob.Offset - payloadStart
    if (consumedPayload > payloadLength) {
        return DecodedCarrier(true, format, "", "declaration identity payload field exceeds payload length")
    }
    var skip = payloadLength - consumedPayload
    while (skip > 0) {
        blob.ReadByte()
        skip = skip - 1
    }
    val namedCount = Convert.ToInt32(blob.ReadUInt16())
    if (namedCount != 0 || blob.RemainingBytes != 0) {
        return DecodedCarrier(true, format, "", "malformed KotlinDeclarationIdentity attribute tail")
    }
    return DecodedCarrier(true, format, declarationId, null)
}

private fun attributeTypeName(reader: MetadataReader, attribute: CustomAttribute): String {
    val constructor = attribute.Constructor
    val row = MetadataTokens.GetRowNumber(constructor)
    if (constructor.Kind == HandleKind.MemberReference) {
        val memberReference = reader.GetMemberReference(MetadataTokens.MemberReferenceHandle(row))
        val parent = memberReference.Parent
        val parentRow = MetadataTokens.GetRowNumber(parent)
        if (parent.Kind == HandleKind.TypeReference) {
            val typeReference = reader.GetTypeReference(MetadataTokens.TypeReferenceHandle(parentRow))
            return joinMetadataName(reader.GetString(typeReference.Namespace), reader.GetString(typeReference.Name))
        }
        if (parent.Kind == HandleKind.TypeDefinition) {
            val typeDefinition = reader.GetTypeDefinition(MetadataTokens.TypeDefinitionHandle(parentRow))
            return joinMetadataName(reader.GetString(typeDefinition.Namespace), reader.GetString(typeDefinition.Name))
        }
        return ""
    }
    if (constructor.Kind == HandleKind.MethodDefinition) {
        val methodDefinition = reader.GetMethodDefinition(MetadataTokens.MethodDefinitionHandle(row))
        val declaring = methodDefinition.GetDeclaringType()
        val typeDefinition = reader.GetTypeDefinition(declaring)
        return joinMetadataName(reader.GetString(typeDefinition.Namespace), reader.GetString(typeDefinition.Name))
    }
    return ""
}

private fun findDeclarationIdentityCarrier(
    reader: MetadataReader,
    attributes: CustomAttributeHandleCollection
): DecodedCarrier {
    for (attributeHandle in attributes) {
        val attribute = reader.GetCustomAttribute(attributeHandle)
        val typeName = attributeTypeName(reader, attribute)
        if (typeName == "Kolt.Runtime.CompilerServices.KotlinDeclarationIdentityAttribute") {
            return decodeDeclarationIdentityAttribute(reader, attribute)
        }
    }
    return DecodedCarrier(false, "", "", null)
}

private fun decodeInstanceMethodSignature(reader: MetadataReader, method: MethodDefinition): DecodedStdlibSignature {
    val blob = reader.GetBlobReader(method.Signature)
    val header = blob.ReadSignatureHeader()
    val rawHeader = header.RawValue.toInt()
    val callingConvention = rawHeader and 15
    val hasThis = header.IsInstance
    if (callingConvention != 0 || !hasThis || header.HasExplicitThis || header.IsGeneric) {
        return DecodedStdlibSignature(false, hasThis, emptyList(), logicalUnitType())
    }
    val parameterCount = blob.ReadCompressedInteger()
    if (parameterCount < 0 || parameterCount > 16) {
        return DecodedStdlibSignature(false, hasThis, emptyList(), logicalUnitType())
    }
    val parameterTypes = mutableListOf<LogicalType>()
    var returnType = logicalUnitType()
    var supported = true
    var index = 0
    while (index <= parameterCount) {
        val code = blob.ReadSignatureTypeCode()
        var decodedLogical = logicalUnitType()
        if (code == SignatureTypeCode.Void) {
            decodedLogical = logicalUnitType()
        } else if (code == SignatureTypeCode.Boolean) {
            decodedLogical = logicalBooleanType()
        } else if (code == SignatureTypeCode.Int32) {
            decodedLogical = logicalIntType()
        } else if (code == SignatureTypeCode.TypeHandle) {
            val handle = blob.ReadTypeHandle()
            val kind = handle.Kind
            val row = MetadataTokens.GetRowNumber(handle)
            var typeName = ""
            if (kind == HandleKind.TypeDefinition) {
                val typeDefinition = reader.GetTypeDefinition(MetadataTokens.TypeDefinitionHandle(row))
                typeName = joinMetadataName(reader.GetString(typeDefinition.Namespace), reader.GetString(typeDefinition.Name))
            } else if (kind == HandleKind.TypeReference) {
                val typeReference = reader.GetTypeReference(MetadataTokens.TypeReferenceHandle(row))
                typeName = joinMetadataName(reader.GetString(typeReference.Namespace), reader.GetString(typeReference.Name))
            }
            if (typeName == "kotlin.Int" || typeName == "System.Int32") {
                decodedLogical = logicalIntType()
            } else if (typeName == "kotlin.Boolean" || typeName == "System.Boolean") {
                decodedLogical = logicalBooleanType()
            } else if (typeName == "kotlin.Unit" || typeName == "System.Void") {
                decodedLogical = logicalUnitType()
            } else {
                supported = false
            }
        } else {
            supported = false
        }
        if (index == 0) {
            returnType = decodedLogical
        } else {
            parameterTypes.add(decodedLogical)
        }
        index = index + 1
    }
    if (!supported || blob.RemainingBytes != 0) {
        return DecodedStdlibSignature(false, hasThis, emptyList(), logicalUnitType())
    }
    return DecodedStdlibSignature(true, hasThis, parameterTypes, returnType)
}

private fun signatureMatches(
    decoded: DecodedStdlibSignature,
    parameterNames: List<String>,
    returnName: String
): Boolean {
    if (!decoded.supported || !decoded.hasThis) {
        return false
    }
    if (decoded.parameterTypes.size != parameterNames.size) {
        return false
    }
    var i = 0
    while (i < parameterNames.size) {
        if (decoded.parameterTypes[i].name != parameterNames[i]) {
            return false
        }
        i = i + 1
    }
    return decoded.returnType.name == returnName
}

private fun decodeMethodName(reader: MetadataReader, method: MethodDefinition): String {
    return reader.GetString(method.Name)
}

private fun isPublicInstance(method: MethodDefinition): Boolean {
    val attributes = method.Attributes.value__
    val access = attributes and 7
    val isStatic = (attributes and 16) != 0
    val genericParameterCount = method.GetGenericParameters().Count
    return access == 6 && !isStatic && genericParameterCount == 0
}

private fun findMember(
    reader: MetadataReader,
    typeDefinition: TypeDefinition,
    metadataName: String,
    parameterNames: List<String>,
    returnName: String,
    logicalSignature: String
): MemberMatch {
    var count = 0
    var matchedId = ""
    for (methodHandle in typeDefinition.GetMethods()) {
        val methodDefinition = reader.GetMethodDefinition(methodHandle)
        if (decodeMethodName(reader, methodDefinition) != metadataName) {
            continue
        }
        if (!isPublicInstance(methodDefinition)) {
            continue
        }
        val decoded = decodeInstanceMethodSignature(reader, methodDefinition)
        if (!signatureMatches(decoded, parameterNames, returnName)) {
            continue
        }
        val carrier = findDeclarationIdentityCarrier(reader, methodDefinition.GetCustomAttributes())
        if (!carrier.found || carrier.error != null || carrier.declarationId.length == 0) {
            return MemberMatch(-1, "", logicalSignature)
        }
        count = count + 1
        matchedId = carrier.declarationId
    }
    return MemberMatch(count, matchedId, logicalSignature)
}

private fun sameDeclarations(left: IntArrayDeclarations, right: IntArrayDeclarations): Boolean {
    return left.assemblyName == right.assemblyName &&
        left.assemblyVersion == right.assemblyVersion &&
        left.owner == right.owner &&
        left.typeDeclarationId == right.typeDeclarationId &&
        left.constructorDecl.declarationId == right.constructorDecl.declarationId &&
        left.sizeGetterDecl.declarationId == right.sizeGetterDecl.declarationId &&
        left.getDecl.declarationId == right.getDecl.declarationId &&
        left.setDecl.declarationId == right.setDecl.declarationId
}

private fun buildIntArrayDeclarations(
    reader: MetadataReader,
    typeDefinition: TypeDefinition,
    assemblyName: String,
    assemblyVersion: String,
    referencePath: String
): IntArrayCandidate {
    val typeVisibility = typeDefinition.Attributes.value__ and 7
    if (typeVisibility != 1) {
        return IntArrayCandidate(null, "kotlin.IntArray type is not public in Kolt.Private.Stdlib")
    }
    val typeCarrier = findDeclarationIdentityCarrier(reader, typeDefinition.GetCustomAttributes())
    if (typeCarrier.error != null) {
        return IntArrayCandidate(null, "kotlin.IntArray type carrier is malformed: " + typeCarrier.error)
    }
    if (!typeCarrier.found || typeCarrier.declarationId.length == 0) {
        return IntArrayCandidate(null, "kotlin.IntArray type has no KotlinDeclarationIdentity carrier in Kolt.Private.Stdlib")
    }
    val owner = "kotlin.IntArray"

    val noParameters = emptyList<String>()
    val sizeParameters = mutableListOf<String>()
    sizeParameters.add("Int")
    val setParameters = mutableListOf<String>()
    setParameters.add("Int")
    setParameters.add("Int")

    val constructorMatch = findMember(reader, typeDefinition, ".ctor", sizeParameters, "Unit", "IntArray(Int)")
    if (constructorMatch.count == -1) {
        return IntArrayCandidate(null, "kotlin.IntArray constructor carrier is malformed")
    }
    if (constructorMatch.count != 1) {
        return IntArrayCandidate(null, "kotlin.IntArray(Int) constructor was not uniquely resolved in Kolt.Private.Stdlib")
    }
    val getMatch = findMember(reader, typeDefinition, "get", sizeParameters, "Int", "get(Int): Int")
    if (getMatch.count == -1) {
        return IntArrayCandidate(null, "kotlin.IntArray.get carrier is malformed")
    }
    if (getMatch.count != 1) {
        return IntArrayCandidate(null, "kotlin.IntArray.get(Int) member was not uniquely resolved in Kolt.Private.Stdlib")
    }
    val setMatch = findMember(reader, typeDefinition, "set", setParameters, "Unit", "set(Int, Int): Unit")
    if (setMatch.count == -1) {
        return IntArrayCandidate(null, "kotlin.IntArray.set carrier is malformed")
    }
    if (setMatch.count != 1) {
        return IntArrayCandidate(null, "kotlin.IntArray.set(Int, Int) member was not uniquely resolved in Kolt.Private.Stdlib")
    }
    val sizeGetterMatch = findMember(reader, typeDefinition, "get_size", noParameters, "Int", "size: Int")
    if (sizeGetterMatch.count == -1) {
        return IntArrayCandidate(null, "kotlin.IntArray size getter carrier is malformed")
    }
    if (sizeGetterMatch.count != 1) {
        return IntArrayCandidate(null, "kotlin.IntArray size getter was not uniquely resolved in Kolt.Private.Stdlib")
    }

    var propertyMatched = false
    for (propertyHandle in typeDefinition.GetProperties()) {
        val propertyDefinition = reader.GetPropertyDefinition(propertyHandle)
        if (reader.GetString(propertyDefinition.Name) != "size") {
            continue
        }
        val accessors = propertyDefinition.GetAccessors()
        if (accessors.Getter.IsNil || !accessors.Setter.IsNil) {
            continue
        }
        val getterDefinition = reader.GetMethodDefinition(accessors.Getter)
        if (decodeMethodName(reader, getterDefinition) == "get_size") {
            propertyMatched = true
        }
    }
    if (!propertyMatched) {
        return IntArrayCandidate(null, "kotlin.IntArray size property/getter association was not resolved in Kolt.Private.Stdlib")
    }

    val constructorDecl = StdlibMemberDeclaration(
        assemblyName, assemblyVersion, owner, "IntArray", ".ctor",
        constructorMatch.declarationId, constructorMatch.logicalSignature, true
    )
    val sizeGetterDecl = StdlibMemberDeclaration(
        assemblyName, assemblyVersion, owner, "size", "get_size",
        sizeGetterMatch.declarationId, sizeGetterMatch.logicalSignature, false
    )
    val getDecl = StdlibMemberDeclaration(
        assemblyName, assemblyVersion, owner, "get", "get",
        getMatch.declarationId, getMatch.logicalSignature, false
    )
    val setDecl = StdlibMemberDeclaration(
        assemblyName, assemblyVersion, owner, "set", "set",
        setMatch.declarationId, setMatch.logicalSignature, false
    )
    val declarations = IntArrayDeclarations(
        assemblyName, assemblyVersion, referencePath, owner,
        typeCarrier.declarationId, constructorDecl, sizeGetterDecl, getDecl, setDecl
    )
    return IntArrayCandidate(declarations, null)
}

private fun readIntArrayCandidate(reader: MetadataReader, referencePath: String): IntArrayCandidate {
    val assemblyDefinition = reader.GetAssemblyDefinition()
    val assemblyName = sanitizeMetadataName(reader.GetString(assemblyDefinition.Name))
    val assemblyVersion = sanitizeMetadataName(assemblyDefinition.Version.toString())
    var typeCount = 0
    var result = IntArrayCandidate(null, null)
    for (typeHandle in reader.TypeDefinitions) {
        val typeDefinition = reader.GetTypeDefinition(typeHandle)
        if (typeDefinition.IsNested) {
            continue
        }
        val namespaceText = reader.GetString(typeDefinition.Namespace)
        val nameText = reader.GetString(typeDefinition.Name)
        if (namespaceText == "kotlin" && nameText == "IntArray") {
            typeCount = typeCount + 1
            if (typeCount > 1) {
                return IntArrayCandidate(null, "ambiguous kotlin.IntArray type definitions in Kolt.Private.Stdlib")
            }
            result = buildIntArrayDeclarations(reader, typeDefinition, assemblyName, assemblyVersion, referencePath)
        }
    }
    if (typeCount == 0) {
        return IntArrayCandidate(null, "kotlin.IntArray type was not found in Kolt.Private.Stdlib")
    }
    return result
}

fun resolveIntArrayDeclarations(referencePaths: List<String>): IntArrayResolution {
    var selected: IntArrayDeclarations? = null
    var candidateConflict = ""
    var bindingAssemblySeen = false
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
                            val assemblyDefinition = reader.GetAssemblyDefinition()
                            val rawAssemblyName = reader.GetString(assemblyDefinition.Name)
                            if (rawAssemblyName == "Kolt.Private.Stdlib") {
                                bindingAssemblySeen = true
                                val candidate = readIntArrayCandidate(reader, referencePath)
                                if (candidate.error != null) {
                                    if (candidateConflict.length == 0) {
                                        candidateConflict = candidate.error
                                    }
                                } else {
                                    val declarations = candidate.declarations
                                    if (declarations != null) {
                                        val previous = selected
                                        if (previous == null) {
                                            selected = declarations
                                        } else if (!sameDeclarations(previous, declarations)) {
                                            candidateConflict = "conflicting kotlin.IntArray declarations in Kolt.Private.Stdlib references"
                                        }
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
    if (candidateConflict.length > 0) {
        return IntArrayResolution(null, "kotlin.IntArray declaration resolution failed: " + candidateConflict)
    }
    val declarations = selected
    if (declarations == null) {
        if (!bindingAssemblySeen) {
            if (readErrorCount > 0) {
                return IntArrayResolution(
                    null,
                    "kotlin.IntArray declaration was not found in Kolt.Private.Stdlib within target compile references (unreadable references: " +
                        readErrorCount.toString() + ")"
                )
            }
            return IntArrayResolution(
                null,
                "kotlin.IntArray declaration was not found in Kolt.Private.Stdlib within target compile references"
            )
        }
        return IntArrayResolution(
            null,
            "kotlin.IntArray declaration was not completed by Kolt.Private.Stdlib within target compile references"
        )
    }
    return IntArrayResolution(declarations, null)
}

/*
 * Step-07 extension: direct metadata resolution of selected top-level stdlib functions
 * (e.g. kotlin.io.println) from the matching Kolt.Private.Stdlib binding assembly in the
 * exact target compile-reference set. The logical package is the binding facade namespace;
 * the logical function name is the metadata method name; the decoded static CLR signature
 * and the KotlinDeclarationIdentity carrier are validated directly. Runtime stdlib twins
 * and runtime-only assemblies are never consulted, and no declaration is guessed by name
 * or arity alone. Missing, malformed, unsupported or conflicting declarations are explicit
 * resolution errors, never a fallback.
 */

class StdlibFunctionDeclaration(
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

class StdlibFunctionFamilyResolution(
    val candidates: List<StdlibFunctionDeclaration>,
    val error: String?,
    val bindingAssemblySeen: Boolean
)

private class DecodedStdlibStaticSignature(
    val supported: Boolean,
    val parameterBaseTypes: List<String>,
    val parameterLogicalTypes: List<LogicalType>,
    val returnType: LogicalType,
    val clrParameterTypes: List<String>,
    val clrReturnType: String
)

private fun decodeStdlibStaticFunctionSignature(
    reader: MetadataReader,
    method: MethodDefinition
): DecodedStdlibStaticSignature {
    val blob = reader.GetBlobReader(method.Signature)
    val header = blob.ReadSignatureHeader()
    val rawHeader = header.RawValue.toInt()
    val callingConvention = rawHeader and 15
    if (callingConvention != 0 || header.IsInstance || header.IsGeneric || header.HasExplicitThis) {
        return DecodedStdlibStaticSignature(
            false, emptyList(), emptyList(), logicalUnitType(), emptyList(), "<unsupported>"
        )
    }
    val parameterCount = blob.ReadCompressedInteger()
    if (parameterCount < 0 || parameterCount > 16) {
        return DecodedStdlibStaticSignature(
            false, emptyList(), emptyList(), logicalUnitType(), emptyList(), "<unsupported>"
        )
    }
    val parameterBaseTypes = mutableListOf<String>()
    val parameterLogicalTypes = mutableListOf<LogicalType>()
    val clrParameterTypes = mutableListOf<String>()
    var returnType = logicalUnitType()
    var clrReturnType = "<unsupported>"
    var supported = true
    var index = 0
    while (index <= parameterCount) {
        val code = blob.ReadSignatureTypeCode()
        var baseName = ""
        var logical = logicalUnitType()
        var clrName = "<unsupported>"
        var typeSupported = true
        if (code == SignatureTypeCode.Void) {
            baseName = "Unit"
            logical = logicalUnitType()
            clrName = "System.Void"
        } else if (code == SignatureTypeCode.Int32) {
            baseName = "Int"
            logical = logicalIntType()
            clrName = "System.Int32"
        } else if (code == SignatureTypeCode.Boolean) {
            baseName = "Boolean"
            logical = logicalBooleanType()
            clrName = "System.Boolean"
        } else if (code == SignatureTypeCode.Object) {
            baseName = "Any"
            logical = LogicalType("Any")
            clrName = "System.Object"
        } else if (code == SignatureTypeCode.TypeHandle) {
            val handle = blob.ReadTypeHandle()
            val kind = handle.Kind
            val row = MetadataTokens.GetRowNumber(handle)
            var typeName = ""
            if (kind == HandleKind.TypeDefinition) {
                val typeDefinition = reader.GetTypeDefinition(MetadataTokens.TypeDefinitionHandle(row))
                typeName = joinMetadataName(reader.GetString(typeDefinition.Namespace), reader.GetString(typeDefinition.Name))
            } else if (kind == HandleKind.TypeReference) {
                val typeReference = reader.GetTypeReference(MetadataTokens.TypeReferenceHandle(row))
                typeName = joinMetadataName(reader.GetString(typeReference.Namespace), reader.GetString(typeReference.Name))
            }
            clrName = typeName
            if (typeName == "kotlin.Int" || typeName == "System.Int32") {
                baseName = "Int"
                logical = logicalIntType()
            } else if (typeName == "kotlin.Boolean" || typeName == "System.Boolean") {
                baseName = "Boolean"
                logical = logicalBooleanType()
            } else if (typeName == "kotlin.Unit" || typeName == "System.Void") {
                baseName = "Unit"
                logical = logicalUnitType()
            } else if (typeName == "kotlin.Any" || typeName == "System.Object") {
                baseName = "Any"
                logical = LogicalType("Any")
            } else {
                typeSupported = false
                baseName = "Unsupported"
                logical = logicalUnitType()
                clrName = typeName
            }
        } else {
            typeSupported = false
            baseName = "Unsupported"
            logical = logicalUnitType()
            clrName = "<" + code.toString() + ">"
        }
        if (!typeSupported) {
            supported = false
        }
        if (index == 0) {
            if (code == SignatureTypeCode.Void || baseName == "Unit") {
                returnType = logicalUnitType()
            } else {
                returnType = logical
            }
            clrReturnType = clrName
        } else {
            parameterBaseTypes.add(baseName)
            parameterLogicalTypes.add(logical)
            clrParameterTypes.add(clrName)
        }
        index = index + 1
    }
    if (!supported || blob.RemainingBytes != 0) {
        return DecodedStdlibStaticSignature(
            false, emptyList(), emptyList(), logicalUnitType(), emptyList(), "<unsupported>"
        )
    }
    return DecodedStdlibStaticSignature(
        true, parameterBaseTypes, parameterLogicalTypes, returnType, clrParameterTypes, clrReturnType
    )
}

private fun stdlibParameterNames(reader: MetadataReader, method: MethodDefinition, count: Int): List<String> {
    val names = mutableListOf<String>()
    var index = 0
    while (index < count) {
        var name = ""
        for (parameterHandle in method.GetParameters()) {
            val parameter = reader.GetParameter(parameterHandle)
            if (parameter.SequenceNumber == index + 1) {
                name = reader.GetString(parameter.Name)
            }
        }
        if (name.length == 0) {
            name = "p" + index.toString()
        }
        names.add(sanitizeMetadataName(name))
        index = index + 1
    }
    return names
}

private fun stdlibParameterNullable(reader: MetadataReader, method: MethodDefinition, index: Int): Boolean {
    for (parameterHandle in method.GetParameters()) {
        val parameter = reader.GetParameter(parameterHandle)
        if (parameter.SequenceNumber != index + 1) {
            continue
        }
        for (attributeHandle in parameter.GetCustomAttributes()) {
            val attribute = reader.GetCustomAttribute(attributeHandle)
            if (attributeTypeName(reader, attribute) == "System.Runtime.CompilerServices.NullableAttribute") {
                return true
            }
        }
    }
    return false
}

private fun sameStdlibFunctionDeclaration(left: StdlibFunctionDeclaration, right: StdlibFunctionDeclaration): Boolean {
    if (left.assemblyName != right.assemblyName || left.assemblyVersion != right.assemblyVersion ||
        left.owner != right.owner || left.metadataName != right.metadataName ||
        left.declarationId != right.declarationId || left.logicalSignature != right.logicalSignature ||
        left.clrSignature != right.clrSignature) {
        return false
    }
    return true
}

private fun addStdlibCandidate(
    target: MutableList<StdlibFunctionDeclaration>,
    candidate: StdlibFunctionDeclaration
) {
    var i = 0
    while (i < target.size) {
        if (sameStdlibFunctionDeclaration(target[i], candidate)) {
            return
        }
        i = i + 1
    }
    target.add(candidate)
}

private class StdlibFunctionCandidate(
    val candidates: List<StdlibFunctionDeclaration>?,
    val error: String?
)

private fun buildStdlibFunctionCandidates(
    reader: MetadataReader,
    typeDefinition: TypeDefinition,
    packageName: String,
    functionName: String,
    assemblyName: String,
    assemblyVersion: String,
    referencePath: String
): StdlibFunctionCandidate {
    val namespaceText = reader.GetString(typeDefinition.Namespace)
    val typeNameText = reader.GetString(typeDefinition.Name)
    val fullOwner = sanitizeMetadataName(joinMetadataName(namespaceText, typeNameText))
    val candidates = mutableListOf<StdlibFunctionDeclaration>()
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
            return StdlibFunctionCandidate(
                null,
                "standard-library function '" + sanitizeMetadataName(packageName + "." + functionName) +
                    "' carrier is malformed: " + carrier.error
            )
        }
        if (!carrier.found || carrier.declarationId.length == 0) {
            return StdlibFunctionCandidate(
                null,
                "standard-library function '" + sanitizeMetadataName(packageName + "." + functionName) +
                    "' has no KotlinDeclarationIdentity carrier in Kolt.Private.Stdlib"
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
            StdlibFunctionDeclaration(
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
        return StdlibFunctionCandidate(
            null,
            "standard-library function '" + sanitizeMetadataName(packageName + "." + functionName) +
                "' has no supported signature in Kolt.Private.Stdlib"
        )
    }
    if (matchedMethods == 0) {
        return StdlibFunctionCandidate(null, null)
    }
    return StdlibFunctionCandidate(candidates, null)
}

private fun readStdlibFunctionCandidate(
    reader: MetadataReader,
    packageName: String,
    functionName: String,
    referencePath: String
): StdlibFunctionCandidate {
    val assemblyDefinition = reader.GetAssemblyDefinition()
    val assemblyName = sanitizeMetadataName(reader.GetString(assemblyDefinition.Name))
    val assemblyVersion = sanitizeMetadataName(assemblyDefinition.Version.toString())
    val merged = mutableListOf<StdlibFunctionDeclaration>()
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
        val candidate = buildStdlibFunctionCandidates(
            reader, typeDefinition, packageName, functionName, assemblyName, assemblyVersion, referencePath
        )
        if (candidate.error != null) {
            return candidate
        }
        val candidateList = candidate.candidates
        if (candidateList != null) {
            var candidateIndex = 0
            while (candidateIndex < candidateList.size) {
                addStdlibCandidate(merged, candidateList[candidateIndex])
                candidateIndex = candidateIndex + 1
            }
        }
    }
    return StdlibFunctionCandidate(merged, null)
}

fun resolveStdlibFunctionFamily(
    referencePaths: List<String>,
    packageName: String,
    functionName: String
): StdlibFunctionFamilyResolution {
    val selected = mutableListOf<StdlibFunctionDeclaration>()
    var selectedLoaded = false
    var conflict = ""
    var bindingAssemblySeen = false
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
                            val assemblyDefinition = reader.GetAssemblyDefinition()
                            val rawAssemblyName = reader.GetString(assemblyDefinition.Name)
                            if (rawAssemblyName == "Kolt.Private.Stdlib") {
                                bindingAssemblySeen = true
                                val candidate = readStdlibFunctionCandidate(
                                    reader, packageName, functionName, referencePath
                                )
                                if (candidate.error != null) {
                                    if (conflict.length == 0) {
                                        conflict = candidate.error
                                    }
                                } else {
                                    val declarations = candidate.candidates
                                    if (declarations != null) {
                                        if (declarations.size > 0) {
                                            if (!selectedLoaded) {
                                                var copyIndex = 0
                                                while (copyIndex < declarations.size) {
                                                    selected.add(declarations[copyIndex])
                                                    copyIndex = copyIndex + 1
                                                }
                                                selectedLoaded = true
                                            } else {
                                                var checkIndex = 0
                                                while (checkIndex < declarations.size) {
                                                    var found = false
                                                    var existingIndex = 0
                                                    while (existingIndex < selected.size) {
                                                        if (sameStdlibFunctionDeclaration(
                                                                selected[existingIndex], declarations[checkIndex]
                                                            )
                                                        ) {
                                                            found = true
                                                        }
                                                        existingIndex = existingIndex + 1
                                                    }
                                                    if (!found) {
                                                        conflict = "conflicting standard-library function declarations in Kolt.Private.Stdlib references"
                                                    }
                                                    checkIndex = checkIndex + 1
                                                }
                                            }
                                        }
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
        return StdlibFunctionFamilyResolution(
            emptyList(),
            "standard-library function declaration resolution failed: " + conflict,
            bindingAssemblySeen
        )
    }
    if (!bindingAssemblySeen) {
        if (readErrorCount > 0) {
            return StdlibFunctionFamilyResolution(
                emptyList(),
                "Kolt.Private.Stdlib was not found in target compile references (unreadable references: " +
                    readErrorCount.toString() + ")",
                bindingAssemblySeen
            )
        }
        return StdlibFunctionFamilyResolution(
            emptyList(),
            "Kolt.Private.Stdlib was not found in target compile references",
            bindingAssemblySeen
        )
    }
    return StdlibFunctionFamilyResolution(selected, null, bindingAssemblySeen)
}
