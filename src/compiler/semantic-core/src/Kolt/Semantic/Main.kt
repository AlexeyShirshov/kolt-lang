/*
 * Command-line adapter for the Kolt-authored semantic core (bounded #61 step-02/step-08 slices).
 * Reads one or more authored .kolt source files in one compilation and optionally an explicit
 * target compile-reference list, binds the #59 typed AST and prints the bound model (exit 0) or
 * source-located diagnostics and a refusal (exit 1). With the explicit `--emit-bir <path>`
 * (single file) or `--emit-bir-dir <dir>` (one BIR file per source) selection it also asks the
 * temporary bridge to write BIR from the completed bound model; nothing is written on refusal.
 * With the explicit `--experimental-intake` selection it instead hands the same completed bound
 * model to the in-process experimental intake consumer, without BIR/CIR construction, serialization,
 * legacy tool invocation or fallback; with the explicit `--experimental-direct-pe <out.dll>`
 * selection it lowers and emits a new CIL/PE assembly from the live bound model in the same
 * process without BIR/CIR construction/serialization, legacy tool invocation or fallback. Without
 * either selection the default behavior is unchanged.
 * No legacy frontend, Java, BIR semantic resolution or CIL path participates in this execution.
 */

package Kolt.Semantic

import Kolt.Bridge.emitBir
import Kolt.Experimental.runExperimentalIntake
import Kolt.Experimental.runExperimentalDirectPe
import System.Environment
import System.IO.Directory
import System.IO.File
import System.Runtime.CompilerServices.RuntimeHelpers

fun formatSpan(span: SourceSpan): String {
    return span.start.toString() + ":" + span.length.toString()
}

fun boolText(value: Boolean): String {
    if (value) {
        return "true"
    }
    return "false"
}

fun sourceTextFor(inputs: List<SourceInput>, path: String): String {
    var i = 0
    while (i < inputs.size) {
        if (inputs[i].sourcePath == path) {
            return inputs[i].sourceText
        }
        i = i + 1
    }
    return ""
}

fun printDiagnostics(inputs: List<SourceInput>, diagnostics: List<SemanticDiagnostic>) {
    var i = 0
    while (i < diagnostics.size) {
        val diagnostic = diagnostics[i]
        val lineIndex = SourceLineIndex(sourceTextFor(inputs, diagnostic.sourcePath))
        val location = lineIndex.lineColumn(diagnostic.span.start)
        println(
            "DIAGNOSTIC id=" + diagnostic.id +
                " severity=error span=" + formatSpan(diagnostic.span) +
                " location=" + diagnostic.sourcePath + ":" + location +
                " message=" + diagnostic.message
        )
        i = i + 1
    }
}

fun argumentTypesText(types: List<LogicalType>): String {
    if (types.size == 0) {
        return "-"
    }
    var text = ""
    var i = 0
    while (i < types.size) {
        if (i > 0) {
            text = text + ","
        }
        text = text + types[i].name
        i = i + 1
    }
    return text
}

fun printArgument(argument: BoundExpression, ownerFunctionId: String, callSpan: SourceSpan, index: Int) {
    val prefix = "ARG owner=" + ownerFunctionId +
        " callSpan=" + formatSpan(callSpan) +
        " index=" + index.toString() +
        " span=" + formatSpan(argument.span) +
        " type=" + argument.type.name
    if (argument is BoundNameReference) {
        println(
            prefix + " kind=name" +
                " name=" + argument.name +
                " decl=" + argument.resolved.declarationId
        )
    } else if (argument is BoundIntLiteral) {
        println(prefix + " kind=int literal=" + argument.value.toString())
    } else if (argument is BoundBoolLiteral) {
        println(prefix + " kind=bool literal=" + boolText(argument.value))
    } else if (argument is BoundBinary) {
        println(prefix + " kind=binary")
        printExpressionDetails(argument, ownerFunctionId)
    } else if (argument is BoundUnary) {
        println(prefix + " kind=unary")
        printExpressionDetails(argument, ownerFunctionId)
    } else if (argument is BoundIfExpression) {
        println(prefix + " kind=if_expression")
        printExpressionDetails(argument, ownerFunctionId)
    } else if (argument is BoundKotlinCall) {
        println(prefix + " kind=kotlin_call")
        printExpressionDetails(argument, ownerFunctionId)
    } else if (argument is BoundCall) {
        println(prefix + " kind=clr_call")
        printCall(argument, ownerFunctionId)
    } else if (argument is BoundStdlibCall) {
        println(prefix + " kind=stdlib_call")
        printStdlibCall(argument, ownerFunctionId)
    } else if (argument is BoundMetadataCall) {
        println(prefix + " kind=metadata_call")
        printMetadataCall(argument, ownerFunctionId)
    } else if (argument is BoundArrayGet) {
        println(prefix + " kind=array_get")
        printArrayGet(argument, ownerFunctionId)
    } else if (argument is BoundArraySize) {
        println(prefix + " kind=array_len")
        printArraySize(argument, ownerFunctionId)
    } else if (argument is BoundIntArrayNew) {
        println(prefix + " kind=array_new")
        printIntArrayNew(argument, ownerFunctionId)
    } else {
        println(prefix + " kind=expression")
    }
}

