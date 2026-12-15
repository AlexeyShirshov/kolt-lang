/*
 * Temporary explicit bound-model -> BIR bridge for #61 step 04/step 05/step 06/step 07/step 08.
 *
 * This file is the ONLY part of the Kolt semantic component that knows the BIR wire
 * vocabulary. The bound model (Kolt.Semantic.Model) and the metadata importer stay
 * independent of BIR/CIR. The bridge translates already-bound model facts into an
 * ordinary BIR document for the existing backend:
 *   - functions (with their source declaration identity), parameters, returns and
 *     primitive literal/name/call/binary expressions;
 *   - bound if/while statements and their blocks, initialized local variables and
 *     local/element assignments;
 *   - IntArray size/index reads and writes and IntArray construction carrying the exact
 *     declaration identity resolved by the core from target compile references;
 *   - calls to same-file functions carrying the exact source declaration identity
 *     (`declarationId`) resolved by the core, calls to separately compiled Kolt library
 *     and selected stdlib functions carrying the exact metadata carrier declaration
 *     identity resolved by the core, and calls to target CLR members carrying
 *     the exact already-selected CLR identity (`nativeMethodKey`);
 *   - flow facts already computed by the core (the structured if/while/return shape is
 *     copied verbatim; the bridge performs no reachability analysis).
 * It performs no semantic resolution and emits no physical lowering (that stays in
 * bir2cir) or IL (that stays in ilemit).
 */

package Kolt.Bridge

