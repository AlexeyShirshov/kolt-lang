/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/expression/FirFunctionReturnTypeMismatchChecker.kt
 * and compiler/fir/checkers/src/org/jetbrains/kotlin/fir/analysis/checkers/declaration/FirFunctionReturnChecker.kt
 * Copyright 2010-2021 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-02 slice: compare the resolved return expression
 * type with the function's return type (the FIR checker uses isSubtypeForTypeMismatch and
 * fullyExpandedType; this slice has only non-nullable primitive Int/Boolean/Unit logical types,
 * so exact logical-type identity is the corresponding subtype check), and require a return
 * statement for non-Unit block bodies (FirFunctionReturnChecker.checkHasReturnIfBlock,
 * without the CFG/dead-code analysis of the full checker).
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