fun printCall(call: BoundCall, ownerFunctionId: String) {
    val resolved = call.resolved
    println(
        "CALL owner=" + ownerFunctionId +
            " span=" + formatSpan(call.span) +
            " callee=" + call.calleeName +
            " signature=\"" + resolved.logicalSignature() + "\"" +
            " clrAssembly=" + resolved.assemblyName +
            " clrAssemblyVersion=" + resolved.assemblyVersion +
            " clrOwner=" + resolved.owner +
            " clrSignature=\"" + resolved.clrSignature() + "\"" +
            " argTypes=" + argumentTypesText(resolved.argumentTypes)
    )
    var argumentIndex = 0
    while (argumentIndex < call.arguments.size) {
        printArgument(call.arguments[argumentIndex], ownerFunctionId, call.span, argumentIndex)
        argumentIndex = argumentIndex + 1
    }
}

fun printKotlinCall(call: BoundKotlinCall, ownerFunctionId: String) {
    val resolved = call.resolved
    var argumentTypes = mutableListOf<LogicalType>()
    var typeIndex = 0
    while (typeIndex < resolved.parameters.size) {
        argumentTypes.add(resolved.parameters[typeIndex].type)
        typeIndex = typeIndex + 1
    }
    println(
        "KOTLIN_CALL owner=" + ownerFunctionId +
            " span=" + formatSpan(call.span) +
            " callee=" + call.calleeName +
            " decl=" + resolved.declarationId +
            " signature=\"" + resolved.logicalSignature() + "\"" +
            " argTypes=" + argumentTypesText(argumentTypes)
    )
    var argumentIndex = 0
    while (argumentIndex < call.arguments.size) {
        printArgument(call.arguments[argumentIndex], ownerFunctionId, call.span, argumentIndex)
        argumentIndex = argumentIndex + 1
    }
}

fun printStdlibCall(call: BoundStdlibCall, ownerFunctionId: String) {
    val resolved = call.resolved
    println(
        "STDLIB_CALL owner=" + ownerFunctionId +
            " span=" + formatSpan(call.span) +
            " callee=" + call.calleeName +
            " decl=" + resolved.declarationId +
            " logicalName=" + resolved.logicalName +
            " logicalSignature=\"" + resolved.logicalSignature + "\"" +
            " assembly=" + resolved.assemblyName +
            " assemblyVersion=" + resolved.assemblyVersion +
            " sourcePath=" + resolved.sourcePath +
            " clrOwner=" + resolved.owner +
            " clrMethod=" + resolved.metadataName +
            " clrSignature=\"" + resolved.clrSignature + "\"" +
            " argTypes=" + argumentTypesText(resolved.parameterTypes)
    )
    var argumentIndex = 0
    while (argumentIndex < call.arguments.size) {
        val argument = call.arguments[argumentIndex]
        val prefix = "STDLIB_ARG owner=" + ownerFunctionId +
            " callSpan=" + formatSpan(call.span) +
            " index=" + argumentIndex.toString() +
            " span=" + formatSpan(argument.span) +
            " type=" + argument.type.name
        if (argument is BoundNameReference) {
            println(
                prefix + " kind=name name=" + argument.name +
                    " decl=" + argument.resolved.declarationId
            )
        } else if (argument is BoundIntLiteral) {
            println(prefix + " kind=int literal=" + argument.value.toString())
        } else if (argument is BoundBoolLiteral) {
            println(prefix + " kind=bool literal=" + boolText(argument.value))
        } else if (argument is BoundKotlinCall) {
            println(prefix + " kind=kotlin_call")
            printKotlinCall(argument, ownerFunctionId)
        } else if (argument is BoundBinary) {
            println(prefix + " kind=binary")
            printBinary(argument, ownerFunctionId)
        } else if (argument is BoundStdlibCall) {
            println(prefix + " kind=stdlib_call")
            printStdlibCall(argument, ownerFunctionId)
        } else if (argument is BoundMetadataCall) {
            println(prefix + " kind=metadata_call")
            printMetadataCall(argument, ownerFunctionId)
        } else {
            println(prefix + " kind=expression")
        }
        argumentIndex = argumentIndex + 1
    }
}

