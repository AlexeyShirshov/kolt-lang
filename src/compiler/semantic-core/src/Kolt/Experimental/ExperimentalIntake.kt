/*
 * Explicit, experimentally selected in-process intake for the issue-93 Step S2 handoff proof.
 *
 * This consumer receives the already-bound semantic result produced in the same .NET process
 * by Kolt.Semantic.analyzeSources/AstBinder and reads its already-resolved declarations,
 * selected declaration identities, logical types and #61 control-flow facts
 * (Kolt.Semantic.ReturnTypeChecker). It performs no name resolution, no overload selection,
 * no independent rebinding, no BIR/CIR construction or serialization, no file output and no
 * legacy-tool invocation. It is reached only through the explicit --experimental-intake CLI
 * selection; the default model-print/--emit-bir path is untouched.
 *
 * Supported consumption scope is the pure Kotlin-source primitive statement/expression slice
 * used by the handoff probe (typed top-level functions with Int/Boolean/Unit types, returns,
 * if/while, locals/assignments and primitive expressions/calls). Imports, foreign CLR/stdlib/
 * metadata calls, IntArray operations and missing/inconsistent facts fail explicitly with
 * EXPERIMENTAL_UNSUPPORTED / EXPERIMENTAL_INCOMPLETE and no fallback.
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
import Kolt.Semantic.statementMayCompleteNormally
import System.Environment
import System.Runtime.CompilerServices.RuntimeHelpers

class ExperimentalIntakeOutcome(
    val succeeded: Boolean,
    val errorCount: Int
)

class ExperimentalIntakeState(val processId: Int, val compilationIdentity: Int) {
    var errors: Int = 0
    var functionCount: Int = 0
    var parameterCount: Int = 0
    var statementCount: Int = 0
    var expressionCount: Int = 0
    var selectedCallCount: Int = 0
    var flowFactCount: Int = 0
    var typeFactCount: Int = 0
    var identityFactCount: Int = 0
}

fun experimentalBoolText(value: Boolean): String {
    if (value) {
        return "true"
    }
    return "false"
}

fun experimentalSpanText(span: SourceSpan): String {
    return span.start.toString() + ":" + span.length.toString()
}

fun experimentalTypeSupported(type: LogicalType): Boolean {
    val name = type.name
    return name == "Int" || name == "Boolean" || name == "Unit"
}

fun experimentalRejectUnsupported(
    state: ExperimentalIntakeState,
    kind: String,
    spanText: String,
    detail: String
): Boolean {
    state.errors = state.errors + 1
    println(
        "EXPERIMENTAL_UNSUPPORTED kind=" + kind +
            " span=" + spanText +
            " message=" + detail
    )
    return false
}

fun experimentalIncomplete(
    state: ExperimentalIntakeState,
    kind: String,
    detail: String
): Boolean {
    state.errors = state.errors + 1
    println(
        "EXPERIMENTAL_INCOMPLETE kind=" + kind +
            " message=" + detail
    )
    return false
}

fun experimentalRequireIdentity(
    state: ExperimentalIntakeState,
    value: String,
    kind: String,
    detail: String
): Boolean {
    if (value.length == 0) {
        return experimentalIncomplete(state, kind, detail)
    }
    state.identityFactCount = state.identityFactCount + 1
    return true
}

fun experimentalConsumeType(
    state: ExperimentalIntakeState,
    type: LogicalType,
    context: String,
    owner: String
): Boolean {
    state.typeFactCount = state.typeFactCount + 1
    if (!experimentalTypeSupported(type)) {
        return experimentalRejectUnsupported(
            state,
            "type",
            "-",
            "context=" + context + " owner=" + owner + " type=" + type.name
        )
    }
    return true
}

fun experimentalConsumeExpression(
    expression: BoundExpression,
    ownerDeclarationId: String,
    state: ExperimentalIntakeState
): Boolean {
    if (!experimentalConsumeType(state, expression.type, "expression", ownerDeclarationId)) {
        return false
    }
    state.expressionCount = state.expressionCount + 1
    if (expression is BoundNameReference) {
        val resolved = expression.resolved
        if (!experimentalRequireIdentity(
                state,
                resolved.declarationId,
                "variable-identity",
                "name=" + expression.name + " owner=" + ownerDeclarationId
            )) {
            return false
        }
        if (!experimentalRequireIdentity(
                state,
                resolved.ownerDeclarationId,
                "variable-owner-identity",
                "name=" + expression.name + " owner=" + ownerDeclarationId
            )) {
            return false
        }
        if (!experimentalTypeSupported(resolved.type)) {
            return experimentalRejectUnsupported(
                state,
                "type",
                experimentalSpanText(expression.span),
                "context=name-ref type=" + resolved.type.name
            )
        }
        if (resolved.type.name != expression.type.name) {
            return experimentalIncomplete(
                state,
                "type-mismatch",
                "name-ref name=" + expression.name + " resolved=" + resolved.type.name + " expression=" + expression.type.name
            )
        }
        println(
            "EXPERIMENTAL_FACT kind=name_ref owner=" + ownerDeclarationId +
                " name=" + expression.name +
                " decl=" + resolved.declarationId +
                " ownerDecl=" + resolved.ownerDeclarationId +
                " type=" + expression.type.name +
                " parameter=" + experimentalBoolText(resolved.isParameter) +
                " span=" + experimentalSpanText(expression.span)
        )
        return true
    }
    if (expression is BoundIntLiteral) {
        if (expression.type.name != "Int") {
            return experimentalIncomplete(state, "type-mismatch", "int-literal type=" + expression.type.name)
        }
        println(
            "EXPERIMENTAL_FACT kind=int_literal owner=" + ownerDeclarationId +
                " type=" + expression.type.name +
                " value=" + expression.value.toString() +
                " span=" + experimentalSpanText(expression.span)
        )
        return true
    }
    if (expression is BoundBoolLiteral) {
        if (expression.type.name != "Boolean") {
            return experimentalIncomplete(state, "type-mismatch", "bool-literal type=" + expression.type.name)
        }
        println(
            "EXPERIMENTAL_FACT kind=bool_literal owner=" + ownerDeclarationId +
                " type=" + expression.type.name +
                " value=" + experimentalBoolText(expression.value) +
                " span=" + experimentalSpanText(expression.span)
        )
        return true
    }
    if (expression is BoundKotlinCall) {
        val resolved = expression.resolved
        if (!experimentalRequireIdentity(
                state,
                resolved.declarationId,
                "call-identity",
                "callee=" + expression.calleeName + " owner=" + ownerDeclarationId
            )) {
            return false
        }
        if (!experimentalConsumeType(state, resolved.returnType, "kotlin-call-return", ownerDeclarationId)) {
            return false
        }
        if (resolved.returnType.name != expression.type.name) {
            return experimentalIncomplete(
                state,
                "type-mismatch",
                "kotlin-call callee=" + expression.calleeName + " resolvedReturn=" + resolved.returnType.name +
                    " expression=" + expression.type.name
            )
        }
        var argumentTypeIndex = 0
        while (argumentTypeIndex < resolved.parameters.size) {
            if (!experimentalConsumeType(
                    state,
                    resolved.parameters[argumentTypeIndex].type,
                    "kotlin-call-parameter",
                    ownerDeclarationId
                )) {
                return false
            }
            argumentTypeIndex = argumentTypeIndex + 1
        }
        if (resolved.parameters.size != expression.arguments.size) {
            return experimentalIncomplete(
                state,
                "call-arity",
                "callee=" + expression.calleeName + " parameters=" + resolved.parameters.size.toString() +
                    " arguments=" + expression.arguments.size.toString()
            )
        }
        state.selectedCallCount = state.selectedCallCount + 1
        println(
            "EXPERIMENTAL_SELECTED_CALL kind=kotlin_call owner=" + ownerDeclarationId +
                " callee=" + expression.calleeName +
                " decl=" + resolved.declarationId +
                " signature=\"" + resolved.logicalSignature() + "\"" +
                " returnType=" + expression.type.name +
                " argCount=" + expression.arguments.size.toString() +
                " span=" + experimentalSpanText(expression.span)
        )
        var argumentIndex = 0
        while (argumentIndex < expression.arguments.size) {
            if (!experimentalConsumeExpression(expression.arguments[argumentIndex], ownerDeclarationId, state)) {
                return false
            }
            argumentIndex = argumentIndex + 1
        }
        return true
    }
    if (expression is BoundBinary) {
        if (!experimentalTypeSupported(expression.left.type) || !experimentalTypeSupported(expression.right.type)) {
            return experimentalRejectUnsupported(
                state,
                "type",
                experimentalSpanText(expression.span),
                "context=binary-operand op=" + expression.operator
            )
        }
        println(
            "EXPERIMENTAL_FACT kind=binary owner=" + ownerDeclarationId +
                " op=" + expression.operator +
                " type=" + expression.type.name +
                " lhsType=" + expression.left.type.name +
                " rhsType=" + expression.right.type.name +
                " span=" + experimentalSpanText(expression.span)
        )
        if (!experimentalConsumeExpression(expression.left, ownerDeclarationId, state)) {
            return false
        }
        return experimentalConsumeExpression(expression.right, ownerDeclarationId, state)
    }
    if (expression is BoundUnary) {
        if (!experimentalTypeSupported(expression.operand.type)) {
            return experimentalRejectUnsupported(
                state,
                "type",
                experimentalSpanText(expression.span),
                "context=unary-operand op=" + expression.operator
            )
        }
        println(
            "EXPERIMENTAL_FACT kind=unary owner=" + ownerDeclarationId +
                " op=" + expression.operator +
                " type=" + expression.type.name +
                " operandType=" + expression.operand.type.name +
                " span=" + experimentalSpanText(expression.span)
        )
        return experimentalConsumeExpression(expression.operand, ownerDeclarationId, state)
    }
    if (expression is BoundIfExpression) {
        println(
            "EXPERIMENTAL_FACT kind=if_expression owner=" + ownerDeclarationId +
                " type=" + expression.type.name +
                " conditionType=" + expression.condition.type.name +
                " thenType=" + expression.thenBranch.type.name +
                " elseType=" + expression.elseBranch.type.name +
                " span=" + experimentalSpanText(expression.span)
        )
        if (!experimentalConsumeExpression(expression.condition, ownerDeclarationId, state)) {
            return false
        }
        if (!experimentalConsumeExpression(expression.thenBranch, ownerDeclarationId, state)) {
            return false
        }
        return experimentalConsumeExpression(expression.elseBranch, ownerDeclarationId, state)
    }
    if (expression is BoundCall) {
        return experimentalRejectUnsupported(
            state,
            "clr_call",
            experimentalSpanText(expression.span),
            "CLR calls are outside the S2 experimental intake consumption slice"
        )
    }
    if (expression is BoundStdlibCall) {
        return experimentalRejectUnsupported(
            state,
            "stdlib_call",
            experimentalSpanText(expression.span),
            "stdlib calls are outside the S2 experimental intake consumption slice"
        )
    }
    if (expression is BoundMetadataCall) {
        return experimentalRejectUnsupported(
            state,
            "metadata_call",
            experimentalSpanText(expression.span),
            "metadata calls are outside the S2 experimental intake consumption slice"
        )
    }
    if (expression is BoundArrayGet) {
        return experimentalRejectUnsupported(
            state,
            "array_get",
            experimentalSpanText(expression.span),
            "IntArray operations are outside the S2 experimental intake consumption slice"
        )
    }
    if (expression is BoundArraySize) {
        return experimentalRejectUnsupported(
            state,
            "array_len",
            experimentalSpanText(expression.span),
            "IntArray operations are outside the S2 experimental intake consumption slice"
        )
    }
    if (expression is BoundIntArrayNew) {
        return experimentalRejectUnsupported(
            state,
            "array_new",
            experimentalSpanText(expression.span),
            "IntArray operations are outside the S2 experimental intake consumption slice"
        )
    }
    return experimentalRejectUnsupported(
        state,
        "unknown_expression",
        experimentalSpanText(expression.span),
        "unrecognized bound expression for experimental intake"
    )
}

fun experimentalConsumeStatement(
    statement: BoundStatement,
    ownerDeclarationId: String,
    state: ExperimentalIntakeState
): Boolean {
    state.statementCount = state.statementCount + 1
    if (statement is BoundReturn) {
        val value = statement.value
        if (value == null) {
            println(
                "EXPERIMENTAL_FACT kind=return owner=" + ownerDeclarationId +
                    " span=" + experimentalSpanText(statement.span) +
                    " valueType=Unit"
            )
            return true
        }
        if (!experimentalConsumeExpression(value, ownerDeclarationId, state)) {
            return false
        }
        println(
            "EXPERIMENTAL_FACT kind=return owner=" + ownerDeclarationId +
                " span=" + experimentalSpanText(statement.span) +
                " valueType=" + value.type.name
        )
        return true
    }
    if (statement is BoundIf) {
        if (!experimentalConsumeExpression(statement.condition, ownerDeclarationId, state)) {
            return false
        }
        if (!experimentalConsumeType(
                state,
                statement.condition.type,
                "if-condition",
                ownerDeclarationId
            )) {
            return false
        }
        if (statement.condition.type.name != "Boolean") {
            return experimentalIncomplete(
                state,
                "type-mismatch",
                "if-condition type=" + statement.condition.type.name
            )
        }
        val thenCan = blockMayCompleteNormally(statement.thenBody)
        val elseBody = statement.elseBody
        val hasElse = elseBody != null
        var elseCanText = "-"
        if (elseBody != null) {
            elseCanText = experimentalBoolText(blockMayCompleteNormally(elseBody))
        }
        state.flowFactCount = state.flowFactCount + 1
        println(
            "EXPERIMENTAL_FLOW kind=if owner=" + ownerDeclarationId +
                " span=" + experimentalSpanText(statement.span) +
                " conditionType=" + statement.condition.type.name +
                " hasElse=" + experimentalBoolText(hasElse) +
                " thenCanCompleteNormally=" + experimentalBoolText(thenCan) +
                " elseCanCompleteNormally=" + elseCanText
        )
        if (!experimentalConsumeStatements(statement.thenBody, ownerDeclarationId, state)) {
            return false
        }
        if (elseBody != null) {
            return experimentalConsumeStatements(elseBody, ownerDeclarationId, state)
        }
        return true
    }
    if (statement is BoundWhile) {
        if (!experimentalConsumeExpression(statement.condition, ownerDeclarationId, state)) {
            return false
        }
        if (!experimentalConsumeType(
                state,
                statement.condition.type,
                "while-condition",
                ownerDeclarationId
            )) {
            return false
        }
        if (statement.condition.type.name != "Boolean") {
            return experimentalIncomplete(
                state,
                "type-mismatch",
                "while-condition type=" + statement.condition.type.name
            )
        }
        state.flowFactCount = state.flowFactCount + 1
        println(
            "EXPERIMENTAL_FLOW kind=while owner=" + ownerDeclarationId +
                " span=" + experimentalSpanText(statement.span) +
                " conditionType=" + statement.condition.type.name +
                " canCompleteNormally=" + experimentalBoolText(statementMayCompleteNormally(statement)) +
                " bodyCanCompleteNormally=" + experimentalBoolText(blockMayCompleteNormally(statement.body))
        )
        return experimentalConsumeStatements(statement.body, ownerDeclarationId, state)
    }
    if (statement is BoundLocalDecl) {
        val symbol = statement.symbol
        if (!experimentalRequireIdentity(
                state,
                symbol.declarationId,
                "local-identity",
                "name=" + symbol.name + " owner=" + ownerDeclarationId
            )) {
            return false
        }
        if (!experimentalRequireIdentity(
                state,
                symbol.ownerDeclarationId,
                "local-owner-identity",
                "name=" + symbol.name + " owner=" + ownerDeclarationId
            )) {
            return false
        }
        if (!experimentalConsumeType(state, symbol.type, "local-decl", ownerDeclarationId)) {
            return false
        }
        println(
            "EXPERIMENTAL_FACT kind=local_decl owner=" + ownerDeclarationId +
                " name=" + symbol.name +
                " mutable=" + experimentalBoolText(symbol.isMutable) +
                " type=" + symbol.type.name +
                " decl=" + symbol.declarationId +
                " span=" + experimentalSpanText(statement.span)
        )
        val initializer = statement.initializer
        if (initializer != null) {
            return experimentalConsumeExpression(initializer, ownerDeclarationId, state)
        }
        return true
    }
    if (statement is BoundLocalAssign) {
        val target = statement.target
        if (!experimentalRequireIdentity(
                state,
                target.declarationId,
                "assign-target-identity",
                "name=" + target.name + " owner=" + ownerDeclarationId
            )) {
            return false
        }
        if (!experimentalConsumeType(state, target.type, "assign-target", ownerDeclarationId)) {
            return false
        }
        println(
            "EXPERIMENTAL_FACT kind=local_assign owner=" + ownerDeclarationId +
                " target=" + target.name +
                " targetDecl=" + target.declarationId +
                " targetType=" + target.type.name +
                " valueType=" + statement.value.type.name +
                " span=" + experimentalSpanText(statement.span)
        )
        return experimentalConsumeExpression(statement.value, ownerDeclarationId, state)
    }
    if (statement is BoundExpressionStatement) {
        return experimentalConsumeExpression(statement.expression, ownerDeclarationId, state)
    }
    if (statement is BoundArraySet) {
        return experimentalRejectUnsupported(
            state,
            "array_set",
            experimentalSpanText(statement.span),
            "IntArray operations are outside the S2 experimental intake consumption slice"
        )
    }
    return experimentalRejectUnsupported(
        state,
        "unknown_statement",
        experimentalSpanText(statement.span),
        "unrecognized bound statement for experimental intake"
    )
}

fun experimentalConsumeStatements(
    statements: List<BoundStatement>,
    ownerDeclarationId: String,
    state: ExperimentalIntakeState
): Boolean {
    var i = 0
    while (i < statements.size) {
        if (!experimentalConsumeStatement(statements[i], ownerDeclarationId, state)) {
            return false
        }
        i = i + 1
    }
    return true
}

fun experimentalConsumeFunction(function: BoundFunction, state: ExperimentalIntakeState): Boolean {
    val symbol = function.symbol
    if (!experimentalRequireIdentity(
            state,
            symbol.declarationId,
            "function-identity",
            "name=" + symbol.name
        )) {
        return false
    }
    if (!experimentalConsumeType(state, symbol.returnType, "function-return", symbol.declarationId)) {
        return false
    }
    val blockCan = blockMayCompleteNormally(function.body)
    state.flowFactCount = state.flowFactCount + 1
    if (blockCan != function.canCompleteNormally) {
        return experimentalIncomplete(
            state,
            "flow-fact-mismatch",
            "owner=" + symbol.declarationId + " stored=" + experimentalBoolText(function.canCompleteNormally) +
                " derived=" + experimentalBoolText(blockCan)
        )
    }
    state.functionCount = state.functionCount + 1
    println(
        "EXPERIMENTAL_FUNCTION owner=" + symbol.declarationId +
            " name=" + symbol.name +
            " logicalName=" + symbol.logicalName +
            " signature=\"" + symbol.logicalSignature() + "\"" +
            " returnType=" + symbol.returnType.name +
            " flowCanCompleteNormally=" + experimentalBoolText(function.canCompleteNormally) +
            " blockCanCompleteNormally=" + experimentalBoolText(blockCan)
    )
    var parameterIndex = 0
    while (parameterIndex < function.parameters.size) {
        val parameter = function.parameters[parameterIndex]
        val parameterSymbol = parameter.symbol
        if (!experimentalRequireIdentity(
                state,
                parameterSymbol.declarationId,
                "parameter-identity",
                "owner=" + symbol.declarationId + " index=" + parameter.index.toString()
            )) {
            return false
        }
        if (!experimentalRequireIdentity(
                state,
                parameterSymbol.ownerDeclarationId,
                "parameter-owner-identity",
                "owner=" + symbol.declarationId + " index=" + parameter.index.toString()
            )) {
            return false
        }
        if (parameterSymbol.ownerDeclarationId != symbol.declarationId) {
            return experimentalIncomplete(
                state,
                "parameter-owner-mismatch",
                "parameter=" + parameterSymbol.name + " owner=" + parameterSymbol.ownerDeclarationId +
                    " function=" + symbol.declarationId
            )
        }
        if (!experimentalConsumeType(state, parameterSymbol.type, "parameter", symbol.declarationId)) {
            return false
        }
        state.parameterCount = state.parameterCount + 1
        println(
            "EXPERIMENTAL_PARAM owner=" + symbol.declarationId +
                " index=" + parameter.index.toString() +
                " name=" + parameterSymbol.name +
                " type=" + parameterSymbol.type.name +
                " decl=" + parameterSymbol.declarationId
        )
        parameterIndex = parameterIndex + 1
    }
    return experimentalConsumeStatements(function.body, symbol.declarationId, state)
}

fun runExperimentalIntake(
    compilation: BoundCompilation,
    expectedProcessId: Int,
    expectedCompilationIdentity: Int
): ExperimentalIntakeOutcome {
    val state = ExperimentalIntakeState(expectedProcessId, expectedCompilationIdentity)
    val actualProcessId = Environment.ProcessId
    val actualIdentity = RuntimeHelpers.GetHashCode(compilation)
    println(
        "EXPERIMENTAL_CONSUMER process=" + actualProcessId.toString() +
            " route=experimental-intake" +
            " compilationObject=" + actualIdentity.toString() +
            " files=" + compilation.files.size.toString()
    )
    if (actualProcessId != expectedProcessId) {
        experimentalIncomplete(
            state,
            "process-provenance",
            "producer=" + expectedProcessId.toString() + " consumer=" + actualProcessId.toString()
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    if (actualIdentity != expectedCompilationIdentity) {
        experimentalIncomplete(
            state,
            "compilation-provenance",
            "producer=" + expectedCompilationIdentity.toString() + " consumer=" + actualIdentity.toString()
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    if (compilation.files.size != 1) {
        experimentalRejectUnsupported(
            state,
            "multi_file",
            "-",
            "S2 experimental intake consumes exactly one bound source file, found " + compilation.files.size.toString()
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    if (compilation.stdlibFunctions.size > 0 || compilation.metadataFunctions.size > 0) {
        experimentalRejectUnsupported(
            state,
            "foreign_declarations",
            "-",
            "stdlib/metadata declaration selection is outside the S2 experimental intake consumption slice"
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    val model = compilation.files[0]
    println(
        "EXPERIMENTAL_HANDOFF process=" + actualProcessId.toString() +
            " route=experimental-intake" +
            " compilationObject=" + actualIdentity.toString() +
            " source=" + model.sourcePath +
            " package=" + (model.packageName ?: "-") +
            " functions=" + model.functions.size.toString()
    )
    if (model.sourceImports.size > 0) {
        experimentalRejectUnsupported(
            state,
            "source_import",
            experimentalSpanText(model.sourceImports[0].span),
            "imports are outside the S2 experimental intake consumption slice"
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    if (model.stdlibImports.size > 0) {
        experimentalRejectUnsupported(
            state,
            "stdlib_import",
            experimentalSpanText(model.stdlibImports[0].span),
            "imports are outside the S2 experimental intake consumption slice"
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    if (model.metadataImports.size > 0) {
        experimentalRejectUnsupported(
            state,
            "metadata_import",
            experimentalSpanText(model.metadataImports[0].span),
            "imports are outside the S2 experimental intake consumption slice"
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    if (model.intArrayDeclarations != null) {
        experimentalRejectUnsupported(
            state,
            "int_array_declarations",
            "-",
            "IntArray declarations are outside the S2 experimental intake consumption slice"
        )
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    if (model.functions.size == 0) {
        experimentalIncomplete(state, "empty_model", "source=" + model.sourcePath + " has no bound functions")
        return ExperimentalIntakeOutcome(false, state.errors)
    }
    var functionIndex = 0
    while (functionIndex < model.functions.size) {
        if (!experimentalConsumeFunction(model.functions[functionIndex], state)) {
            return ExperimentalIntakeOutcome(false, state.errors)
        }
        functionIndex = functionIndex + 1
    }
    println(
        "EXPERIMENTAL_SUMMARY route=experimental-intake consumed=true" +
            " process=" + actualProcessId.toString() +
            " compilationObject=" + actualIdentity.toString() +
            " source=" + model.sourcePath +
            " functions=" + state.functionCount.toString() +
            " params=" + state.parameterCount.toString() +
            " statements=" + state.statementCount.toString() +
            " expressions=" + state.expressionCount.toString() +
            " selectedCalls=" + state.selectedCallCount.toString() +
            " flowFacts=" + state.flowFactCount.toString() +
            " typeFacts=" + state.typeFactCount.toString() +
            " identityFacts=" + state.identityFactCount.toString()
    )
    return ExperimentalIntakeOutcome(true, 0)
}