import Kolt.Semantic.BoundFile
import Kolt.Semantic.BoundFunction
import Kolt.Semantic.BoundStatement
import Kolt.Semantic.BoundReturn
import Kolt.Semantic.BoundIf
import Kolt.Semantic.BoundWhile
import Kolt.Semantic.BoundLocalDecl
import Kolt.Semantic.BoundLocalAssign
import Kolt.Semantic.BoundArraySet
import Kolt.Semantic.BoundExpressionStatement
import Kolt.Semantic.BoundExpression
import Kolt.Semantic.BoundNameReference
import Kolt.Semantic.BoundIntLiteral
import Kolt.Semantic.BoundBoolLiteral
import Kolt.Semantic.BoundCall
import Kolt.Semantic.BoundStdlibCall
import Kolt.Semantic.BoundMetadataCall
import Kolt.Semantic.BoundKotlinCall
import Kolt.Semantic.BoundBinary
import Kolt.Semantic.BoundUnary
import Kolt.Semantic.BoundIfExpression
import Kolt.Semantic.FirVariableSymbol
import Kolt.Semantic.BoundArrayGet
import Kolt.Semantic.BoundArraySize
import Kolt.Semantic.BoundIntArrayNew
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
    if (type.name == "IntArray") {
        return "{\"t\":\"fqn\",\"name\":\"kotlin.IntArray\"}"
    }
    if (type.name == "Any?") {
        return "{\"t\":\"nullable\",\"of\":{\"t\":\"fqn\",\"name\":\"kotlin.Any\"}}"
    }
    if (type.name == "Any") {
        return "{\"t\":\"fqn\",\"name\":\"kotlin.Any\"}"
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

// Serialization-only local-name allocation for the function currently being emitted
// (step 12): BIR locals are addressed by name, so when two distinct bound declarations
// in one function share a source name (shadowing), every declaration with that name is
// emitted under a span-unique name derived from its bound declaration identity spans.
// Functions without a name collision keep the plain source names unchanged. This maps
// already-bound declaration identities to emission names; it performs no resolution.
private var activeBirLocalNames: MutableMap<String, String> = mutableMapOf<String, String>()

private fun birNameFor(symbol: FirVariableSymbol): String {
    val mapped = activeBirLocalNames[symbol.declarationId]
    if (mapped != null) {
        return mapped
    }
    return symbol.name
}

private fun collectBirLocalSymbols(statements: List<BoundStatement>, result: MutableList<FirVariableSymbol>) {
    var i = 0
    while (i < statements.size) {
        val statement = statements[i]
        if (statement is BoundLocalDecl) {
            result.add(statement.symbol)
        } else if (statement is BoundIf) {
            collectBirLocalSymbols(statement.thenBody, result)
            val elseBody = statement.elseBody
            if (elseBody != null) {
                collectBirLocalSymbols(elseBody, result)
            }
        } else if (statement is BoundWhile) {
            collectBirLocalSymbols(statement.body, result)
        }
        i = i + 1
    }
}

private fun buildBirLocalNames(function: BoundFunction): MutableMap<String, String> {
    val symbols = mutableListOf<FirVariableSymbol>()
    var i = 0
    while (i < function.parameters.size) {
        symbols.add(function.parameters[i].symbol)
        i = i + 1
    }
    collectBirLocalSymbols(function.body, symbols)
    val result = mutableMapOf<String, String>()
    i = 0
    while (i < symbols.size) {
        val symbol = symbols[i]
        var collides = false
        var j = 0
        while (j < symbols.size) {
            if (symbols[j].name == symbol.name && symbols[j].declarationId != symbol.declarationId) {
                collides = true
            }
            j = j + 1
        }
        if (collides) {
            result[symbol.declarationId] = symbol.name + "_shadow_" + symbol.nameSpan.start.toString()
        } else {
            result[symbol.declarationId] = symbol.name
        }
        i = i + 1
    }
    return result
}

private fun birExpression(expression: BoundExpression, fileClass: String): String {
    if (expression is BoundNameReference) {
        return "{\"k\":\"local\",\"name\":" + adapterJsonString(birNameFor(expression.resolved)) +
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
    if (expression is BoundBinary) {
        // Short-circuit operators serialize to BIR conditional nodes (the legacy BIR form for
        // &&/||): the right operand is emitted only on the path that needs it, so its effects
        // are genuinely skipped. A binOp &&/|| would evaluate both sides in the backend.
        if (expression.operator == "&&") {
            return "{\"k\":\"cond\",\"type\":" + birLogicalType(expression.type) +
                ",\"cond\":" + birExpression(expression.left, fileClass) +
                ",\"then\":" + birExpression(expression.right, fileClass) +
                ",\"else\":{\"k\":\"const\",\"type\":{\"t\":\"fqn\",\"name\":\"kotlin.Boolean\"},\"value\":false}}"
        }
        if (expression.operator == "||") {
            return "{\"k\":\"cond\",\"type\":" + birLogicalType(expression.type) +
                ",\"cond\":" + birExpression(expression.left, fileClass) +
                ",\"then\":{\"k\":\"const\",\"type\":{\"t\":\"fqn\",\"name\":\"kotlin.Boolean\"},\"value\":true}" +
                ",\"else\":" + birExpression(expression.right, fileClass) + "}"
        }
        return "{\"k\":\"binOp\",\"op\":" + adapterJsonString(expression.operator) +
            ",\"lhs\":" + birExpression(expression.left, fileClass) +
            ",\"rhs\":" + birExpression(expression.right, fileClass) + "}"
    }
    if (expression is BoundUnary) {
        if (expression.operator == "+") {
            return birExpression(expression.operand, fileClass)
        }
        return "{\"k\":\"unaryOp\",\"op\":" + adapterJsonString(expression.operator) +
            ",\"e\":" + birExpression(expression.operand, fileClass) + "}"
    }
    if (expression is BoundIfExpression) {
        return "{\"k\":\"cond\",\"type\":" + birLogicalType(expression.type) +
            ",\"cond\":" + birExpression(expression.condition, fileClass) +
            ",\"then\":" + birExpression(expression.thenBranch, fileClass) +
            ",\"else\":" + birExpression(expression.elseBranch, fileClass) + "}"
    }
    if (expression is BoundArrayGet) {
        return "{\"k\":\"arrayGet\",\"array\":" + birExpression(expression.array, fileClass) +
            ",\"index\":" + birExpression(expression.index, fileClass) +
            ",\"elem\":{\"t\":\"fqn\",\"name\":\"kotlin.Int\"}}"
    }
    if (expression is BoundArraySize) {
        return "{\"k\":\"arrayLen\",\"array\":" + birExpression(expression.receiver, fileClass) + "}"
    }
    if (expression is BoundIntArrayNew) {
        return "{\"k\":\"new\",\"type\":{\"t\":\"fqn\",\"name\":\"kotlin.IntArray\"}" +
            ",\"argTypes\":[{\"t\":\"fqn\",\"name\":\"kotlin.Int\"}]" +
            ",\"args\":[" + birExpression(expression.sizeArgument, fileClass) + "]" +
            ",\"constructorDeclarationId\":" + adapterJsonString(expression.declarations.constructorDecl.declarationId) +
            ",\"memberSignature\":[{\"t\":\"fqn\",\"name\":\"kotlin.Int\"}]}"
    }
    if (expression is BoundKotlinCall) {
        val resolved = expression.resolved
        val targetFileClass = facadeName(resolved.sourcePath, resolved.packageName)
        var text = "{\"k\":\"callStatic\",\"owner\":{\"t\":\"fqn\",\"name\":" +
            adapterJsonString(targetFileClass) + "}" +
            ",\"method\":" + adapterJsonString(resolved.name) +
            ",\"declarationId\":" + adapterJsonString(resolved.declarationId) +
            ",\"sig\":["
        var i = 0
        while (i < resolved.parameters.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birLogicalType(resolved.parameters[i].type)
            i = i + 1
        }
        text = text + "],\"args\":["
        i = 0
        while (i < expression.arguments.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birExpression(expression.arguments[i], fileClass)
            i = i + 1
        }
        text = text + "],\"sty\":" + birLogicalType(expression.type) + "}"
        return text
    }
    if (expression is BoundStdlibCall) {
        val resolved = expression.resolved
        var text = "{\"k\":\"callStatic\",\"owner\":null" +
            ",\"method\":" + adapterJsonString(resolved.metadataName) +
            ",\"sig\":["
        var i = 0
        while (i < resolved.parameterTypes.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birLogicalType(resolved.parameterTypes[i])
            i = i + 1
        }
        text = text + "],\"args\":["
        i = 0
        while (i < expression.arguments.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birExpression(expression.arguments[i], fileClass)
            i = i + 1
        }
        text = text + "],\"declarationId\":" + adapterJsonString(resolved.declarationId) +
            ",\"sty\":" + birLogicalType(expression.type) + "}"
        return text
    }
    if (expression is BoundMetadataCall) {
        val resolved = expression.resolved
        var text = "{\"k\":\"callStatic\",\"owner\":null" +
            ",\"method\":" + adapterJsonString(resolved.metadataName) +
            ",\"sig\":["
        var i = 0
        while (i < resolved.parameterTypes.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birLogicalType(resolved.parameterTypes[i])
            i = i + 1
        }
        text = text + "],\"args\":["
        i = 0
        while (i < expression.arguments.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + birExpression(expression.arguments[i], fileClass)
            i = i + 1
        }
        text = text + "],\"declarationId\":" + adapterJsonString(resolved.declarationId) +
            ",\"sty\":" + birLogicalType(expression.type) + "}"
        return text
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
            text = text + birExpression(expression.arguments[i], fileClass)
            i = i + 1
        }
        text = text + "],\"nativeMethodKey\":" + adapterJsonString(resolved.clrDeclarationKey) +
            ",\"sty\":" + birLogicalType(expression.type) + "}"
        return text
    }
    return "{\"k\":\"const\",\"type\":{\"t\":\"fqn\",\"name\":\"kotlin.Unit\"},\"value\":null}"
}

private fun birStatements(statements: List<BoundStatement>, fileClass: String): String {
    var text = "["
    var i = 0
    while (i < statements.size) {
        if (i > 0) {
            text = text + ","
        }
        val statement = statements[i]
        if (statement is BoundReturn) {
            val value = statement.value
            if (value == null) {
                text = text + "{\"k\":\"return\"}"
            } else {
                text = text + "{\"k\":\"return\",\"value\":" + birExpression(value, fileClass) + "}"
            }
        } else if (statement is BoundIf) {
            text = text + "{\"k\":\"if\",\"branches\":[" +
                "{\"cond\":" + birExpression(statement.condition, fileClass) +
                ",\"body\":" + birStatements(statement.thenBody, fileClass) + "}"
            val elseBody = statement.elseBody
            if (elseBody != null) {
                text = text + ",{\"else\":true,\"body\":" + birStatements(elseBody, fileClass) + "}"
            }
            text = text + "]}"
        } else if (statement is BoundWhile) {
            text = text + "{\"k\":\"while\",\"cond\":" + birExpression(statement.condition, fileClass) +
                ",\"body\":" + birStatements(statement.body, fileClass) + "}"
        } else if (statement is BoundLocalDecl) {
            text = text + "{\"k\":\"var\",\"name\":" + adapterJsonString(birNameFor(statement.symbol)) +
                ",\"type\":" + birLogicalType(statement.symbol.type)
            val initializer = statement.initializer
            if (initializer != null) {
                text = text + ",\"init\":" + birExpression(initializer, fileClass)
            }
            text = text + "}"
        } else if (statement is BoundLocalAssign) {
            text = text + "{\"k\":\"setLocal\",\"name\":" + adapterJsonString(birNameFor(statement.target)) +
                ",\"value\":" + birExpression(statement.value, fileClass) + "}"
        } else if (statement is BoundArraySet) {
            text = text + "{\"k\":\"exprStmt\",\"expr\":{\"k\":\"arraySet\"" +
                ",\"array\":" + birExpression(statement.array, fileClass) +
                ",\"index\":" + birExpression(statement.index, fileClass) +
                ",\"value\":" + birExpression(statement.value, fileClass) +
                ",\"elem\":{\"t\":\"fqn\",\"name\":\"kotlin.Int\"}}}"
        } else if (statement is BoundExpressionStatement) {
            text = text + "{\"k\":\"exprStmt\",\"expr\":" +
                birExpression(statement.expression, fileClass) + "}"
        }
        i = i + 1
    }
    return text + "]"
}

private fun birFunction(function: BoundFunction, fileClass: String): String {
    activeBirLocalNames = buildBirLocalNames(function)
    val symbol = function.symbol
    var text = "{\"name\":" + adapterJsonString(symbol.name) +
        ",\"declarationId\":" + adapterJsonString(symbol.declarationId) +
        ",\"static\":true,\"override\":false,\"virtual\":false,\"vis\":\"public\"" +
        ",\"params\":["
    var i = 0
    while (i < function.parameters.size) {
        if (i > 0) {
            text = text + ","
        }
        val parameter = function.parameters[i].symbol
        text = text + "{\"name\":" + adapterJsonString(birNameFor(parameter)) +
            ",\"type\":" + birLogicalType(parameter.type) + "}"
        i = i + 1
    }
    text = text + "],\"ret\":" + birLogicalType(symbol.returnType) +
        ",\"body\":" + birStatements(function.body, fileClass)
    if (symbol.name == "main" && function.parameters.size == 0 && symbol.returnType.name == "Unit") {
        text = text + ",\"entryPoint\":true"
    }
    text = text + "}"
    activeBirLocalNames = mutableMapOf<String, String>()
    return text
}

fun emitBir(model: BoundFile, outputPath: String) {
    val fileClass = facadeName(model.sourcePath, model.packageName)
    var text = "{\"fileClass\":" + adapterJsonString(fileClass) + ",\"fields\":[],\"methods\":["
    var i = 0
    while (i < model.functions.size) {
        if (i > 0) {
            text = text + ","
        }
        text = text + birFunction(model.functions[i], fileClass)
        i = i + 1
    }
    text = text + "],\"properties\":[],\"types\":[],\"refTypes\":[],\"typeAliases\":[]}"
    File.WriteAllText(outputPath, text)
}
