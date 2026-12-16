/*
 * Direct in-process CIL/PE emitter for the issue-93 Step S3 experiment.
 *
 * Mechanical emission of a DirectLoweredProgram into one new .NET PE assembly containing
 * the lowered facade types and method bodies. It maps each lowered instruction to one CIL
 * operation and writes metadata/IL/PE through the standard System.Reflection.Metadata and
 * PortableExecutable builders against the exact target System.Runtime reference selected
 * from the caller-supplied compile references. It does not build or serialize BIR/CIR,
 * invoke BirAdapter/bir2cir/ilemit or any legacy executable, read cached artifacts or infer
 * sematics: those facts were resolved by the bound model and the lowering slice.
 */

package Kolt.Experimental

import System.Convert
import System.Environment
import System.Exception
import System.Guid
import System.IO.File
import System.Reflection.AssemblyFlags
import System.Reflection.AssemblyHashAlgorithm
import System.Reflection.MethodAttributes
import System.Reflection.MethodImplAttributes
import System.Reflection.ParameterAttributes
import System.Reflection.TypeAttributes
import System.Reflection.Metadata.*
import System.Reflection.Metadata.BlobBuilder
import System.Reflection.Metadata.Ecma335.ControlFlowBuilder
import System.Reflection.Metadata.Ecma335.InstructionEncoder
import System.Reflection.Metadata.Ecma335.LabelHandle
import System.Reflection.Metadata.Ecma335.MetadataBuilder
import System.Reflection.Metadata.Ecma335.MetadataRootBuilder
import System.Reflection.Metadata.Ecma335.MetadataTokens
import System.Reflection.Metadata.Ecma335.MethodBodyAttributes
import System.Reflection.Metadata.Ecma335.MethodBodyStreamEncoder
import System.Reflection.Metadata.ILOpCode
import System.Reflection.PortableExecutable.CorFlags
import System.Reflection.PortableExecutable.ManagedPEBuilder
import System.Reflection.PortableExecutable.PEHeaderBuilder
import System.Reflection.PortableExecutable.PEReader
import System.Runtime.CompilerServices.RuntimeHelpers
import System.Version
import System.Text.Encoding

class DirectPeOutcome(
    val succeeded: Boolean,
    val errorCount: Int
)

private fun directPeBaseName(path: String): String {
    var slash = -1
    var i = 0
    while (i < path.length) {
        val ch = path.substring(i, i + 1)
        if (ch == "/" || ch == "\\") {
            slash = i
        }
        i = i + 1
    }
    var name = path
    if (slash >= 0 && slash + 1 < path.length) {
        name = path.substring(slash + 1, path.length)
    }
    return name
}

private fun directAssemblyNameFromOutputPath(path: String): String {
    val base = directPeBaseName(path)
    var dot = -1
    var i = 0
    while (i < base.length) {
        if (base.substring(i, i + 1) == ".") {
            dot = i
        }
        i = i + 1
    }
    var name = base
    if (dot > 0) {
        name = base.substring(0, dot)
    }
    if (name.length == 0) {
        return "KoltDirectAssembly"
    }
    return name
}

private fun directSystemRuntimeVersion(referencePaths: List<String>): Version? {
    var runtimePath: String? = null
    var i = 0
    while (i < referencePaths.size) {
        if (directPeBaseName(referencePaths[i]) == "System.Runtime.dll") {
            runtimePath = referencePaths[i]
        }
        i = i + 1
    }
    val path = runtimePath
    if (path == null) {
        return null
    }
    var version: Version? = null
    try {
        val stream = File.OpenRead(path)
        try {
            val peReader = PEReader(stream)
            try {
                val reader = peReader.GetMetadataReader()
                version = reader.GetAssemblyDefinition().Version
            } finally {
                peReader.Dispose()
            }
        } finally {
            stream.Dispose()
        }
    } catch (exception: Exception) {
        return null
    }
    return version
}

private fun directSignatureTypeCode(typeName: String): Int {
    if (typeName == "Int") {
        return 8
    }
    if (typeName == "Boolean") {
        return 2
    }
    if (typeName == "IntArray") {
        return 0x1d
    }
    return 1
}