fun printMetadataCall(call: BoundMetadataCall, ownerFunctionId: String) {
    val resolved = call.resolved
    println(
        "METADATA_CALL owner=" + ownerFunctionId +
            " span=" + formatSpan(call.span) +
            " callee=" + call.calleeName +
            " decl=" + resolved.declarationId +
            " logicalName=" + resolved.logicalName +
            " logicalSignature=\"" + resolved.logicalSignature + "\"" +
            " assembly=" + resolved.assemblyName +
            " assemblyVersion=" + resolved.assemblyVersion +
            " sourcePath=" + resolved.sourcePath +
            " clrOwner=" + resolved.owner +
            " clrMethod=" + resolved.metadataName +
            " clrSignature=\"" + resolved.clrSignature + "\"" +
            " argTypes=" + argumentTypesText(resolved.parameterTypes)
    )
    var argumentIndex = 0
    while (argumentIndex < call.arguments.size) {
        val argument = call.arguments[argumentIndex]
        val prefix = "METADATA_ARG owner=" + ownerFunctionId +
            " callSpan=" + formatSpan(call.span) +
            " index=" + argumentIndex.toString() +
            " span=" + formatSpan(argument.span) +
            " type=" + argument.type.name
        if (argument is BoundNameReference) {
            println(
                prefix + " kind=name name=" + argument.name +
                    " decl=" + argument.resolved.declarationId
            )
        } else if (argument is BoundIntLiteral) {
            println(prefix + " kind=int literal=" + argument.value.toString())
        } else if (argument is BoundBoolLiteral) {
            println(prefix + " kind=bool literal=" + boolText(argument.value))
        } else if (argument is BoundKotlinCall) {
            println(prefix + " kind=kotlin_call")
            printKotlinCall(argument, ownerFunctionId)
        } else if (argument is BoundMetadataCall) {
            println(prefix + " kind=metadata_call")
            printMetadataCall(argument, ownerFunctionId)
        } else if (argument is BoundBinary) {
            println(prefix + " kind=binary")
            printBinary(argument, ownerFunctionId)
        } else if (argument is BoundStdlibCall) {
            println(prefix + " kind=stdlib_call")
            printStdlibCall(argument, ownerFunctionId)
        } else {
            println(prefix + " kind=expression")
        }
        argumentIndex = argumentIndex + 1
    }
}

fun printMetadataFunctionDeclaration(declaration: MetadataFunctionDeclaration) {
    println(
        "METADATA_FUNCTION logicalName=" + declaration.logicalName +
            " logicalSignature=\"" + declaration.logicalSignature + "\"" +
            " name=" + declaration.sourceName +
            " package=" + declaration.sourcePackage +
            " owner=" + declaration.owner +
            " method=" + declaration.metadataName +
            " decl=" + declaration.declarationId +
            " assembly=" + declaration.assemblyName +
            " assemblyVersion=" + declaration.assemblyVersion +
            " sourcePath=" + declaration.sourcePath +
            " clrSignature=\"" + declaration.clrSignature + "\"" +
            " returnType=" + declaration.returnType.name
    )
}

fun printStdlibFunctionDeclaration(declaration: StdlibFunctionDeclaration) {
    println(
        "STDLIB_FUNCTION logicalName=" + declaration.logicalName +
            " logicalSignature=\"" + declaration.logicalSignature + "\"" +
            " name=" + declaration.sourceName +
            " package=" + declaration.sourcePackage +
            " owner=" + declaration.owner +
            " method=" + declaration.metadataName +
            " decl=" + declaration.declarationId +
            " assembly=" + declaration.assemblyName +
            " assemblyVersion=" + declaration.assemblyVersion +
            " sourcePath=" + declaration.sourcePath +
            " clrSignature=\"" + declaration.clrSignature + "\"" +
            " returnType=" + declaration.returnType.name
    )
}

fun printBinary(binary: BoundBinary, ownerFunctionId: String) {
    println(
        "BINARY owner=" + ownerFunctionId +
            " span=" + formatSpan(binary.span) +
            " op=" + binary.operator +
            " type=" + binary.type.name +
            " lhsType=" + binary.left.type.name +
            " rhsType=" + binary.right.type.name
    )
    printExpressionDetails(binary.left, ownerFunctionId)
    printExpressionDetails(binary.right, ownerFunctionId)
}

fun printUnary(unary: BoundUnary, ownerFunctionId: String) {
    println(
        "UNARY owner=" + ownerFunctionId +
            " span=" + formatSpan(unary.span) +
            " op=" + unary.operator +
            " type=" + unary.type.name +
            " operandType=" + unary.operand.type.name
    )
    printExpressionDetails(unary.operand, ownerFunctionId)
}

fun printIfExpression(expression: BoundIfExpression, ownerFunctionId: String) {
    println(
        "IF_EXPR owner=" + ownerFunctionId +
            " span=" + formatSpan(expression.span) +
            " type=" + expression.type.name +
            " conditionType=" + expression.condition.type.name +
            " thenType=" + expression.thenBranch.type.name +
            " elseType=" + expression.elseBranch.type.name
    )
    printExpressionDetails(expression.condition, ownerFunctionId)
    printExpressionDetails(expression.thenBranch, ownerFunctionId)
    printExpressionDetails(expression.elseBranch, ownerFunctionId)
}

