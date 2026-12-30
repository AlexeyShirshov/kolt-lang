/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/expression/FirFunctionReturnTypeMismatchChecker.kt
 * and compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/declaration/FirFunctionReturnChecker.kt
 * Copyright 2010-2021 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-02/step-05/step-06 slices: compare the resolved return
 * expression type with the function's return type (the FIR checker uses isSubtypeForTypeMismatch and
 * fullyExpandedType; this slice has only non-nullable Int/Boolean/Unit/IntArray logical types,
 * so exact logical-type identity is the corresponding subtype check). Return completeness follows
 * FirFunctionReturnChecker.checkHasReturnIfBlock: upstream asks whether the control-flow graph's
 * exit BlockExitNode is dead; the bounded slice has structured return/if/while statements only
 * (no throws or lambdas), so an equivalent reachability check is computed over the bound statement
 * tree. A `while` loop is conservatively treated as possibly completing normally (its condition may
 * be false on entry). The one constant case modelled here (step 15) is the literal `while (true)`:
 * in this slice there is no `break`, so a literal-true loop has no edge to the statement after it —
 * execution either returns from the body or iterates forever — and therefore cannot complete
 * normally. Every non-literal condition keeps the conservative possibly-false treatment.
 */

package Kolt.Semantic

class ReturnTypeCheckResult(
    val compatible: Boolean,
    val expected: LogicalType,
    val actual: LogicalType
)

fun checkReturnExpressionType(actual: LogicalType, expected: LogicalType): ReturnTypeCheckResult {
    return ReturnTypeCheckResult(actual.name == expected.name, expected, actual)
}

fun functionRequiresReturn(returnType: LogicalType): Boolean {
    return returnType.name != "Unit"
}

// Flow fact for the bounded structured slice: can execution reach the end of this statement
// (or statement list) without returning? Adapted from the FIR CFG exit-node reachability check
// (FirFunctionReturnChecker.checkHasReturnIfBlock); unconditional return terminates the list.
// A `while` statement whose condition is not the literal `true` can always exit its condition
// check, so it may complete normally. A literal `while (true)` has no false edge and (in this
// slice, without `break`) no edge past the loop at all, so it never completes normally.
fun statementMayCompleteNormally(statement: BoundStatement): Boolean {
    if (statement is BoundReturn) {
        return false
    }
    if (statement is BoundIf) {
        val elseBody = statement.elseBody
        if (elseBody == null) {
            return true
        }
        return blockMayCompleteNormally(statement.thenBody) || blockMayCompleteNormally(elseBody)
    }
    if (statement is BoundWhile) {
        val condition = statement.condition
        if (condition is BoundBoolLiteral && condition.value) {
            return false
        }
        return true
    }
    return true
}

fun blockMayCompleteNormally(body: List<BoundStatement>): Boolean {
    var i = 0
    while (i < body.size) {
        if (!statementMayCompleteNormally(body[i])) {
            return false
        }
        i = i + 1
    }
    return true
}
