/*
 * Command-line adapter for the Kolt-authored semantic core (bounded #61 step-02 slice).
 * Reads one authored .kolt file, binds the #59 typed AST and prints the bound model
 * (exit 0) or source-located diagnostics and a refusal (exit 1). No legacy frontend,
 * Java, BIR or CIL path participates in this execution.
 */

package Kolt.Semantic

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
            }
            returnIndex = returnIndex + 1
        }
        functionIndex = functionIndex + 1
    }
}

fun main(args: Array<String>) {
    if (args.size != 1) {
        println("usage: Kolt.Semantic <file.kolt>")
        Environment.ExitCode = 2
        return
    }
    val path = args[0]
    if (!File.Exists(path)) {
        println("DIAGNOSTIC id=KSE0000 severity=error span=0:0 location=" + path + ":1:1 message=input file not found")
        println("RESULT bound=false diagnostics=1")
        Environment.ExitCode = 2
        return
    }
    val source = File.ReadAllText(path)
    val result = analyzeSource(path, source)
    val model = result.model
    if (model == null || result.diagnostics.size > 0) {
        printDiagnostics(source, result.diagnostics)
        println("RESULT bound=false diagnostics=" + result.diagnostics.size.toString())
        Environment.ExitCode = 1
    } else {
        printModel(model)
        println("RESULT bound=true diagnostics=0")
        Environment.ExitCode = 0
    }
}