fun printExpressionDetails(expression: BoundExpression, ownerFunctionId: String) {
    if (expression is BoundNameReference) {
        var kindText = "local"
        if (expression.resolved.isParameter) {
            kindText = "parameter"
        }
        println(
            "REF name=" + expression.name +
                " decl=" + expression.resolved.declarationId +
                " kind=" + kindText +
                " owner=" + expression.ownerFunctionId +
                " span=" + formatSpan(expression.span) +
                " type=" + expression.type.name
        )
    } else if (expression is BoundCall) {
        printCall(expression, ownerFunctionId)
    } else if (expression is BoundStdlibCall) {
        printStdlibCall(expression, ownerFunctionId)
    } else if (expression is BoundMetadataCall) {
        printMetadataCall(expression, ownerFunctionId)
    } else if (expression is BoundKotlinCall) {
        printKotlinCall(expression, ownerFunctionId)
    } else if (expression is BoundBinary) {
        printBinary(expression, ownerFunctionId)
    } else if (expression is BoundUnary) {
        printUnary(expression, ownerFunctionId)
    } else if (expression is BoundIfExpression) {
        printIfExpression(expression, ownerFunctionId)
    } else if (expression is BoundArrayGet) {
        printArrayGet(expression, ownerFunctionId)
    } else if (expression is BoundArraySize) {
        printArraySize(expression, ownerFunctionId)
    } else if (expression is BoundIntArrayNew) {
        printIntArrayNew(expression, ownerFunctionId)
    }
}

fun printArrayGet(expression: BoundArrayGet, ownerFunctionId: String) {
    val getter = expression.getDeclaration
    println(
        "ARRAY_GET owner=" + ownerFunctionId +
            " span=" + formatSpan(expression.span) +
            " arraySpan=" + formatSpan(expression.array.span) +
            " arrayType=" + expression.array.type.name +
            " indexSpan=" + formatSpan(expression.index.span) +
            " indexType=" + expression.index.type.name +
            " resultType=" + expression.type.name +
            " elemType=Int" +
            " getDecl=" + getter.declarationId +
            " getSig=\"" + getter.logicalSignature + "\""
    )
    printExpressionDetails(expression.array, ownerFunctionId)
    printExpressionDetails(expression.index, ownerFunctionId)
}

fun printArraySize(expression: BoundArraySize, ownerFunctionId: String) {
    val getter = expression.sizeGetter
    println(
        "ARRAY_LEN owner=" + ownerFunctionId +
            " span=" + formatSpan(expression.span) +
            " receiverSpan=" + formatSpan(expression.receiverSpan) +
            " receiverType=" + expression.receiver.type.name +
            " resultType=" + expression.type.name +
            " member=" + getter.sourceName +
            " getter=" + getter.metadataName +
            " getterDecl=" + getter.declarationId +
            " getterSig=\"" + getter.logicalSignature + "\""
    )
    printExpressionDetails(expression.receiver, ownerFunctionId)
}

fun printIntArrayNew(expression: BoundIntArrayNew, ownerFunctionId: String) {
    val declarations = expression.declarations
    val constructor = declarations.constructorDecl
    println(
        "ARRAY_NEW owner=" + ownerFunctionId +
            " span=" + formatSpan(expression.span) +
            " sizeSpan=" + formatSpan(expression.sizeArgument.span) +
            " sizeType=" + expression.sizeArgument.type.name +
            " resultType=" + expression.type.name +
            " ownerType=" + declarations.owner +
            " typeDecl=" + declarations.typeDeclarationId +
            " ctorDecl=" + constructor.declarationId +
            " ctorSig=\"" + constructor.logicalSignature + "\""
    )
    printExpressionDetails(expression.sizeArgument, ownerFunctionId)
}

