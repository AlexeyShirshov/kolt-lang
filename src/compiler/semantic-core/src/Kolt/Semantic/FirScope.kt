/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/tree/src/org/jetbrains/kotlin/fir/scopes/FirScope.kt
 * Copyright 2010-2020 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-02 slice: the FIR scope lookup contract and
 * the getFunctions/getProperties processor helpers. Classifier/constructor scopes and
 * session-dependent scope copying are omitted; names are plain Kolt strings.
 */

package Kolt.Semantic

abstract class FirScope {
    open fun processFunctionsByName(name: String, processor: (FirNamedFunctionSymbol) -> Unit) {
    }

    open fun processPropertiesByName(name: String, processor: (FirVariableSymbol) -> Unit) {
    }

    open fun mayContainName(name: String): Boolean = true

    fun getFunctions(name: String): List<FirNamedFunctionSymbol> {
        val result = mutableListOf<FirNamedFunctionSymbol>()
        processFunctionsByName(name) { symbol -> result.add(symbol) }
        return result
    }

    fun getProperties(name: String): List<FirVariableSymbol> {
        val result = mutableListOf<FirVariableSymbol>()
        processPropertiesByName(name) { symbol -> result.add(symbol) }
        return result
    }
}
