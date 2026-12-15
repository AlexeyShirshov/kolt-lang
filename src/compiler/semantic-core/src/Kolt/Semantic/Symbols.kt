/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/tree/src/org/jetbrains/kotlin/fir/symbols/impl/FirCallableSymbol.kt,
 * FirFunctionSymbol.kt and FirVariableSymbol.kt
 * Copyright 2010-2026 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-02/step-07 slices: a minimal FIR-style symbol model
 * carrying the source declaration identity, logical type, mutability, authored source span and
 * source file/package for cross-file call selection. Generic frames, receiver/context parameters,
 * status, contracts and lazy resolve phases are intentionally omitted; see PROVENANCE.md.
 */

package Kolt.Semantic

class LogicalType(val name: String)

fun logicalIntType(): LogicalType = LogicalType("Int")
fun logicalBooleanType(): LogicalType = LogicalType("Boolean")
fun logicalUnitType(): LogicalType = LogicalType("Unit")
fun logicalIntArrayType(): LogicalType = LogicalType("IntArray")
fun logicalAnyType(): LogicalType = LogicalType("Any?")

fun resolveLogicalType(typeName: String): LogicalType? {
    if (typeName == "Int") {
        return logicalIntType()
    }
    if (typeName == "Boolean") {
        return logicalBooleanType()
    }
    if (typeName == "Unit") {
        return logicalUnitType()
    }
    return null
}

// Bounded applicability of a source expression to a stdlib parameter: exact logical type, or the
// nullable Any parameter of selected stdlib functions (Kotlin value types are assignable to Any?).
fun isAssignableArgument(argument: LogicalType, parameter: LogicalType): Boolean {
    if (argument.name == parameter.name) {
        return true
    }
    return parameter.name == "Any?" || parameter.name == "Any"
}

fun resolveLocalDeclaredType(typeName: String): LogicalType? {
    if (typeName == "Int") {
        return logicalIntType()
    }
    if (typeName == "Boolean") {
        return logicalBooleanType()
    }
    if (typeName == "IntArray") {
        return logicalIntArrayType()
    }
    return null
}

abstract class FirBasedSymbol(
    val declarationId: String,
    val name: String,
    val sourceSpan: SourceSpan
)

class FirVariableSymbol(
    declarationId: String,
    name: String,
    val type: LogicalType,
    val nameSpan: SourceSpan,
    val typeSpan: SourceSpan,
    span: SourceSpan,
    val ownerDeclarationId: String,
    val isParameter: Boolean,
    val isMutable: Boolean
) : FirBasedSymbol(declarationId, name, span)

class FirNamedFunctionSymbol(
    declarationId: String,
    name: String,
    val logicalName: String,
    val parameters: List<FirVariableSymbol>,
    val returnType: LogicalType,
    val returnTypeSpan: SourceSpan,
    val nameSpan: SourceSpan,
    span: SourceSpan,
    val sourcePath: String,
    val packageName: String?
) : FirBasedSymbol(declarationId, name, span) {
    fun logicalSignature(): String {
        var text = logicalName + "("
        var i = 0
        while (i < parameters.size) {
            if (i > 0) {
                text = text + ", "
            }
            val parameter = parameters[i]
            text = text + parameter.name + ": " + parameter.type.name
            i = i + 1
        }
        return text + "): " + returnType.name
    }
}
