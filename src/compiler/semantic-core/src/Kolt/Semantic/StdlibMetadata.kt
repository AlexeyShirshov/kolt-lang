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
