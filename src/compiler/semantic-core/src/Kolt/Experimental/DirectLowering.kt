/*
 * Direct in-process CLR lowering slice for the issue-93 Step S3 experiment.
 *
 * Consumes the live #61 typed bound model and its computed control-flow facts in the same
 * .NET process and produces an in-memory lowered program (physical CLR primitives, facade
 * types, method rows, local slots and a small flat CIL-shaped instruction stream). It
 * performs no semantic resolution, overload selection or rebinding: every call uses the
 * already-bound declaration identity and exact parameter/return types. It does not build
 * BIR/CIR types or serialized documents, does not invoke BirAdapter/bir2cir/ilemit or any
 * legacy executable, and does not read cached output. The separate direct PE emitter maps
 * this lowered program mechanically to metadata and CIL/PE bytes.
 *
 * Supported scope includes the bounded pure-source primitive slice and the #61 IntArray
 * allocation/size/index operations represented by exact bound facts. Imports, foreign
 * calls/declarations, multiple files and unsupported types fail explicitly.
 */

package Kolt.Experimental

import Kolt.Semantic.BoundCompilation
import Kolt.Semantic.BoundFile
import Kolt.Semantic.BoundFunction
import Kolt.Semantic.BoundParameter
import Kolt.Semantic.BoundStatement
import Kolt.Semantic.BoundReturn
import Kolt.Semantic.BoundIf
import Kolt.Semantic.BoundWhile
import Kolt.Semantic.BoundLocalDecl
import Kolt.Semantic.BoundLocalAssign
import Kolt.Semantic.BoundExpressionStatement
import Kolt.Semantic.BoundArraySet
import Kolt.Semantic.BoundExpression
import Kolt.Semantic.BoundNameReference
import Kolt.Semantic.BoundIntLiteral
import Kolt.Semantic.BoundBoolLiteral
import Kolt.Semantic.BoundKotlinCall
import Kolt.Semantic.BoundBinary
import Kolt.Semantic.BoundUnary
import Kolt.Semantic.BoundIfExpression
import Kolt.Semantic.BoundCall
import Kolt.Semantic.BoundStdlibCall
import Kolt.Semantic.BoundMetadataCall
import Kolt.Semantic.BoundArrayGet
import Kolt.Semantic.BoundArraySize
import Kolt.Semantic.BoundIntArrayNew
import Kolt.Semantic.LogicalType
import Kolt.Semantic.SourceSpan
import Kolt.Semantic.blockMayCompleteNormally
import System.Convert

class DirectBuildState(val route: String) {
    var errors: Int = 0
    var unsupported: Int = 0
    var incomplete: Int = 0
    var intArrayOwner: String? = null
    var intArrayConstructorId: String? = null
    var intArraySizeId: String? = null
    var intArrayGetId: String? = null
    var intArraySetId: String? = null
}

class DirectLoweredType(
    val facadeName: String,
    val sourcePath: String,
    val packageName: String?
)

class DirectLoweredInstruction(
    val kind: String,
    val intValue: Int,
    val textValue: String
)

class DirectLoweredFunction(
    val declarationId: String,
    val sourceName: String,
    val logicalSignature: String,
    val typeIndex: Int,
    val methodRow: Int,
    val parameterNames: List<String>,
    val parameterIds: List<String>,
    val parameterTypes: List<String>,
    val returnType: String,
    val localTypes: List<String>,
    val labelCount: Int,
    val instructions: List<DirectLoweredInstruction>,
    val entryPoint: Boolean,
    val flowCanCompleteNormally: Boolean
)

class DirectLoweredProgram(
    val assemblyName: String,
    val types: List<DirectLoweredType>,
    val functions: List<DirectLoweredFunction>,
    val entryMethodRow: Int
)

class DirectFunctionTarget(
    val declarationId: String,
    val typeIndex: Int,
    val methodRow: Int,
    val parameterNames: List<String>,
    val parameterIds: List<String>,
    val parameterTypes: List<String>,
    val returnType: String
)

class DirectLoweringContext(
    val state: DirectBuildState,
    val target: DirectFunctionTarget,
    val targets: MutableMap<String, DirectFunctionTarget>,
    val parameterIds: MutableMap<String, Int>,
    val localIds: MutableMap<String, Int>,
    val localTypes: MutableList<String>,
    val instructions: MutableList<DirectLoweredInstruction>,
    var nextLabel: Int
)

fun directBoolText(value: Boolean): String {
    if (value) {
        return "true"
    }
    return "false"
}

fun directSpanText(span: SourceSpan): String {
    return span.start.toString() + ":" + span.length.toString()
}