private fun directEmitLoweredProgram(
    program: DirectLoweredProgram,
    referencePaths: List<String>,
    outputPath: String,
    state: DirectBuildState,
    processId: Int
): Boolean {
    val runtimeVersion = directSystemRuntimeVersion(referencePaths)
    if (runtimeVersion == null) {
        return directIncomplete(
            state,
            "runtime_reference",
            "System.Runtime.dll was not found in the exact target compile references for direct PE metadata"
        )
    }
    try {
        val metadataBuilder = MetadataBuilder(0, 0, 0, 0)
        val emptyString = MetadataTokens.StringHandle(0)
        val emptyBlob = MetadataTokens.BlobHandle(0)
        val emptyGuid = MetadataTokens.GuidHandle(0)
        val emptyEntity = MetadataTokens.EntityHandle(0)
        val mvid = Guid.NewGuid()
        metadataBuilder.AddModule(
            0,
            metadataBuilder.GetOrAddString(program.assemblyName),
            metadataBuilder.GetOrAddGuid(mvid),
            emptyGuid,
            emptyGuid
        )
        val assemblyFlagsZero = AssemblyFlags.PublicKey xor AssemblyFlags.PublicKey
        // Keep the target System.Runtime AssemblyRef identity exact. In
        // particular, bir2cir trusts the assembly provenance marker only when
        // the framework facade has its expected strong-name public-key token.
        val systemRuntimePublicKeyToken = BlobBuilder(8)
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0xb0))
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0x3f))
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0x5f))
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0x7f))
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0x11))
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0xd5))
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0x0a))
        systemRuntimePublicKeyToken.WriteByte(Convert.ToByte(0x3a))
        metadataBuilder.AddAssembly(
            metadataBuilder.GetOrAddString(program.assemblyName),
            System.Version(0, 0, 0, 0),
            emptyString,
            emptyBlob,
            assemblyFlagsZero,
            AssemblyHashAlgorithm.None
        )
        metadataBuilder.AddAssemblyReference(
            metadataBuilder.GetOrAddString("System.Runtime"),
            runtimeVersion,
            emptyString,
            metadataBuilder.GetOrAddBlob(systemRuntimePublicKeyToken),
            assemblyFlagsZero,
            emptyBlob
        )
        val runtimeAssemblyRefEntity = MetadataTokens.EntityHandle(0x23000001)
        metadataBuilder.AddTypeReference(
            runtimeAssemblyRefEntity,
            metadataBuilder.GetOrAddString("System"),
            metadataBuilder.GetOrAddString("Object")
        )
        val objectTypeEntity = MetadataTokens.EntityHandle(0x01000001)
        val attributeTypeRef = metadataBuilder.AddTypeReference(
            runtimeAssemblyRefEntity,
            metadataBuilder.GetOrAddString("System"),
            metadataBuilder.GetOrAddString("Attribute")
        )
        val attributeTypeEntity = MetadataTokens.EntityHandle(0x01000002)
        val int32TypeRef = metadataBuilder.AddTypeReference(
            runtimeAssemblyRefEntity,
            metadataBuilder.GetOrAddString("System"),
            metadataBuilder.GetOrAddString("Int32")
        )
        val int32TypeEntity = MetadataTokens.EntityHandle(0x01000003)
        metadataBuilder.AddTypeReference(
            runtimeAssemblyRefEntity,
            metadataBuilder.GetOrAddString("System.Reflection"),
            metadataBuilder.GetOrAddString("AssemblyMetadataAttribute")
        )
        val assemblyMetadataTypeEntity = MetadataTokens.EntityHandle(0x01000004)
        metadataBuilder.AddTypeReference(
            runtimeAssemblyRefEntity,
            metadataBuilder.GetOrAddString("System.Runtime.CompilerServices"),
            metadataBuilder.GetOrAddString("CompilerGeneratedAttribute")
        )
        val compilerGeneratedTypeEntity = MetadataTokens.EntityHandle(0x01000005)
        val attributeBaseConstructorSignature = BlobBuilder(8)
        attributeBaseConstructorSignature.WriteByte(Convert.ToByte(0x20))
        attributeBaseConstructorSignature.WriteCompressedInteger(0)
        attributeBaseConstructorSignature.WriteByte(Convert.ToByte(0x01))
        metadataBuilder.AddMemberReference(
            attributeTypeEntity,
            metadataBuilder.GetOrAddString(".ctor"),
            metadataBuilder.GetOrAddBlob(attributeBaseConstructorSignature)
        )
        val attributeBaseConstructorMemberRefEntity = MetadataTokens.EntityHandle(0x0a000001)
        val assemblyMetadataConstructorSignature = BlobBuilder(16)
        assemblyMetadataConstructorSignature.WriteByte(Convert.ToByte(0x20))
        assemblyMetadataConstructorSignature.WriteCompressedInteger(2)
        assemblyMetadataConstructorSignature.WriteByte(Convert.ToByte(0x01))
        assemblyMetadataConstructorSignature.WriteByte(Convert.ToByte(0x0e))
        assemblyMetadataConstructorSignature.WriteByte(Convert.ToByte(0x0e))
        metadataBuilder.AddMemberReference(
            assemblyMetadataTypeEntity,
            metadataBuilder.GetOrAddString(".ctor"),
            metadataBuilder.GetOrAddBlob(assemblyMetadataConstructorSignature)
        )
        val assemblyMetadataConstructorMemberRefEntity = MetadataTokens.EntityHandle(0x0a000002)
        val compilerGeneratedConstructorSignature = BlobBuilder(8)
        compilerGeneratedConstructorSignature.WriteByte(Convert.ToByte(0x20))
        compilerGeneratedConstructorSignature.WriteCompressedInteger(0)
        compilerGeneratedConstructorSignature.WriteByte(Convert.ToByte(0x01))
        metadataBuilder.AddMemberReference(
            compilerGeneratedTypeEntity,
            metadataBuilder.GetOrAddString(".ctor"),
            metadataBuilder.GetOrAddBlob(compilerGeneratedConstructorSignature)
        )
        val compilerGeneratedConstructorMemberRefEntity = MetadataTokens.EntityHandle(0x0a000003)
        val assemblyMarkerBlob = BlobBuilder(64)
        assemblyMarkerBlob.WriteUInt16(Convert.ToUInt16(1))
        val assemblyMarkerKey = Encoding.UTF8.GetBytes("Kolt.Compiler")
        assemblyMarkerBlob.WriteCompressedInteger(assemblyMarkerKey.Length)
        assemblyMarkerBlob.WriteBytes(assemblyMarkerKey)
        val assemblyMarkerValue = Encoding.UTF8.GetBytes("metadata-v1")
        assemblyMarkerBlob.WriteCompressedInteger(assemblyMarkerValue.Length)
        assemblyMarkerBlob.WriteBytes(assemblyMarkerValue)
        assemblyMarkerBlob.WriteUInt16(Convert.ToUInt16(0))
        metadataBuilder.AddTypeDefinition(
            TypeAttributes.NotPublic,
            emptyString,
            metadataBuilder.GetOrAddString("<Module>"),
            emptyEntity,
            MetadataTokens.FieldDefinitionHandle(1),
            MetadataTokens.MethodDefinitionHandle(1)
        )
        val typeFirstMethodRows = mutableListOf<Int>()
        var nextMethodRow = 1
        var typeIndex = 0
        while (typeIndex < program.types.size) {
            typeFirstMethodRows.add(nextMethodRow)
            var count = 0
            var functionIndex = 0
            while (functionIndex < program.functions.size) {
                if (program.functions[functionIndex].typeIndex == typeIndex) {
                    count = count + 1
                }
                functionIndex = functionIndex + 1
            }
            nextMethodRow = nextMethodRow + count
            typeIndex = typeIndex + 1
        }
        val declarationIdentityConstructorRow = program.functions.size + 1
        typeIndex = 0
        while (typeIndex < program.types.size) {
            val facadeName = program.types[typeIndex].facadeName
            var lastDot = -1
            var charIndex = 0
            while (charIndex < facadeName.length) {
                if (facadeName.substring(charIndex, charIndex + 1) == ".") {
                    lastDot = charIndex
                }
                charIndex = charIndex + 1
            }
            var namespaceName = ""
            var typeName = facadeName
            if (lastDot >= 0 && lastDot + 1 < facadeName.length) {
                namespaceName = facadeName.substring(0, lastDot)
                typeName = facadeName.substring(lastDot + 1, facadeName.length)
            }
            val typeAttributes = TypeAttributes.Public or TypeAttributes.Abstract or TypeAttributes.Sealed
            metadataBuilder.AddTypeDefinition(
                typeAttributes,
                metadataBuilder.GetOrAddString(namespaceName),
                metadataBuilder.GetOrAddString(typeName),
                objectTypeEntity,
                MetadataTokens.FieldDefinitionHandle(1),
                MetadataTokens.MethodDefinitionHandle(typeFirstMethodRows[typeIndex])
            )
            typeIndex = typeIndex + 1
        }
        metadataBuilder.AddTypeDefinition(
            TypeAttributes.NotPublic or TypeAttributes.Sealed,
            metadataBuilder.GetOrAddString("Kolt.Runtime.CompilerServices"),
            metadataBuilder.GetOrAddString("KotlinDeclarationIdentityAttribute"),
            attributeTypeEntity,
            MetadataTokens.FieldDefinitionHandle(1),
            MetadataTokens.MethodDefinitionHandle(declarationIdentityConstructorRow)
        )
        val compilerGeneratedAttributeBlob = BlobBuilder(4)
        compilerGeneratedAttributeBlob.WriteUInt16(Convert.ToUInt16(1))
        compilerGeneratedAttributeBlob.WriteUInt16(Convert.ToUInt16(0))

        val ilStream = BlobBuilder(512)
        val bodyEncoder = MethodBodyStreamEncoder(ilStream)
        var parameterRowCursor = 1
        var functionIndex = 0
        while (functionIndex < program.functions.size) {
            val function = program.functions[functionIndex]
            val signatureBuilder = BlobBuilder(64)
            signatureBuilder.WriteByte(Convert.ToByte(0))
            signatureBuilder.WriteCompressedInteger(function.parameterTypes.size)
            signatureBuilder.WriteByte(Convert.ToByte(directSignatureTypeCode(function.returnType)))
            var parameterIndex = 0
            while (parameterIndex < function.parameterTypes.size) {
                signatureBuilder.WriteByte(Convert.ToByte(directSignatureTypeCode(function.parameterTypes[parameterIndex])))
                parameterIndex = parameterIndex + 1
            }
            val signatureHandle = metadataBuilder.GetOrAddBlob(signatureBuilder)

            var localSignatureHandle = MetadataTokens.StandaloneSignatureHandle(0)
            var bodyAttributes = MethodBodyAttributes.None
            if (function.localTypes.size > 0) {
                val localSignatureBuilder = BlobBuilder(64)
                localSignatureBuilder.WriteByte(Convert.ToByte(7))
                localSignatureBuilder.WriteCompressedInteger(function.localTypes.size)
                var localIndex = 0
                while (localIndex < function.localTypes.size) {
                    if (function.localTypes[localIndex] == "IntArray") {
                        localSignatureBuilder.WriteByte(Convert.ToByte(0x1d))
                        localSignatureBuilder.WriteByte(Convert.ToByte(0x08))
                    } else {
                        localSignatureBuilder.WriteByte(Convert.ToByte(directSignatureTypeCode(function.localTypes[localIndex])))
                    }
                    localIndex = localIndex + 1
                }
                localSignatureHandle = metadataBuilder.AddStandaloneSignature(
                    metadataBuilder.GetOrAddBlob(localSignatureBuilder)
                )
                bodyAttributes = MethodBodyAttributes.InitLocals
            }

            val codeBuilder = BlobBuilder(128)
            val controlFlowBuilder = ControlFlowBuilder()
            val encoder = InstructionEncoder(codeBuilder, controlFlowBuilder)
            val labels = mutableListOf<LabelHandle>()
            var labelIndex = 0
            while (labelIndex < function.labelCount) {
                labels.add(encoder.DefineLabel())
                labelIndex = labelIndex + 1
            }
            var instructionIndex = 0
            while (instructionIndex < function.instructions.size) {
                val instruction = function.instructions[instructionIndex]
                val kind = instruction.kind
                if (kind == "ldarg") {
                    encoder.LoadArgument(instruction.intValue)
                } else if (kind == "ldc_i4") {
                    encoder.LoadConstantI4(instruction.intValue)
                } else if (kind == "ldloc") {
                    encoder.LoadLocal(instruction.intValue)
                } else if (kind == "stloc") {
                    encoder.StoreLocal(instruction.intValue)
                } else if (kind == "call") {
                    encoder.Call(MetadataTokens.MethodDefinitionHandle(instruction.intValue))
                } else if (kind == "add") {
                    encoder.OpCode(ILOpCode.Add)
                } else if (kind == "sub") {
                    encoder.OpCode(ILOpCode.Sub)
                } else if (kind == "mul") {
                    encoder.OpCode(ILOpCode.Mul)
                } else if (kind == "div") {
                    encoder.OpCode(ILOpCode.Div)
                } else if (kind == "rem") {
                    encoder.OpCode(ILOpCode.Rem)
                } else if (kind == "newarr_i4") {
                    encoder.OpCode(ILOpCode.Newarr)
                    encoder.Token(int32TypeEntity)
                } else if (kind == "ldelem_i4") {
                    encoder.OpCode(ILOpCode.Ldelem_i4)
                } else if (kind == "stelem_i4") {
                    encoder.OpCode(ILOpCode.Stelem_i4)
                } else if (kind == "ldlen") {
                    encoder.OpCode(ILOpCode.Ldlen)
                } else if (kind == "conv_i4") {
                    encoder.OpCode(ILOpCode.Conv_i4)
                } else if (kind == "neg") {
                    encoder.OpCode(ILOpCode.Neg)
                } else if (kind == "clt") {
                    encoder.OpCode(ILOpCode.Clt)
                } else if (kind == "cgt") {
                    encoder.OpCode(ILOpCode.Cgt)
                } else if (kind == "ceq") {
                    encoder.OpCode(ILOpCode.Ceq)
                } else if (kind == "br") {
                    encoder.Branch(ILOpCode.Br, labels[instruction.intValue])
                } else if (kind == "brfalse") {
                    encoder.Branch(ILOpCode.Brfalse, labels[instruction.intValue])
                } else if (kind == "brtrue") {
                    encoder.Branch(ILOpCode.Brtrue, labels[instruction.intValue])
                } else if (kind == "mark") {
                    encoder.MarkLabel(labels[instruction.intValue])
                } else if (kind == "ret") {
                    encoder.OpCode(ILOpCode.Ret)
                } else {
                    return directIncomplete(state, "emission-instruction", "unknown instruction kind=" + kind)
                }
                instructionIndex = instructionIndex + 1
            }
            val bodyOffset = bodyEncoder.AddMethodBody(encoder, 32, localSignatureHandle, bodyAttributes)
            val methodAttributes = MethodAttributes.Public or MethodAttributes.Static
            metadataBuilder.AddMethodDefinition(
                methodAttributes,
                MethodImplAttributes.IL,
                metadataBuilder.GetOrAddString(function.sourceName),
                signatureHandle,
                bodyOffset,
                MetadataTokens.ParameterHandle(parameterRowCursor)
            )
            parameterRowCursor = parameterRowCursor + function.parameterTypes.size
            functionIndex = functionIndex + 1
        }
        functionIndex = 0
        while (functionIndex < program.functions.size) {
            val function = program.functions[functionIndex]
            var parameterIndex = 0
            while (parameterIndex < function.parameterNames.size) {
                metadataBuilder.AddParameter(
                    ParameterAttributes.None,
                    metadataBuilder.GetOrAddString(function.parameterNames[parameterIndex]),
                    parameterIndex + 1
                )
                parameterIndex = parameterIndex + 1
            }
            functionIndex = functionIndex + 1
        }
        val constructorCode = BlobBuilder(16)
        val constructorEncoder = InstructionEncoder(constructorCode, ControlFlowBuilder())
        constructorEncoder.LoadArgument(0)
        constructorEncoder.Call(MetadataTokens.MemberReferenceHandle(1))
        constructorEncoder.OpCode(ILOpCode.Ret)
        val constructorBodyOffset = bodyEncoder.AddMethodBody(
            constructorEncoder,
            8,
            MetadataTokens.StandaloneSignatureHandle(0),
            MethodBodyAttributes.None
        )
        val declarationIdentityConstructorSignature = BlobBuilder(16)
        declarationIdentityConstructorSignature.WriteByte(Convert.ToByte(0x20))
        declarationIdentityConstructorSignature.WriteCompressedInteger(2)
        declarationIdentityConstructorSignature.WriteByte(Convert.ToByte(0x01))
        declarationIdentityConstructorSignature.WriteByte(Convert.ToByte(0x0e))
        declarationIdentityConstructorSignature.WriteByte(Convert.ToByte(0x1d))
        declarationIdentityConstructorSignature.WriteByte(Convert.ToByte(0x05))
        metadataBuilder.AddMethodDefinition(
            MethodAttributes.Public or MethodAttributes.SpecialName or MethodAttributes.RTSpecialName,
            MethodImplAttributes.IL,
            metadataBuilder.GetOrAddString(".ctor"),
            metadataBuilder.GetOrAddBlob(declarationIdentityConstructorSignature),
            constructorBodyOffset,
            MetadataTokens.ParameterHandle(parameterRowCursor)
        )
        metadataBuilder.AddParameter(
            ParameterAttributes.None,
            metadataBuilder.GetOrAddString("format"),
            1
        )
        metadataBuilder.AddParameter(
            ParameterAttributes.None,
            metadataBuilder.GetOrAddString("value"),
            2
        )

        var identityFormatBytes = Encoding.UTF8.GetBytes("bir-msgpack/1")
        functionIndex = 0
        while (functionIndex < program.functions.size) {
            val function = program.functions[functionIndex]
            val identityBytes = Encoding.UTF8.GetBytes(function.declarationId)
            if (identityBytes.Length >= 256) {
                return directIncomplete(
                    state,
                    "declaration-identity-length",
                    "identity byte length=" + identityBytes.Length.toString() + " exceeds the direct PE carrier slice"
                )
            }
            val payloadBuilder = BlobBuilder(256)
            payloadBuilder.WriteByte(Convert.ToByte(0x81))
            payloadBuilder.WriteByte(Convert.ToByte(0x00))
            if (identityBytes.Length <= 31) {
                payloadBuilder.WriteByte(Convert.ToByte(0xa0 + identityBytes.Length))
            } else {
                payloadBuilder.WriteByte(Convert.ToByte(0xd9))
                payloadBuilder.WriteByte(Convert.ToByte(identityBytes.Length))
            }
            payloadBuilder.WriteBytes(identityBytes)
            val payloadBytes = payloadBuilder.ToArray()
            val attributeBlob = BlobBuilder(payloadBytes.Length + identityFormatBytes.Length + 16)
            attributeBlob.WriteUInt16(Convert.ToUInt16(1))
            attributeBlob.WriteCompressedInteger(identityFormatBytes.Length)
            attributeBlob.WriteBytes(identityFormatBytes)
            attributeBlob.WriteUInt32(Convert.ToUInt32(payloadBytes.Length))
            attributeBlob.WriteBytes(payloadBytes)
            attributeBlob.WriteUInt16(Convert.ToUInt16(0))
            metadataBuilder.AddCustomAttribute(
                MetadataTokens.EntityHandle(0x06000000 + function.methodRow),
                MetadataTokens.EntityHandle(0x06000000 + declarationIdentityConstructorRow),
                metadataBuilder.GetOrAddBlob(attributeBlob)
            )
            functionIndex = functionIndex + 1
        }
        // Keep CustomAttribute rows in metadata-parent order: method declarations
        // above, then the assembly provenance marker, then the local trusted
        // declaration-identity carrier type.
        metadataBuilder.AddCustomAttribute(
            MetadataTokens.EntityHandle(0x20000001),
            assemblyMetadataConstructorMemberRefEntity,
            metadataBuilder.GetOrAddBlob(assemblyMarkerBlob)
        )
        metadataBuilder.AddCustomAttribute(
            MetadataTokens.EntityHandle(0x02000000 + program.types.size + 2),
            compilerGeneratedConstructorMemberRefEntity,
            metadataBuilder.GetOrAddBlob(compilerGeneratedAttributeBlob)
        )
        val peHeader = PEHeaderBuilder.CreateLibraryHeader()
        val metadataRootBuilder = MetadataRootBuilder(metadataBuilder, "v4.0.30319", false)
        val entryPointHandle = MetadataTokens.MethodDefinitionHandle(program.entryMethodRow)
        val peBuilder = ManagedPEBuilder(
            peHeader,
            metadataRootBuilder,
            ilStream,
            null,
            null,
            null,
            null,
            0,
            entryPointHandle,
            CorFlags.ILOnly,
            null
        )
        val imageBuilder = BlobBuilder(1024)
        peBuilder.Serialize(imageBuilder)
        val imageBytes = imageBuilder.ToArray()
        File.WriteAllBytes(outputPath, imageBytes)
        println(
            "DIRECT_PE process=" + processId.toString() +
                " route=experimental-direct-pe" +
                " direct=true" +
                " assembly=" + program.assemblyName +
                " output=" + outputPath +
                " bytes=" + imageBytes.size.toString() +
                " types=" + program.types.size.toString() +
                " functions=" + program.functions.size.toString() +
                " entryPointRow=" + program.entryMethodRow.toString() +
                " mvid=" + mvid.toString() +
                " birConstructed=false cirConstructed=false serializedIr=false bir2cirInvoked=false ilemitInvoked=false legacyExecutableInvoked=false"
        )
        return true
    } catch (exception: Exception) {
        return directIncomplete(state, "emission", "message=" + exception.Message)
    }
}

