/*
 * Command-line adapter for the Kolt-authored semantic core (bounded #61 step-02/step-03/step-04 slices).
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

fun printCall(call: BoundCall, ownerFunctionId: String) {
    val resolved = call.resolved
    var argumentTypes = "-"
    if (resolved.argumentTypes.size > 0) {
        argumentTypes = ""
        var typeIndex = 0
        while (typeIndex < resolved.argumentTypes.size) {
            if (typeIndex > 0) {
                argumentTypes = argumentTypes + ","
            }
            argumentTypes = argumentTypes + resolved.argumentTypes[typeIndex].name
            typeIndex = typeIndex + 1
        }
    }
    println(
        "CALL owner=" + ownerFunctionId +
            " span=" + formatSpan(call.span) +
            " callee=" + call.calleeName +
            " signature=\"" + resolved.logicalSignature() + "\"" +
            " clrAssembly=" + resolved.assemblyName +
            " clrAssemblyVersion=" + resolved.assemblyVersion +
            " clrOwner=" + resolved.owner +
            " clrSignature=\"" + resolved.clrSignature() + "\"" +
            " argTypes=" + argumentTypes
    )
    var argumentIndex = 0
    while (argumentIndex < call.arguments.size) {
        val argument = call.arguments[argumentIndex]
        val prefix = "ARG owner=" + ownerFunctionId +
            " callSpan=" + formatSpan(call.span) +
            " index=" + argumentIndex.toString() +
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
            println(prefix + " kind=bool literal=" + argument.value.toString())
        }
        argumentIndex = argumentIndex + 1
    }
}

fun printModel(model: BoundFile) {
    val packageName = model.packageName
    val packageText = if (packageName != null) packageName else "-"
    println("MODEL path=" + model.sourcePath + " package=" + packageText)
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
                " returnTypeSpan=" + formatSpan(symbol.returnTypeSpan)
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
        var returnIndex = 0
        while (returnIndex < boundFunction.returns.size) {
            val boundReturn = boundFunction.returns[returnIndex]
            val value = boundReturn.value
            if (value == null) {
                println(
                    "RETURN owner=" + symbol.declarationId +
                        " span=" + formatSpan(boundReturn.span) +
                        " valueKind=unit valueSpan=- valueType=Unit"
                )
            } else if (value is BoundNameReference) {
                println(
                    "RETURN owner=" + symbol.declarationId +
                        " span=" + formatSpan(boundReturn.span) +
                        " valueKind=name valueSpan=" + formatSpan(value.span) +
                        " valueType=" + value.type.name
                )
                println(
                    "REF name=" + value.name +
                        " decl=" + value.resolved.declarationId +
                        " kind=parameter owner=" + value.ownerFunctionId +
                        " span=" + formatSpan(value.span) +
                        " type=" + value.type.name
                )
            } else if (value is BoundIntLiteral) {
                println(
                    "RETURN owner=" + symbol.declarationId +
                        " span=" + formatSpan(boundReturn.span) +
                        " valueKind=int valueSpan=" + formatSpan(value.span) +
                        " valueType=" + value.type.name +
                        " literal=" + value.value.toString()
                )
            } else if (value is BoundBoolLiteral) {
                println(
                    "RETURN owner=" + symbol.declarationId +
                        " span=" + formatSpan(boundReturn.span) +
                        " valueKind=bool valueSpan=" + formatSpan(value.span) +
                        " valueType=" + value.type.name +
                        " literal=" + value.value.toString()
                )
            } else if (value is BoundCall) {
                println(
                    "RETURN owner=" + symbol.declarationId +
                        " span=" + formatSpan(boundReturn.span) +
                        " valueKind=call valueSpan=" + formatSpan(value.span) +
                        " valueType=" + value.type.name
                )
                printCall(value, symbol.declarationId)
            }
            returnIndex = returnIndex + 1
        }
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