fun directUnsupported(
    state: DirectBuildState,
    kind: String,
    spanText: String,
    message: String
): Boolean {
    state.errors = state.errors + 1
    state.unsupported = state.unsupported + 1
    println(
        "EXPERIMENTAL_UNSUPPORTED kind=" + kind +
            " span=" + spanText +
            " message=" + message
    )
    return false
}

fun directIncomplete(
    state: DirectBuildState,
    kind: String,
    message: String
): Boolean {
    state.errors = state.errors + 1
    state.incomplete = state.incomplete + 1
    println(
        "EXPERIMENTAL_INCOMPLETE kind=" + kind +
            " message=" + message
    )
    return false
}

private fun directIsIdentifierPart(ch: Char): Boolean {
    return (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') ||
        (ch >= '0' && ch <= '9') || ch == '_'
}

private fun directUpperChar(ch: Char): String {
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

private fun directSourceBaseName(path: String): String {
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

private fun directFacadeName(sourcePath: String, packageName: String?): String {
    val base = directSourceBaseName(sourcePath)
    var simple = ""
    var capitalizeNext = true
    var i = 0
    while (i < base.length) {
        val ch = base.substring(i, i + 1)[0]
        if (directIsIdentifierPart(ch)) {
            if (capitalizeNext && ch >= 'a' && ch <= 'z') {
                simple = simple + directUpperChar(ch)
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
        simple = directUpperChar(simple.substring(0, 1)[0]) + simple.substring(1, simple.length)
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

private fun directLowerReturnType(type: LogicalType): String? {
    val name = type.name
    if (name == "Int") {
        return "Int"
    }
    if (name == "Boolean") {
        return "Boolean"
    }
    if (name == "Unit") {
        return "Unit"
    }
    return null
}

private fun directLowerValueType(type: LogicalType): String? {
    val name = type.name
    if (name == "Int") {
        return "Int"
    }
    if (name == "Boolean") {
        return "Boolean"
    }
    if (name == "IntArray") {
        return "IntArray"
    }
    return null
}

private fun directRequireValueType(
    state: DirectBuildState,
    type: LogicalType,
    context: String,
    spanText: String
): String? {
    val lowered = directLowerValueType(type)
    if (lowered == null) {
        directUnsupported(
            state,
            "type",
            spanText,
            "context=" + context + " type=" + type.name + " message=only Int/Boolean are supported in the direct slice"
        )
        return null
    }
    return lowered
}

private fun directEmit(context: DirectLoweringContext, kind: String, intValue: Int, textValue: String) {
    context.instructions.add(DirectLoweredInstruction(kind, intValue, textValue))
}

private fun directNewLabel(context: DirectLoweringContext): Int {
    val label = context.nextLabel
    context.nextLabel = label + 1
    return label
}

private fun directLowerExpression(context: DirectLoweringContext, expression: BoundExpression): Boolean {
    val state = context.state
    if (expression is BoundNameReference) {
        val expressionType = directLowerValueType(expression.type)
        if (expressionType == null) {
            return directUnsupported(state, "type", directSpanText(expression.span),
                "context=name-ref type=" + expression.type.name)
        }
        val resolved = expression.resolved
        val resolvedType = directLowerValueType(resolved.type)
        if (resolvedType == null) {
            return directUnsupported(state, "type", directSpanText(expression.span),
                "context=name-ref-resolved type=" + resolved.type.name)
        }
        if (resolvedType != expressionType) {
            return directIncomplete(
                state,
                "type-mismatch",
                "name-ref=" + expression.name + " resolved=" + resolvedType + " expression=" + expressionType
            )
        }
        val parameterIndex = context.parameterIds[resolved.declarationId]
        if (parameterIndex != null) {
            directEmit(context, "ldarg", parameterIndex, "")
            return true
        }
        val localSlot = context.localIds[resolved.declarationId]
        if (localSlot != null) {
            directEmit(context, "ldloc", localSlot, "")
            return true
        }
        return directIncomplete(
            state,
            "unknown-reference",
            "name=" + expression.name + " decl=" + resolved.declarationId
        )
    }
    if (expression is BoundIntLiteral) {
        val value = expression.value
        if (value > 2147483647L || value < -2147483648L) {
            return directUnsupported(
                state,
                "int_literal_range",
                directSpanText(expression.span),
                "value=" + value.toString() + " outside Int32 in the direct slice"
            )
        }
        directEmit(context, "ldc_i4", Convert.ToInt32(value), "")
        return true
    }
    if (expression is BoundBoolLiteral) {
        if (expression.value) {
            directEmit(context, "ldc_i4", 1, "")
        } else {
            directEmit(context, "ldc_i4", 0, "")
        }
        return true
    }
    if (expression is BoundKotlinCall) {
        var expressionType = "Unit"
        if (expression.type.name != "Unit") {
            val loweredType = directRequireValueType(
                state,
                expression.type,
                "kotlin-call",
                directSpanText(expression.span)
            )
            if (loweredType == null) {
                return false
            }
            expressionType = loweredType
        }
        val resolved = expression.resolved
        if (resolved.returnType.name != expression.type.name) {
            return directIncomplete(
                state,
                "type-mismatch",
                "kotlin-call callee=" + expression.calleeName + " resolvedReturn=" + resolved.returnType.name +
                    " expression=" + expression.type.name
            )
        }
        if (!directLowerCall(context, expression, expressionType)) {
            return false
        }
        return true
    }
    if (expression is BoundBinary) {
        val resultType = directRequireValueType(
            state,
            expression.type,
            "binary",
            directSpanText(expression.span)
        )
        if (resultType == null) {
            return false
        }
        val leftType = directLowerValueType(expression.left.type)
        val rightType = directLowerValueType(expression.right.type)
        if (leftType == null || rightType == null) {
            return directUnsupported(
                state,
                "type",
                directSpanText(expression.span),
                "context=binary-operand op=" + expression.operator + " result=" + resultType
            )
        }
        val operator = expression.operator
        if (operator == "+" || operator == "-" || operator == "*" || operator == "/" || operator == "%") {
            if (leftType != "Int" || rightType != "Int" || resultType != "Int") {
                return directUnsupported(
                    state,
                    "binary_operator",
                    directSpanText(expression.span),
                    "operator=" + operator + " lhs=" + leftType + " rhs=" + rightType + " result=" + resultType
                )
            }
            if (!directLowerExpression(context, expression.left)) {
                return false
            }
            if (!directLowerExpression(context, expression.right)) {
                return false
            }
            if (operator == "+") {
                directEmit(context, "add", 0, "")
            } else if (operator == "-") {
                directEmit(context, "sub", 0, "")
            } else if (operator == "*") {
                directEmit(context, "mul", 0, "")
            } else if (operator == "/") {
                directEmit(context, "div", 0, "")
            } else {
                directEmit(context, "rem", 0, "")
            }
            return true
        }
        if (operator == "&&" || operator == "||") {
            if (leftType != "Boolean" || rightType != "Boolean" || resultType != "Boolean") {
                return directUnsupported(
                    state,
                    "binary_operator",
                    directSpanText(expression.span),
                    "operator=" + operator + " lhs=" + leftType + " rhs=" + rightType + " result=" + resultType
                )
            }
            if (operator == "&&") {
                val falseLabel = directNewLabel(context)
                val endLabel = directNewLabel(context)
                if (!directLowerExpression(context, expression.left)) {
                    return false
                }
                directEmit(context, "brfalse", falseLabel, "")
                if (!directLowerExpression(context, expression.right)) {
                    return false
                }
                directEmit(context, "br", endLabel, "")
                directEmit(context, "mark", falseLabel, "")
                directEmit(context, "ldc_i4", 0, "")
                directEmit(context, "mark", endLabel, "")
                return true
            }
            val trueLabel = directNewLabel(context)
            val endLabel = directNewLabel(context)
            if (!directLowerExpression(context, expression.left)) {
                return false
            }
            directEmit(context, "brtrue", trueLabel, "")
            if (!directLowerExpression(context, expression.right)) {
                return false
            }
            directEmit(context, "br", endLabel, "")
            directEmit(context, "mark", trueLabel, "")
            directEmit(context, "ldc_i4", 1, "")
            directEmit(context, "mark", endLabel, "")
            return true
        }
        if (operator == "<" || operator == "<=" || operator == ">" || operator == ">=") {
            if (leftType != "Int" || rightType != "Int" || resultType != "Boolean") {
                return directUnsupported(
                    state,
                    "binary_operator",
                    directSpanText(expression.span),
                    "operator=" + operator + " lhs=" + leftType + " rhs=" + rightType + " result=" + resultType
                )
            }
            if (!directLowerExpression(context, expression.left)) {
                return false
            }
            if (!directLowerExpression(context, expression.right)) {
                return false
            }
            if (operator == "<") {
                directEmit(context, "clt", 0, "")
            } else if (operator == ">") {
                directEmit(context, "cgt", 0, "")
            } else if (operator == "<=") {
                directEmit(context, "cgt", 0, "")
                directEmit(context, "ldc_i4", 0, "")
                directEmit(context, "ceq", 0, "")
            } else {
                directEmit(context, "clt", 0, "")
                directEmit(context, "ldc_i4", 0, "")
                directEmit(context, "ceq", 0, "")
            }
            return true
        }
        if (operator == "==" || operator == "!=") {
            if (leftType != rightType || resultType != "Boolean") {
                return directUnsupported(
                    state,
                    "binary_operator",
                    directSpanText(expression.span),
                    "operator=" + operator + " lhs=" + leftType + " rhs=" + rightType + " result=" + resultType
                )
            }
            if (!directLowerExpression(context, expression.left)) {
                return false
            }
            if (!directLowerExpression(context, expression.right)) {
                return false
            }
            directEmit(context, "ceq", 0, "")
            if (operator == "!=") {
                directEmit(context, "ldc_i4", 0, "")
                directEmit(context, "ceq", 0, "")
            }
            return true
        }
        return directUnsupported(
            state,
            "binary_operator",
            directSpanText(expression.span),
            "operator=" + operator + " is outside the direct slice"
        )
    }
    if (expression is BoundUnary) {
        val resultType = directRequireValueType(
            state,
            expression.type,
            "unary",
            directSpanText(expression.span)
        )
        if (resultType == null) {
            return false
        }
        val operandType = directLowerValueType(expression.operand.type)
        if (operandType == null) {
            return directUnsupported(
                state,
                "type",
                directSpanText(expression.span),
                "context=unary-operand op=" + expression.operator + " result=" + resultType
            )
        }
        val operator = expression.operator
        if (operator == "+" || operator == "-") {
            if (operandType != "Int" || resultType != "Int") {
                return directUnsupported(
                    state,
                    "unary_operator",
                    directSpanText(expression.span),
                    "op=" + operator + " operand=" + operandType + " result=" + resultType
                )
            }
            if (!directLowerExpression(context, expression.operand)) {
                return false
            }
            if (operator == "-") {
                directEmit(context, "neg", 0, "")
            }
            return true
        }
        if (operator == "!") {
            if (operandType != "Boolean" || resultType != "Boolean") {
                return directUnsupported(
                    state,
                    "unary_operator",
                    directSpanText(expression.span),
                    "op=" + operator + " operand=" + operandType + " result=" + resultType
                )
            }
            if (!directLowerExpression(context, expression.operand)) {
                return false
            }
            directEmit(context, "ldc_i4", 0, "")
            directEmit(context, "ceq", 0, "")
            return true
        }
        return directUnsupported(
            state,
            "unary_operator",
            directSpanText(expression.span),
            "op=" + operator + " is outside the direct slice"
        )
    }
    if (expression is BoundIfExpression) {
        val resultType = directRequireValueType(
            state,
            expression.type,
            "if-expression",
            directSpanText(expression.span)
        )
        if (resultType == null) {
            return false
        }
        val conditionType = directRequireValueType(
            state,
            expression.condition.type,
            "if-expression-condition",
            directSpanText(expression.condition.span)
        )
        if (conditionType == null) {
            return false
        }
        if (conditionType != "Boolean") {
            return directIncomplete(
                state,
                "type-mismatch",
                "if-expression condition=" + conditionType
            )
        }
        val thenType = directLowerValueType(expression.thenBranch.type)
        val elseType = directLowerValueType(expression.elseBranch.type)
        if (thenType == null || elseType == null || thenType != resultType || elseType != resultType) {
            return directUnsupported(
                state,
                "type",
                directSpanText(expression.span),
                "context=if-expression result=" + resultType
            )
        }
        val elseLabel = directNewLabel(context)
        val endLabel = directNewLabel(context)
        if (!directLowerExpression(context, expression.condition)) {
            return false
        }
        directEmit(context, "brfalse", elseLabel, "")
        if (!directLowerExpression(context, expression.thenBranch)) {
            return false
        }
        directEmit(context, "br", endLabel, "")
        directEmit(context, "mark", elseLabel, "")
        if (!directLowerExpression(context, expression.elseBranch)) {
            return false
        }
        directEmit(context, "mark", endLabel, "")
        return true
    }
    if (expression is BoundCall) {
        return directUnsupported(
            state,
            "clr_call",
            directSpanText(expression.span),
            "CLR calls are outside the S3 direct slice"
        )
    }
    if (expression is BoundStdlibCall) {
        return directUnsupported(
            state,
            "stdlib_call",
            directSpanText(expression.span),
            "stdlib calls are outside the S3 direct slice"
        )
    }
    if (expression is BoundMetadataCall) {
        return directUnsupported(
            state,
            "metadata_call",
            directSpanText(expression.span),
            "metadata calls are outside the S3 direct slice"
        )
    }
    if (expression is BoundArrayGet) {
        if (expression.array.type.name != "IntArray" || expression.index.type.name != "Int" ||
            expression.getDeclaration.sourceName != "get" ||
            expression.getDeclaration.declarationId != state.intArrayGetId ||
            expression.getDeclaration.owner != state.intArrayOwner) {
            return directIncomplete(state, "array-get-facts", "bound IntArray getter/type facts are inconsistent")
        }
        if (!directLowerExpression(context, expression.array) || !directLowerExpression(context, expression.index)) return false
        directEmit(context, "ldelem_i4", 0, "")
        return true
    }
    if (expression is BoundArraySize) {
        if (expression.receiver.type.name != "IntArray" || expression.sizeGetter.sourceName != "size" ||
            expression.sizeGetter.declarationId != state.intArraySizeId ||
            expression.sizeGetter.owner != state.intArrayOwner) {
            return directIncomplete(state, "array-size-facts", "bound IntArray size facts are inconsistent")
        }
        if (!directLowerExpression(context, expression.receiver)) return false
        directEmit(context, "ldlen", 0, "")
        directEmit(context, "conv_i4", 0, "")
        return true
    }
    if (expression is BoundIntArrayNew) {
        if (expression.type.name != "IntArray" || expression.sizeArgument.type.name != "Int" ||
            expression.declarations.owner != state.intArrayOwner ||
            expression.declarations.constructorDecl.declarationId != state.intArrayConstructorId) {
            return directIncomplete(state, "array-new-facts", "bound IntArray constructor/type facts are inconsistent")
        }
        if (!directLowerExpression(context, expression.sizeArgument)) return false
        directEmit(context, "newarr_i4", 0, "")
        return true
    }
    return directUnsupported(
        state,
        "unknown_expression",
        directSpanText(expression.span),
        "unrecognized bound expression for the direct slice"
    )
}

private fun directLowerStatement(context: DirectLoweringContext, statement: BoundStatement): Boolean {
    val state = context.state
    if (statement is BoundReturn) {
        val value = statement.value
        if (value == null) {
            if (context.target.returnType != "Unit") {
                return directIncomplete(
                    state,
                    "return-type",
                    "return without value in non-Unit function returnType=" + context.target.returnType
                )
            }
            directEmit(context, "ret", 0, "")
            return true
        }
        val valueType = directRequireValueType(
            state,
            value.type,
            "return-value",
            directSpanText(statement.span)
        )
        if (valueType == null) {
            return false
        }
        if (valueType != context.target.returnType) {
            return directIncomplete(
                state,
                "return-type",
                "valueType=" + valueType + " returnType=" + context.target.returnType
            )
        }
        if (!directLowerExpression(context, value)) {
            return false
        }
        directEmit(context, "ret", 0, "")
        return true
    }
    if (statement is BoundIf) {
        val conditionType = directRequireValueType(
            state,
            statement.condition.type,
            "if-condition",
            directSpanText(statement.span)
        )
        if (conditionType == null) {
            return false
        }
        if (conditionType != "Boolean") {
            return directIncomplete(
                state,
                "type-mismatch",
                "if-condition type=" + conditionType
            )
        }
        val elseBody = statement.elseBody
        val thenMayComplete = blockMayCompleteNormally(statement.thenBody)
        if (elseBody != null) {
            val elseLabel = directNewLabel(context)
            val endLabel = directNewLabel(context)
            if (!directLowerExpression(context, statement.condition)) {
                return false
            }
            directEmit(context, "brfalse", elseLabel, "")
            if (!directLowerStatements(context, statement.thenBody)) {
                return false
            }
            if (thenMayComplete) {
                directEmit(context, "br", endLabel, "")
            }
            directEmit(context, "mark", elseLabel, "")
            if (!directLowerStatements(context, elseBody)) {
                return false
            }
            directEmit(context, "mark", endLabel, "")
            return true
        }
        val endLabel = directNewLabel(context)
        if (!directLowerExpression(context, statement.condition)) {
            return false
        }
        directEmit(context, "brfalse", endLabel, "")
        if (!directLowerStatements(context, statement.thenBody)) {
            return false
        }
        directEmit(context, "mark", endLabel, "")
        return true
    }
    if (statement is BoundWhile) {
        val conditionType = directRequireValueType(
            state,
            statement.condition.type,
            "while-condition",
            directSpanText(statement.span)
        )
        if (conditionType == null) {
            return false
        }
        if (conditionType != "Boolean") {
            return directIncomplete(
                state,
                "type-mismatch",
                "while-condition type=" + conditionType
            )
        }
        val startLabel = directNewLabel(context)
        val endLabel = directNewLabel(context)
        directEmit(context, "mark", startLabel, "")
        if (!directLowerExpression(context, statement.condition)) {
            return false
        }
        directEmit(context, "brfalse", endLabel, "")
        if (!directLowerStatements(context, statement.body)) {
            return false
        }
        directEmit(context, "br", startLabel, "")
        directEmit(context, "mark", endLabel, "")
        return true
    }
    if (statement is BoundLocalDecl) {
        val symbol = statement.symbol
        val typeName = directLowerValueType(symbol.type)
        if (typeName == null) {
            return directUnsupported(state, "type", directSpanText(statement.span),
                "context=local-decl type=" + symbol.type.name)
        }
        if (context.localIds.containsKey(symbol.declarationId)) {
            return directIncomplete(
                state,
                "duplicate-local",
                "decl=" + symbol.declarationId
            )
        }
        val slot = context.localTypes.size
        context.localIds[symbol.declarationId] = slot
        context.localTypes.add(typeName)
        val initializer = statement.initializer
        if (initializer != null) {
            val initializerType = directLowerValueType(initializer.type)
            if (initializerType == null) {
                return directUnsupported(state, "type", directSpanText(statement.span),
                    "context=local-initializer type=" + initializer.type.name)
            }
            if (initializerType != typeName) {
                return directIncomplete(
                    state,
                    "local-type-mismatch",
                    "name=" + symbol.name + " declared=" + typeName + " initializer=" + initializerType
                )
            }
            if (!directLowerExpression(context, initializer)) {
                return false
            }
            directEmit(context, "stloc", slot, "")
        }
        return true
    }
    if (statement is BoundLocalAssign) {
        val target = statement.target
        val slot = context.localIds[target.declarationId]
        if (slot == null) {
            return directIncomplete(
                state,
                "unknown-local-assignment",
                "target=" + target.name + " decl=" + target.declarationId
            )
        }
        val targetType = directLowerValueType(target.type)
        if (targetType == null) {
            return directUnsupported(state, "type", directSpanText(statement.span),
                "context=local-assign-target type=" + target.type.name)
        }
        val storedType = context.localTypes[slot]
        if (storedType != targetType) {
            return directIncomplete(
                state,
                "local-type-mismatch",
                "target=" + target.name + " slotType=" + storedType + " targetType=" + targetType
            )
        }
        val valueType = directLowerValueType(statement.value.type)
        if (valueType == null) {
            return directUnsupported(state, "type", directSpanText(statement.span),
                "context=local-assign-value type=" + statement.value.type.name)
        }
        if (valueType != targetType) {
            return directIncomplete(
                state,
                "local-type-mismatch",
                "target=" + target.name + " targetType=" + targetType + " valueType=" + valueType
            )
        }
        if (!directLowerExpression(context, statement.value)) {
            return false
        }
        directEmit(context, "stloc", slot, "")
        return true
    }
    if (statement is BoundExpressionStatement) {
        if (statement.expression.type.name != "Unit") {
            return directIncomplete(
                state,
                "expression-statement",
                "non-Unit expression statement type=" + statement.expression.type.name
            )
        }
        return directLowerExpression(context, statement.expression)
    }
    if (statement is BoundArraySet) {
        if (statement.array.type.name != "IntArray" || statement.index.type.name != "Int" ||
            statement.value.type.name != "Int" || statement.setDeclaration.sourceName != "set" ||
            statement.setDeclaration.declarationId != state.intArraySetId ||
            statement.setDeclaration.owner != state.intArrayOwner) {
            return directIncomplete(state, "array-set-facts", "bound IntArray setter/type facts are inconsistent")
        }
        if (!directLowerExpression(context, statement.array) ||
            !directLowerExpression(context, statement.index) ||
            !directLowerExpression(context, statement.value)) return false
        directEmit(context, "stelem_i4", 0, "")
        return true
    }
    return directUnsupported(
        state,
        "unknown_statement",
        directSpanText(statement.span),
        "unrecognized bound statement for the direct slice"
    )
}

private fun directLowerStatements(context: DirectLoweringContext, statements: List<BoundStatement>): Boolean {
    var i = 0
    while (i < statements.size) {
        if (!directLowerStatement(context, statements[i])) {
            return false
        }
        i = i + 1
    }
    return true
}

private fun directLowerCall(context: DirectLoweringContext, expression: BoundKotlinCall, expectedType: String): Boolean {
    val state = context.state
    val resolved = expression.resolved
    val target = context.targets[resolved.declarationId]
    if (target == null) {
        return directIncomplete(
            state,
            "unknown-call-target",
            "callee=" + expression.calleeName + " decl=" + resolved.declarationId
        )
    }
    if (target.parameterTypes.size != expression.arguments.size) {
        return directIncomplete(
            state,
            "call-arity",
            "callee=" + expression.calleeName + " parameters=" + target.parameterTypes.size.toString() +
                " arguments=" + expression.arguments.size.toString()
        )
    }
    if (target.returnType != expectedType) {
        return directIncomplete(
            state,
            "type-mismatch",
            "callee=" + expression.calleeName + " targetReturn=" + target.returnType + " expression=" + expectedType
        )
    }
    var i = 0
    while (i < expression.arguments.size) {
        val argument = expression.arguments[i]
        val argumentType = directLowerValueType(argument.type)
        if (argumentType == null) {
            return directUnsupported(
                state,
                "type",
                directSpanText(argument.span),
                "context=call-argument callee=" + expression.calleeName + " type=" + argument.type.name
            )
        }
        if (argumentType != target.parameterTypes[i]) {
            return directIncomplete(
                state,
                "type-mismatch",
                "callee=" + expression.calleeName + " index=" + i.toString() +
                    " parameterType=" + target.parameterTypes[i] + " argumentType=" + argumentType
            )
        }
        if (!directLowerExpression(context, argument)) {
            return false
        }
        i = i + 1
    }
    directEmit(context, "call", target.methodRow, "")
    return true
}

fun directLowerProgram(
    compilation: BoundCompilation,
    state: DirectBuildState,
    assemblyName: String
): DirectLoweredProgram? {
    if (compilation.files.size != 1) {
        directUnsupported(
            state,
            "multi_file",
            "-",
            "S3 direct slice emits exactly one bound source file, found " + compilation.files.size.toString()
        )
        return null
    }
    if (compilation.stdlibFunctions.size > 0 || compilation.metadataFunctions.size > 0) {
        directUnsupported(
            state,
            "foreign_declarations",
            "-",
            "stdlib/metadata declaration selection is outside the S3 direct slice"
        )
        return null
    }
    val model = compilation.files[0]
    val intArrayDeclarations = model.intArrayDeclarations
    if (intArrayDeclarations != null) {
        state.intArrayOwner = intArrayDeclarations.owner
        state.intArrayConstructorId = intArrayDeclarations.constructorDecl.declarationId
        state.intArraySizeId = intArrayDeclarations.sizeGetterDecl.declarationId
        state.intArrayGetId = intArrayDeclarations.getDecl.declarationId
        state.intArraySetId = intArrayDeclarations.setDecl.declarationId
    }
    if (model.sourceImports.size > 0) {
        directUnsupported(
            state,
            "source_import",
            directSpanText(model.sourceImports[0].span),
            "imports are outside the S3 direct slice"
        )
        return null
    }
    if (model.stdlibImports.size > 0) {
        directUnsupported(
            state,
            "stdlib_import",
            directSpanText(model.stdlibImports[0].span),
            "imports are outside the S3 direct slice"
        )
        return null
    }
    if (model.metadataImports.size > 0) {
        directUnsupported(
            state,
            "metadata_import",
            directSpanText(model.metadataImports[0].span),
            "imports are outside the S3 direct slice"
        )
        return null
    }
    if (model.intArrayDeclarations != null) {
        val declarations = model.intArrayDeclarations
        if (declarations.owner.length == 0 || declarations.constructorDecl.logicalSignature.length == 0 ||
            declarations.getDecl.logicalSignature.length == 0 || declarations.setDecl.logicalSignature.length == 0) {
            directIncomplete(state, "int_array_declarations", "incomplete bound IntArray declaration facts")
            return null
        }
    }
    if (model.functions.size == 0) {
        directIncomplete(state, "empty_model", "source=" + model.sourcePath + " has no bound functions")
        return null
    }
    val types = mutableListOf<DirectLoweredType>()
    val facadeName = directFacadeName(model.sourcePath, model.packageName)
    types.add(DirectLoweredType(facadeName, model.sourcePath, model.packageName))

    val targets = mutableListOf<DirectFunctionTarget>()
    val targetById = mutableMapOf<String, DirectFunctionTarget>()
    var entryMethodRow = 0
    var entryCount = 0
    var functionIndex = 0
    while (functionIndex < model.functions.size) {
        val function = model.functions[functionIndex]
        val symbol = function.symbol
        val methodRow = functionIndex + 1
        if (targetById.containsKey(symbol.declarationId)) {
            directIncomplete(state, "duplicate-function", "decl=" + symbol.declarationId)
            return null
        }
        val returnType = directLowerReturnType(symbol.returnType)
        if (returnType == null) {
            directUnsupported(
                state,
                "type",
                directSpanText(symbol.sourceSpan),
                "context=function-return owner=" + symbol.declarationId + " type=" + symbol.returnType.name
            )
            return null
        }
        val parameterNames = mutableListOf<String>()
        val parameterIds = mutableListOf<String>()
        val parameterTypes = mutableListOf<String>()
        var parameterIndex = 0
        while (parameterIndex < function.parameters.size) {
            val parameter = function.parameters[parameterIndex]
            val parameterSymbol = parameter.symbol
            if (parameter.index != parameterIndex) {
                directIncomplete(
                    state,
                    "parameter-order",
                    "owner=" + symbol.declarationId + " index=" + parameter.index.toString() +
                        " position=" + parameterIndex.toString()
                )
                return null
            }
            if (parameterSymbol.ownerDeclarationId != symbol.declarationId) {
                directIncomplete(
                    state,
                    "parameter-owner-mismatch",
                    "parameter=" + parameterSymbol.name + " owner=" + parameterSymbol.ownerDeclarationId +
                        " function=" + symbol.declarationId
                )
                return null
            }
            val parameterType = directRequireValueType(
                state,
                parameterSymbol.type,
                "parameter",
                directSpanText(parameterSymbol.sourceSpan)
            )
            if (parameterType == null) {
                return null
            }
            if (parameterType == "IntArray") {
                directUnsupported(state, "type", directSpanText(parameterSymbol.sourceSpan),
                    "context=function-parameter IntArray is outside this direct slice")
                return null
            }
            parameterNames.add(parameterSymbol.name)
            parameterIds.add(parameterSymbol.declarationId)
            parameterTypes.add(parameterType)
            parameterIndex = parameterIndex + 1
        }
        val target = DirectFunctionTarget(
            symbol.declarationId,
            0,
            methodRow,
            parameterNames,
            parameterIds,
            parameterTypes,
            returnType
        )
        targets.add(target)
        targetById[symbol.declarationId] = target
        if (symbol.name == "main" && parameterTypes.size == 0 && returnType == "Unit") {
            entryMethodRow = methodRow
            entryCount = entryCount + 1
        }
        functionIndex = functionIndex + 1
    }
    if (entryCount > 1) {
        directIncomplete(state, "multiple-entry-points", "count=" + entryCount.toString())
        return null
    }
    val functions = mutableListOf<DirectLoweredFunction>()
    functionIndex = 0
    while (functionIndex < model.functions.size) {
        val function = model.functions[functionIndex]
        val symbol = function.symbol
        val target = targets[functionIndex]
        val blockCan = blockMayCompleteNormally(function.body)
        if (blockCan != function.canCompleteNormally) {
            directIncomplete(
                state,
                "flow-fact-mismatch",
                "owner=" + symbol.declarationId + " stored=" + directBoolText(function.canCompleteNormally) +
                    " derived=" + directBoolText(blockCan)
            )
            return null
        }
        val parameterIds = mutableMapOf<String, Int>()
        var parameterIndex = 0
        while (parameterIndex < target.parameterIds.size) {
            val id = target.parameterIds[parameterIndex]
            if (parameterIds.containsKey(id)) {
                directIncomplete(state, "duplicate-parameter", "decl=" + id)
                return null
            }
            parameterIds[id] = parameterIndex
            parameterIndex = parameterIndex + 1
        }
        val context = DirectLoweringContext(
            state,
            target,
            targetById,
            parameterIds,
            mutableMapOf<String, Int>(),
            mutableListOf<String>(),
            mutableListOf<DirectLoweredInstruction>(),
            0
        )
        if (!directLowerStatements(context, function.body)) {
            return null
        }
        // Keep terminal labels at a valid instruction boundary even when the
        // source flow facts prove that the branch reaching the method tail is
        // unreachable (for example, a `while (true)` loop with a conditional
        // return). The fallback return is dead for those paths, but prevents a
        // branch target from resolving to the end of the method body.
        if (target.returnType != "Unit") {
            directEmit(context, "ldc_i4", 0, "")
        }
        directEmit(context, "ret", 0, "")
        functions.add(
            DirectLoweredFunction(
                symbol.declarationId,
                symbol.name,
                symbol.logicalSignature(),
                target.typeIndex,
                target.methodRow,
                target.parameterNames,
                target.parameterIds,
                target.parameterTypes,
                target.returnType,
                context.localTypes,
                context.nextLabel,
                context.instructions,
                entryMethodRow == target.methodRow && entryMethodRow > 0,
                function.canCompleteNormally
            )
        )
        functionIndex = functionIndex + 1
    }
    return DirectLoweredProgram(assemblyName, types, functions, entryMethodRow)
}
