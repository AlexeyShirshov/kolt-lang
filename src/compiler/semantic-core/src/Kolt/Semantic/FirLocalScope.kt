/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/providers/src/org/jetbrains/kotlin/fir/scopes/impl/FirLocalScope.kt
 * Copyright 2010-2021 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-02 slice: immutable local scopes storing
 * variables and functions by name with FIR's store, process and mayContainName contract.
 * Classifier/type-alias/backing-field storage and persistent collections are omitted.
 */

package Kolt.Semantic

class FirLocalScope(
    val properties: List<FirVariableSymbol>,
    val functions: List<FirNamedFunctionSymbol>
) : FirScope() {
    fun storeFunction(function: FirNamedFunctionSymbol): FirLocalScope {
        val next = mutableListOf<FirNamedFunctionSymbol>()
        var i = 0
        while (i < functions.size) {
            next.add(functions[i])
            i = i + 1
        }
        next.add(function)
        return FirLocalScope(properties, next)
    }

    fun storeVariable(variable: FirVariableSymbol): FirLocalScope {
        val next = mutableListOf<FirVariableSymbol>()
        var i = 0
        while (i < properties.size) {
            next.add(properties[i])
            i = i + 1
        }
        next.add(variable)
        return FirLocalScope(next, functions)
    }

    override fun processFunctionsByName(name: String, processor: (FirNamedFunctionSymbol) -> Unit) {
        var i = 0
        while (i < functions.size) {
            val function = functions[i]
            if (function.name == name) {
                processor(function)
            }
            i = i + 1
        }
    }

    override fun processPropertiesByName(name: String, processor: (FirVariableSymbol) -> Unit) {
        var i = 0
        while (i < properties.size) {
            val property = properties[i]
            if (property.name == name) {
                processor(property)
            }
            i = i + 1
        }
    }

    override fun mayContainName(name: String): Boolean {
        var i = 0
        while (i < properties.size) {
            if (properties[i].name == name) {
                return true
            }
            i = i + 1
        }
        i = 0
        while (i < functions.size) {
            if (functions[i].name == name) {
                return true
            }
            i = i + 1
        }
        return false
    }
}

fun newFirLocalScope(): FirLocalScope {
    val properties = mutableListOf<FirVariableSymbol>()
    val functions = mutableListOf<FirNamedFunctionSymbol>()
    return FirLocalScope(properties, functions)
}