fun printReturn(boundReturn: BoundReturn, ownerFunctionId: String) {
    val value = boundReturn.value
    val spanText = " owner=" + ownerFunctionId + " span=" + formatSpan(boundReturn.span)
    if (value == null) {
        println(
            "RETURN" + spanText +
                " valueKind=unit valueSpan=- valueType=Unit"
        )
    } else if (value is BoundNameReference) {
        println(
            "RETURN" + spanText +
                " valueKind=name valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printExpressionDetails(value, ownerFunctionId)
    } else if (value is BoundIntLiteral) {
        println(
            "RETURN" + spanText +
                " valueKind=int valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name +
                " literal=" + value.value.toString()
        )
    } else if (value is BoundBoolLiteral) {
        println(
            "RETURN" + spanText +
                " valueKind=bool valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name +
                " literal=" + boolText(value.value)
        )
    } else if (value is BoundCall) {
        println(
            "RETURN" + spanText +
                " valueKind=call valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printCall(value, ownerFunctionId)
    } else if (value is BoundKotlinCall) {
        println(
            "RETURN" + spanText +
                " valueKind=kotlin_call valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printKotlinCall(value, ownerFunctionId)
    } else if (value is BoundStdlibCall) {
        println(
            "RETURN" + spanText +
                " valueKind=stdlib_call valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printStdlibCall(value, ownerFunctionId)
    } else if (value is BoundMetadataCall) {
        println(
            "RETURN" + spanText +
                " valueKind=metadata_call valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printMetadataCall(value, ownerFunctionId)
    } else if (value is BoundBinary) {
        println(
            "RETURN" + spanText +
                " valueKind=binary valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printBinary(value, ownerFunctionId)
    } else if (value is BoundUnary) {
        println(
            "RETURN" + spanText +
                " valueKind=unary valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printUnary(value, ownerFunctionId)
    } else if (value is BoundIfExpression) {
        println(
            "RETURN" + spanText +
                " valueKind=if_expression valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printIfExpression(value, ownerFunctionId)
    } else if (value is BoundArrayGet) {
        println(
            "RETURN" + spanText +
                " valueKind=array_get valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printArrayGet(value, ownerFunctionId)
    } else if (value is BoundArraySize) {
        println(
            "RETURN" + spanText +
                " valueKind=array_len valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printArraySize(value, ownerFunctionId)
    } else if (value is BoundIntArrayNew) {
        println(
            "RETURN" + spanText +
                " valueKind=array_new valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printIntArrayNew(value, ownerFunctionId)
    } else {
        println(
            "RETURN" + spanText +
                " valueKind=expression valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
    }
}

fun printStatements(ownerFunctionId: String, statements: List<BoundStatement>) {
    var i = 0
    while (i < statements.size) {
        val statement = statements[i]
        if (statement is BoundReturn) {
            printReturn(statement, ownerFunctionId)
        } else if (statement is BoundIf) {
            printIf(statement, ownerFunctionId)
        } else if (statement is BoundWhile) {
            printWhile(statement, ownerFunctionId)
        } else if (statement is BoundLocalDecl) {
            printLocalDecl(statement, ownerFunctionId)
        } else if (statement is BoundLocalAssign) {
            printLocalAssign(statement, ownerFunctionId)
        } else if (statement is BoundArraySet) {
            printArraySet(statement, ownerFunctionId)
        } else if (statement is BoundExpressionStatement) {
            printExpressionStatement(statement, ownerFunctionId)
        }
        i = i + 1
    }
}

fun printExpressionStatement(statement: BoundExpressionStatement, ownerFunctionId: String) {
    println(
        "EXPR_STMT owner=" + ownerFunctionId +
            " span=" + formatSpan(statement.span) +
            " type=" + statement.expression.type.name
    )
    printExpressionDetails(statement.expression, ownerFunctionId)
}

fun printWhile(statement: BoundWhile, ownerFunctionId: String) {
    println(
        "WHILE owner=" + ownerFunctionId +
            " span=" + formatSpan(statement.span) +
            " conditionType=" + statement.condition.type.name +
            " canCompleteNormally=" + boolText(statementMayCompleteNormally(statement)) +
            " bodyCanCompleteNormally=" + boolText(blockMayCompleteNormally(statement.body))
    )
    printExpressionDetails(statement.condition, ownerFunctionId)
    printStatements(ownerFunctionId, statement.body)
}

fun printLocalDecl(statement: BoundLocalDecl, ownerFunctionId: String) {
    val symbol = statement.symbol
    var typeSpanText = "-"
    if (statement.hasDeclaredType) {
        typeSpanText = formatSpan(symbol.typeSpan)
    }
    val initializer = statement.initializer
    val initializerSpan = statement.initializerSpan
    println(
        "LOCAL owner=" + ownerFunctionId +
            " name=" + symbol.name +
            " mutable=" + boolText(symbol.isMutable) +
            " type=" + symbol.type.name +
            " decl=" + symbol.declarationId +
            " span=" + formatSpan(statement.span) +
            " nameSpan=" + formatSpan(symbol.nameSpan) +
            " typeSpan=" + typeSpanText +
            " initSpan=" + (if (initializerSpan == null) "-" else formatSpan(initializerSpan)) +
            " initType=" + (if (initializer == null) "-" else initializer.type.name)
    )
    if (initializer != null) {
        printExpressionDetails(initializer, ownerFunctionId)
    }
}

fun printLocalAssign(statement: BoundLocalAssign, ownerFunctionId: String) {
    println(
        "ASSIGN owner=" + ownerFunctionId +
            " span=" + formatSpan(statement.span) +
            " target=" + statement.target.name +
            " targetSpan=" + formatSpan(statement.targetSpan) +
            " targetDecl=" + statement.target.declarationId +
            " targetType=" + statement.target.type.name +
            " valueSpan=" + formatSpan(statement.value.span) +
            " valueType=" + statement.value.type.name
    )
    printExpressionDetails(statement.value, ownerFunctionId)
}

fun printArraySet(statement: BoundArraySet, ownerFunctionId: String) {
    val setter = statement.setDeclaration
    println(
        "ARRAY_SET owner=" + ownerFunctionId +
            " span=" + formatSpan(statement.span) +
            " targetSpan=" + formatSpan(statement.targetSpan) +
            " arraySpan=" + formatSpan(statement.array.span) +
            " arrayType=" + statement.array.type.name +
            " indexSpan=" + formatSpan(statement.index.span) +
            " indexType=" + statement.index.type.name +
            " valueSpan=" + formatSpan(statement.value.span) +
            " valueType=" + statement.value.type.name +
            " elemType=Int" +
            " setDecl=" + setter.declarationId +
            " setSig=\"" + setter.logicalSignature + "\""
    )
    printExpressionDetails(statement.array, ownerFunctionId)
    printExpressionDetails(statement.index, ownerFunctionId)
    printExpressionDetails(statement.value, ownerFunctionId)
}

fun printIf(statement: BoundIf, ownerFunctionId: String) {
    val elseBody = statement.elseBody
    val hasElse = elseBody != null
    val thenCan = blockMayCompleteNormally(statement.thenBody)
    var elseCanText = "-"
    if (elseBody != null) {
        elseCanText = boolText(blockMayCompleteNormally(elseBody))
    }
    println(
        "IF owner=" + ownerFunctionId +
            " span=" + formatSpan(statement.span) +
            " conditionType=" + statement.condition.type.name +
            " hasElse=" + boolText(hasElse) +
            " thenCanCompleteNormally=" + boolText(thenCan) +
            " elseCanCompleteNormally=" + elseCanText
    )
    printExpressionDetails(statement.condition, ownerFunctionId)
    printStatements(ownerFunctionId, statement.thenBody)
    if (elseBody != null) {
        printStatements(ownerFunctionId, elseBody)
    }
}

fun printModelBody(model: BoundFile, stdlib: IntArrayDeclarations?) {
    if (stdlib != null) {
        println(
            "STDLIB type=" + stdlib.owner +
                " assembly=" + stdlib.assemblyName +
                " assemblyVersion=" + stdlib.assemblyVersion +
                " sourcePath=" + stdlib.sourcePath +
                " typeDecl=" + stdlib.typeDeclarationId +
                " ctorDecl=" + stdlib.constructorDecl.declarationId +
                " sizeGetterDecl=" + stdlib.sizeGetterDecl.declarationId +
                " getDecl=" + stdlib.getDecl.declarationId +
                " setDecl=" + stdlib.setDecl.declarationId
        )
    }
    var importIndex = 0
    while (importIndex < model.sourceImports.size) {
        val binding = model.sourceImports[importIndex]
        println(
            "SOURCE_IMPORT path=" + binding.path +
                " span=" + formatSpan(binding.span) +
                " simpleName=" + binding.simpleName +
                " targetDecl=" + binding.target.declarationId +
                " targetLogical=" + binding.target.logicalName +
                " targetPath=" + binding.target.sourcePath +
                " targetPackage=" + (binding.target.packageName ?: "-")
        )
        importIndex = importIndex + 1
    }
    importIndex = 0
    while (importIndex < model.stdlibImports.size) {
        val binding = model.stdlibImports[importIndex]
        println(
            "STDLIB_IMPORT path=" + binding.path +
                " span=" + formatSpan(binding.span) +
                " simpleName=" + binding.simpleName +
                " candidateCount=" + binding.declarations.size.toString()
        )
        importIndex = importIndex + 1
    }
    importIndex = 0
    while (importIndex < model.metadataImports.size) {
        val binding = model.metadataImports[importIndex]
        println(
            "METADATA_IMPORT path=" + binding.path +
                " span=" + formatSpan(binding.span) +
                " simpleName=" + binding.simpleName +
                " candidateCount=" + binding.declarations.size.toString()
        )
        importIndex = importIndex + 1
    }
    var functionIndex = 0
    while (functionIndex < model.functions.size) {
        val boundFunction = model.functions[functionIndex]
        val symbol = boundFunction.symbol
        println(
            "FUNCTION name=" + symbol.name +
                " logicalName=" + symbol.logicalName +
                " signature=\"" + symbol.logicalSignature() + "\"" +
                " decl=" + symbol.declarationId +
                " span=" + formatSpan(symbol.sourceSpan) +
                " nameSpan=" + formatSpan(symbol.nameSpan) +
                " returnType=" + symbol.returnType.name +
                " returnTypeSpan=" + formatSpan(symbol.returnTypeSpan) +
                " flowCanCompleteNormally=" + boolText(boundFunction.canCompleteNormally)
        )
        var parameterIndex = 0
        while (parameterIndex < boundFunction.parameters.size) {
            val boundParameter = boundFunction.parameters[parameterIndex]
            val parameter = boundParameter.symbol
            println(
                "PARAM owner=" + symbol.declarationId +
                    " index=" + boundParameter.index.toString() +
                    " name=" + parameter.name +
                    " type=" + parameter.type.name +
                    " decl=" + parameter.declarationId +
                    " span=" + formatSpan(parameter.sourceSpan) +
                    " nameSpan=" + formatSpan(parameter.nameSpan) +
                    " typeSpan=" + formatSpan(parameter.typeSpan)
            )
            parameterIndex = parameterIndex + 1
        }
        printStatements(symbol.declarationId, boundFunction.body)
        functionIndex = functionIndex + 1
    }
}

fun printCompilation(compilation: BoundCompilation) {
    var printedIntArray = false
    var printedStdlibFunctions = false
    var printedMetadataFunctions = false
    var fileIndex = 0
    while (fileIndex < compilation.files.size) {
        val model = compilation.files[fileIndex]
        val packageName = model.packageName
        val packageText = if (packageName != null) packageName else "-"
        println("MODEL path=" + model.sourcePath + " package=" + packageText)
        var stdlibForFile: IntArrayDeclarations? = null
        if (!printedIntArray) {
            stdlibForFile = model.intArrayDeclarations
            if (stdlibForFile != null) {
                printedIntArray = true
            }
        }
        if (!printedStdlibFunctions && compilation.stdlibFunctions.size > 0) {
            var stdlibIndex = 0
            while (stdlibIndex < compilation.stdlibFunctions.size) {
                printStdlibFunctionDeclaration(compilation.stdlibFunctions[stdlibIndex])
                stdlibIndex = stdlibIndex + 1
            }
            printedStdlibFunctions = true
        }
        if (!printedMetadataFunctions && compilation.metadataFunctions.size > 0) {
            var metadataIndex = 0
            while (metadataIndex < compilation.metadataFunctions.size) {
                printMetadataFunctionDeclaration(compilation.metadataFunctions[metadataIndex])
                metadataIndex = metadataIndex + 1
            }
            printedMetadataFunctions = true
        }
        printModelBody(model, stdlibForFile)
        fileIndex = fileIndex + 1
    }
}

fun sourceStem(path: String): String {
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
    var dot = -1
    i = 0
    while (i < name.length) {
        if (name.substring(i, i + 1) == ".") {
            dot = i
        }
        i = i + 1
    }
    if (dot > 0) {
        return name.substring(0, dot)
    }
    return name
}

fun main(args: Array<String>) {
    var inputPaths = mutableListOf<String>()
    var compileReferencesArg: String? = null
    var birOutputPath: String? = null
    var birOutputDir: String? = null
    var experimentalIntake = false
    var directPeOutputPath: String? = null
    var argIndex = 0
    while (argIndex < args.size) {
        val arg = args[argIndex]
        if (arg == "--compile-refs") {
            if (argIndex + 1 >= args.size) {
                println("usage: Kolt.Semantic <file.kolt>... [--compile-refs <path;path;...>] [--emit-bir <out.bir.json> | --emit-bir-dir <dir>] [--experimental-intake] [--experimental-direct-pe <out.dll>]")
                Environment.ExitCode = 2
                return
            }
            compileReferencesArg = args[argIndex + 1]
            argIndex = argIndex + 2
        } else if (arg == "--emit-bir") {
            if (argIndex + 1 >= args.size) {
                println("usage: Kolt.Semantic <file.kolt>... [--compile-refs <path;path;...>] [--emit-bir <out.bir.json> | --emit-bir-dir <dir>] [--experimental-intake] [--experimental-direct-pe <out.dll>]")
                Environment.ExitCode = 2
                return
            }
            birOutputPath = args[argIndex + 1]
            argIndex = argIndex + 2
        } else if (arg == "--emit-bir-dir") {
            if (argIndex + 1 >= args.size) {
                println("usage: Kolt.Semantic <file.kolt>... [--compile-refs <path;path;...>] [--emit-bir <out.bir.json> | --emit-bir-dir <dir>] [--experimental-intake] [--experimental-direct-pe <out.dll>]")
                Environment.ExitCode = 2
                return
            }
            birOutputDir = args[argIndex + 1]
            argIndex = argIndex + 2
        } else if (arg == "--experimental-intake") {
            experimentalIntake = true
            argIndex = argIndex + 1
        } else if (arg == "--experimental-direct-pe") {
            if (argIndex + 1 >= args.size) {
                println("usage: Kolt.Semantic <file.kolt>... [--compile-refs <path;path;...>] [--emit-bir <out.bir.json> | --emit-bir-dir <dir>] [--experimental-intake] [--experimental-direct-pe <out.dll>]")
                Environment.ExitCode = 2
                return
            }
            directPeOutputPath = args[argIndex + 1]
            argIndex = argIndex + 2
        } else {
            inputPaths.add(arg)
            argIndex = argIndex + 1
        }
    }
    if (inputPaths.size == 0) {
        println("usage: Kolt.Semantic <file.kolt>... [--compile-refs <path;path;...>] [--emit-bir <out.bir.json> | --emit-bir-dir <dir>] [--experimental-intake] [--experimental-direct-pe <out.dll>]")
        Environment.ExitCode = 2
        return
    }
    if (birOutputPath != null && birOutputDir != null) {
        println("usage: Kolt.Semantic: --emit-bir and --emit-bir-dir cannot be combined")
        Environment.ExitCode = 2
        return
    }
    if (experimentalIntake && (birOutputPath != null || birOutputDir != null)) {
        println("usage: Kolt.Semantic: --experimental-intake cannot be combined with --emit-bir or --emit-bir-dir")
        Environment.ExitCode = 2
        return
    }
    if (experimentalIntake && directPeOutputPath != null) {
        println("usage: Kolt.Semantic: --experimental-intake and --experimental-direct-pe cannot be combined")
        Environment.ExitCode = 2
        return
    }
    if (directPeOutputPath != null && (birOutputPath != null || birOutputDir != null)) {
        println("usage: Kolt.Semantic: --experimental-direct-pe cannot be combined with --emit-bir or --emit-bir-dir")
        Environment.ExitCode = 2
        return
    }
    if (directPeOutputPath != null && directPeOutputPath.length == 0) {
        println("usage: Kolt.Semantic: --experimental-direct-pe requires an output path")
        Environment.ExitCode = 2
        return
    }
    if (birOutputPath != null && inputPaths.size > 1) {
        println("usage: Kolt.Semantic: --emit-bir requires a single source; use --emit-bir-dir for multiple sources")
        Environment.ExitCode = 2
        return
    }
    var compileReferencePaths = mutableListOf<String>()
    val refsText = compileReferencesArg
    if (refsText != null) {
        val parts = refsText.split(";")
        var partIndex = 0
        while (partIndex < parts.size) {
            if (parts[partIndex].length > 0) {
                compileReferencePaths.add(parts[partIndex])
            }
            partIndex = partIndex + 1
        }
    }
    var missingPath: String? = null
    var inputIndex = 0
    while (inputIndex < inputPaths.size) {
        if (!File.Exists(inputPaths[inputIndex])) {
            missingPath = inputPaths[inputIndex]
        }
        inputIndex = inputIndex + 1
    }
    val missing = missingPath
    if (missing != null) {
        println("DIAGNOSTIC id=KSE0000 severity=error span=0:0 location=" + missing + ":1:1 message=input file not found")
        println("RESULT bound=false diagnostics=1")
        Environment.ExitCode = 2
        return
    }
    var inputs = mutableListOf<SourceInput>()
    inputIndex = 0
    while (inputIndex < inputPaths.size) {
        val path = inputPaths[inputIndex]
        inputs.add(SourceInput(path, File.ReadAllText(path)))
        inputIndex = inputIndex + 1
    }
    if (experimentalIntake) {
        println("SELECTION route=experimental-intake explicit=true")
    }
    val directPePath = directPeOutputPath
    if (directPePath != null) {
        println("SELECTION route=experimental-direct-pe explicit=true output=" + directPePath)
    }
    val result = analyzeSources(inputs, compileReferencePaths)
    val compilation = result.compilation
    if (compilation == null || result.diagnostics.size > 0) {
        printDiagnostics(inputs, result.diagnostics)
        println("RESULT bound=false diagnostics=" + result.diagnostics.size.toString())
        Environment.ExitCode = 1
    } else if (experimentalIntake) {
        val processId = Environment.ProcessId
        val compilationIdentity = RuntimeHelpers.GetHashCode(compilation)
        println(
            "PROVENANCE producer=Kolt.Semantic.analyzeSources process=" + processId.toString() +
                " compilationObject=" + compilationIdentity.toString() +
                " files=" + compilation.files.size.toString()
        )
        val outcome = runExperimentalIntake(compilation, processId, compilationIdentity)
        if (outcome.succeeded) {
            println("OUTCOME route=experimental-intake outcome=consumed errors=0")
            println("RESULT route=experimental-intake bound=true consumed=true diagnostics=0")
            Environment.ExitCode = 0
        } else {
            println("OUTCOME route=experimental-intake outcome=explicit-failure errors=" + outcome.errorCount.toString())
            println("RESULT route=experimental-intake bound=true consumed=false experimental_errors=" + outcome.errorCount.toString())
            Environment.ExitCode = 1
        }
    } else if (directPePath != null) {
        val processId = Environment.ProcessId
        val compilationIdentity = RuntimeHelpers.GetHashCode(compilation)
        println(
            "PROVENANCE producer=Kolt.Semantic.analyzeSources process=" + processId.toString() +
                " compilationObject=" + compilationIdentity.toString() +
                " files=" + compilation.files.size.toString()
        )
        val outcome = runExperimentalDirectPe(
            compilation,
            processId,
            compilationIdentity,
            directPePath,
            compileReferencePaths
        )
        if (outcome.succeeded) {
            println("OUTCOME route=experimental-direct-pe outcome=emitted errors=0")
            println("RESULT route=experimental-direct-pe bound=true consumed=true emitted=true diagnostics=0")
            Environment.ExitCode = 0
        } else {
            println("OUTCOME route=experimental-direct-pe outcome=explicit-failure errors=" + outcome.errorCount.toString())
            println("RESULT route=experimental-direct-pe bound=true consumed=false experimental_errors=" + outcome.errorCount.toString())
            Environment.ExitCode = 1
        }
    } else {
        printCompilation(compilation)
        val outputPath = birOutputPath
        if (outputPath != null) {
            emitBir(compilation.files[0], outputPath)
        }
        val outputDir = birOutputDir
        if (outputDir != null) {
            Directory.CreateDirectory(outputDir)
            val usedStems = mutableListOf<String>()
            var fileIndex = 0
            while (fileIndex < compilation.files.size) {
                val model = compilation.files[fileIndex]
                var stem = sourceStem(model.sourcePath)
                if (stem.length == 0) {
                    stem = "file" + fileIndex.toString()
                }
                var candidateStem = stem
                var suffix = 1
                while (usedStems.contains(candidateStem)) {
                    suffix = suffix + 1
                    candidateStem = stem + "-" + suffix.toString()
                }
                usedStems.add(candidateStem)
                val path = outputDir + "/" + candidateStem + ".bir.json"
                emitBir(model, path)
                fileIndex = fileIndex + 1
            }
        }
        println("RESULT bound=true diagnostics=0")
        Environment.ExitCode = 0
    }
}