fun runExperimentalDirectPe(
    compilation: Kolt.Semantic.BoundCompilation,
    expectedProcessId: Int,
    expectedCompilationIdentity: Int,
    outputPath: String,
    referencePaths: List<String>
): DirectPeOutcome {
    val state = DirectBuildState("experimental-direct-pe")
    val actualProcessId = Environment.ProcessId
    val actualIdentity = RuntimeHelpers.GetHashCode(compilation)
    val assemblyName = directAssemblyNameFromOutputPath(outputPath)
    println(
        "DIRECT_CONSUMER process=" + actualProcessId.toString() +
            " route=experimental-direct-pe" +
            " compilationObject=" + actualIdentity.toString() +
            " output=" + outputPath +
            " assembly=" + assemblyName
    )
    if (actualProcessId != expectedProcessId) {
        directIncomplete(
            state,
            "process-provenance",
            "producer=" + expectedProcessId.toString() + " consumer=" + actualProcessId.toString()
        )
        return DirectPeOutcome(false, state.errors)
    }
    if (actualIdentity != expectedCompilationIdentity) {
        directIncomplete(
            state,
            "compilation-provenance",
            "producer=" + expectedCompilationIdentity.toString() + " consumer=" + actualIdentity.toString()
        )
        return DirectPeOutcome(false, state.errors)
    }
    val program = directLowerProgram(compilation, state, assemblyName)
    if (program == null) {
        return DirectPeOutcome(false, state.errors)
    }
    var functionIndex = 0
    while (functionIndex < program.functions.size) {
        val function = program.functions[functionIndex]
        val facade = program.types[function.typeIndex].facadeName
        println(
            "DIRECT_FUNCTION process=" + actualProcessId.toString() +
                " route=experimental-direct-pe" +
                " owner=" + function.declarationId +
                " facade=" + facade +
                " method=" + function.sourceName +
                " methodRow=" + function.methodRow.toString() +
                " paramCount=" + function.parameterTypes.size.toString() +
                " returnType=" + function.returnType +
                " localCount=" + function.localTypes.size.toString() +
                " instructionCount=" + function.instructions.size.toString() +
                " flowCanCompleteNormally=" + directBoolText(function.flowCanCompleteNormally) +
                " entryPoint=" + directBoolText(function.entryPoint)
        )
        functionIndex = functionIndex + 1
    }
    if (!directEmitLoweredProgram(program, referencePaths, outputPath, state, actualProcessId)) {
        return DirectPeOutcome(false, state.errors)
    }
    return DirectPeOutcome(state.errors == 0, state.errors)
}
