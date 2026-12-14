/*
 * Temporary explicit bound-model -> BIR bridge for #61 step 04.
 *
 * This file is the ONLY part of the Kolt semantic component that knows the BIR wire
 * vocabulary. The bound model (Kolt.Semantic.Model) and the metadata importer stay
 * independent of BIR/CIR. The bridge translates already-bound model facts into an
 * ordinary BIR document for the existing backend:
 *   - functions, parameters, returns and primitive literal/name/call expressions;
 *   - for each bound CLR call the exact already-selected CLR identity: owner type and
 *     assembly, method name, logical signature, and the portable CLR declaration key
 *     (`nativeMethodKey`) that lets bir2cir locate the exact MethodDef without choosing
 *     an overload again.
 * It performs no semantic resolution and emits no physical lowering (that stays in
 * bir2cir) or IL (that stays in ilemit).
 */

package Kolt.Bridge

import Kolt.Semantic.BoundFile
import Kolt.Semantic.BoundFunction
import Kolt.Semantic.BoundReturn
import Kolt.Semantic.BoundExpression
import Kolt.Semantic.BoundNameReference
import Kolt.Semantic.BoundIntLiteral
import Kolt.Semantic.BoundBoolLiteral
import Kolt.Semantic.BoundCall
import Kolt.Semantic.LogicalType
import System.IO.File

private fun adapterJsonString(text: String): String {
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

private fun birLogicalType(type: LogicalType): String {
    if (type.name == "Int") {
        return "{\"t\":\"fqn\",\"name\":\"kotlin.Int\"}"
    }
    if (type.name == "Boolean") {
        return "{\"t\":\"fqn\",\"name\":\"kotlin.Boolean\"}"
    }
    return "{\"t\":\"fqn\",\"name\":\"kotlin.Unit\"}"
}

private fun isIdentifierPart(ch: Char): Boolean {
    return (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') ||
        (ch >= '0' && ch <= '9') || ch == '_'
}

private fun upperChar(ch: Char): String {
    val lower = "abcdefghijklmnopqrstuvwxyz"
    val upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    var i = 0
    while (i < lower.length) {
        if (ch == lower.substring(i, i + 1)[0]) {
            return upper.substring(i, i + 1)
        }
        i = i + 1
    }
    return ch.toString()
}

private fun sourceBaseName(path: String): String {
    var slash = -1
    var i = 0
    while (i < path.length) {
        if (path.substring(i, i + 1) == "/" || path.substring(i, i + 1) == "\\") {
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

private fun facadeName(sourcePath: String, packageName: String?): String {
    val base = sourceBaseName(sourcePath)
    var simple = ""
    var capitalizeNext = true
    var i = 0
    while (i < base.length) {
        val ch = base.substring(i, i + 1)[0]
        if (isIdentifierPart(ch)) {
            if (capitalizeNext && ch >= 'a' && ch <= 'z') {
                simple = simple + upperChar(ch)
            } else {
                simple = simple + ch.toString()
            }
            capitalizeNext = false
        } else {
            capitalizeNext = true
        }
        i = i + 1
    }
    if (simple.length == 0) {
        simple = "File"
    } else if (simple.substring(0, 1)[0] >= 'a' && simple.substring(0, 1)[0] <= 'z') {
        simple = upperChar(simple.substring(0, 1)[0]) + simple.substring(1, simple.length)
    }
    var suffix = "Kt"
    if (simple.length >= 2) {
        val tail = simple.substring(simple.length - 2, simple.length)
        if (tail == "Kt") {
            suffix = ""
        }
    }
    val facade = simple + suffix
    if (packageName != null && packageName.length > 0) {
        return packageName + "." + facade
    }
    return facade
}

private fun birExpression(expression: BoundExpression): String {
    if (expression is BoundNameReference) {
        return "{\"k\":\"local\",\"name\":" + adapterJsonString(expression.name) +
            ",\"sty\":" + birLogicalType(expression.type) + "}"
    }
    if (expression is BoundIntLiteral) {
        return "{\"k\":\"const\",\"type\":" + birLogicalType(expression.type) +
            ",\"value\":" + expression.value.toString() + "}"
    }
    if (expression is BoundBoolLiteral) {
        val literal = if (expression.value) "true" else "false"
        return "{\"k\":\"const\",\"type\":" + birLogicalType(expression.type) +
            ",\"value\":" + literal + "}"
    }
    if (expression is BoundCall) {
        val resolved = expression.resolved
        var text = "{\"k\":\"callStatic\",\"ownerType\":{\"t\":\"fqn\",\"name\":" +
            adapterJsonString(resolved.owner) +
            ",\"assembly\":" + adapterJsonString(resolved.assemblyName) + "}" +
            ",\"method\":" + adapterJsonString(resolved.methodName) +
            ",\"sig\":["
        var i = 0
        while (i < resolved.argumentTypes.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birLogicalType(resolved.argumentTypes[i])
            i = i + 1
        }
        text = text + "],\"argTypes\":["
        i = 0
        while (i < resolved.argumentTypes.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birLogicalType(resolved.argumentTypes[i])
            i = i + 1
        }
        text = text + "],\"ret\":" + birLogicalType(resolved.returnType) + ",\"args\":["
        i = 0
        while (i < expression.arguments.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birExpression(expression.arguments[i])
            i = i + 1
        }
        text = text + "],\"nativeMethodKey\":" + adapterJsonString(resolved.clrDeclarationKey) +
            ",\"sty\":" + birLogicalType(expression.type) + "}"
        return text
    }
    return "{\"k\":\"const\",\"type\":{\"t\":\"fqn\",\"name\":\"kotlin.Unit\"},\"value\":null}"
}

private fun birReturn(boundReturn: BoundReturn): String {
    val value = boundReturn.value
    if (value == null) {
        return "{\"k\":\"return\"}"
    }
    return "{\"k\":\"return\",\"value\":" + birExpression(value) + "}"
}

private fun birFunction(function: BoundFunction): String {
    val symbol = function.symbol
    var text = "{\"name\":" + adapterJsonString(symbol.name) +
        ",\"static\":true,\"override\":false,\"virtual\":false,\"vis\":\"public\"" +
        ",\"params\":["
    var i = 0
    while (i < function.parameters.size) {
        if (i > 0) {
            text = text + ","
        }
        val parameter = function.parameters[i].symbol
        text = text + "{\"name\":" + adapterJsonString(parameter.name) +
            ",\"type\":" + birLogicalType(parameter.type) + "}"
        i = i + 1
    }
    text = text + "],\"ret\":" + birLogicalType(symbol.returnType) + ",\"body\":["
    i = 0
    while (i < function.returns.size) {
        if (i > 0) {
            text = text + ","
        }
        text = text + birReturn(function.returns[i])
        i = i + 1
    }
    return text + "]}"
}

fun emitBir(model: BoundFile, outputPath: String) {
    val fileClass = facadeName(model.sourcePath, model.packageName)
    var text = "{\"fileClass\":" + adapterJsonString(fileClass) + ",\"fields\":[],\"methods\":["
    var i = 0
    while (i < model.functions.size) {
        if (i > 0) {
            text = text + ","
        }
        text = text + birFunction(model.functions[i])
        i = i + 1
    }
    text = text + "],\"properties\":[],\"types\":[],\"refTypes\":[],\"typeAliases\":[]}"
    File.WriteAllText(outputPath, text)
}
