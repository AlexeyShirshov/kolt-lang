/*
 * Command-line adapter for the Kolt-authored semantic core (bounded #61 step-02/step-03/step-05/step-06 slices).
 * Reads one authored .kolt file and optionally an explicit target compile-reference list, binds
 * the #59 typed AST and prints the bound model (exit 0) or source-located diagnostics and a
 * refusal (exit 1). With the explicit `--emit-bir <path>` selection it also asks the temporary
 * bridge to write BIR from the completed bound model; nothing is written on refusal. No legacy
 * frontend, Java, BIR semantic resolution or CIL path participates in this execution.
 */

package Kolt.Semantic

import Kolt.Bridge.emitBir
import System.Environment
import System.IO.File

fun formatSpan(span: SourceSpan): String {
    return span.start.toString() + ":" + span.length.toString()
}

fun boolText(value: Boolean): String {
    if (value) {
        return "true"
    }
    return "false"
}

fun printDiagnostics(source: String, diagnostics: List<SemanticDiagnostic>) {
    val lineIndex = SourceLineIndex(source)
    var i = 0
    while (i < diagnostics.size) {
        val diagnostic = diagnostics[i]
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
    } else if (argument is BoundKotlinCall) {
        println(prefix + " kind=kotlin_call")
        printExpressionDetails(argument, ownerFunctionId)
    } else if (argument is BoundCall) {
        println(prefix + " kind=clr_call")
        printCall(argument, ownerFunctionId)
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
    } else if (expression is BoundKotlinCall) {
        printKotlinCall(expression, ownerFunctionId)
    } else if (expression is BoundBinary) {
        printBinary(expression, ownerFunctionId)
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
    } else if (value is BoundBinary) {
        println(
            "RETURN" + spanText +
                " valueKind=binary valueSpan=" + formatSpan(value.span) +
                " valueType=" + value.type.name
        )
        printBinary(value, ownerFunctionId)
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
        }
        i = i + 1
    }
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
    println(
        "LOCAL owner=" + ownerFunctionId +
            " name=" + symbol.name +
            " mutable=" + boolText(symbol.isMutable) +
            " type=" + symbol.type.name +
            " decl=" + symbol.declarationId +
            " span=" + formatSpan(statement.span) +
            " nameSpan=" + formatSpan(symbol.nameSpan) +
            " typeSpan=" + typeSpanText +
            " initSpan=" + formatSpan(statement.initializerSpan) +
            " initType=" + statement.initializer.type.name
    )
    printExpressionDetails(statement.initializer, ownerFunctionId)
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

fun printModel(model: BoundFile) {
    val packageName = model.packageName
    val packageText = if (packageName != null) packageName else "-"
    println("MODEL path=" + model.sourcePath + " package=" + packageText)
    val intArray = model.intArrayDeclarations
    if (intArray != null) {
        println(
            "STDLIB type=" + intArray.owner +
                " assembly=" + intArray.assemblyName +
                " assemblyVersion=" + intArray.assemblyVersion +
                " sourcePath=" + intArray.sourcePath +
                " typeDecl=" + intArray.typeDeclarationId +
                " ctorDecl=" + intArray.constructorDecl.declarationId +
                " sizeGetterDecl=" + intArray.sizeGetterDecl.declarationId +
                " getDecl=" + intArray.getDecl.declarationId +
                " setDecl=" + intArray.setDecl.declarationId
        )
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

fun main(args: Array<String>) {
    var inputPath: String? = null
    var compileReferencesArg: String? = null
    var birOutputPath: String? = null
    var argIndex = 0
    while (argIndex < args.size) {
        val arg = args[argIndex]
        if (arg == "--compile-refs") {
            if (argIndex + 1 >= args.size) {
                println("usage: Kolt.Semantic <file.kolt> [--compile-refs <path;path;...>] [--emit-bir <out.bir.json>]")
                Environment.ExitCode = 2
                return
            }
            compileReferencesArg = args[argIndex + 1]
            argIndex = argIndex + 2
        } else if (arg == "--emit-bir") {
            if (argIndex + 1 >= args.size) {
                println("usage: Kolt.Semantic <file.kolt> [--compile-refs <path;path;...>] [--emit-bir <out.bir.json>]")
                Environment.ExitCode = 2
                return
            }
            birOutputPath = args[argIndex + 1]
            argIndex = argIndex + 2
        } else if (inputPath == null) {
            inputPath = arg
            argIndex = argIndex + 1
        } else {
            println("usage: Kolt.Semantic <file.kolt> [--compile-refs <path;path;...>] [--emit-bir <out.bir.json>]")
            Environment.ExitCode = 2
            return
        }
    }
    if (inputPath == null) {
        println("usage: Kolt.Semantic <file.kolt> [--compile-refs <path;path;...>] [--emit-bir <out.bir.json>]")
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
    val path = inputPath
    if (!File.Exists(path)) {
        println("DIAGNOSTIC id=KSE0000 severity=error span=0:0 location=" + path + ":1:1 message=input file not found")
        println("RESULT bound=false diagnostics=1")
        Environment.ExitCode = 2
        return
    }
    val source = File.ReadAllText(path)
    val result = analyzeSource(path, source, compileReferencePaths)
    val model = result.model
    if (model == null || result.diagnostics.size > 0) {
        printDiagnostics(source, result.diagnostics)
        println("RESULT bound=false diagnostics=" + result.diagnostics.size.toString())
        Environment.ExitCode = 1
    } else {
        printModel(model)
        val outputPath = birOutputPath
        if (outputPath != null) {
            emitBir(model, outputPath)
        }
        println("RESULT bound=true diagnostics=0")
        Environment.ExitCode = 0
    }
}
