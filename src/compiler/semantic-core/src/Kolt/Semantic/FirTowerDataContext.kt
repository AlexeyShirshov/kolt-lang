/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/semantics/src/org/jetbrains/kotlin/fir/declarations/ImplicitReceiverUtils.kt
 * (FirTowerDataContext.localScopes/addLocalScope) and
 * compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/transformers/body/resolve/BodyResolveContext.kt
 * (forFunctionBody/withParameters: parameters are stored in a fresh local scope before body resolution)
 * Copyright 2010-2026 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-02 slice: only the local-scope stack of the FIR
 * tower data context is represented; receivers, contexts and non-local elements are omitted.
 */

package Kolt.Semantic

class FirTowerDataContext(val localScopes: List<FirLocalScope>) {
    fun addLocalScope(localScope: FirLocalScope): FirTowerDataContext {
        val next = mutableListOf<FirLocalScope>()
        var i = 0
        while (i < localScopes.size) {
            next.add(localScopes[i])
            i = i + 1
        }
        next.add(localScope)
        return FirTowerDataContext(next)
    }

    fun storeVariableInTopScope(variable: FirVariableSymbol): FirTowerDataContext {
        if (localScopes.size == 0) {
            return addLocalScope(newFirLocalScope().storeVariable(variable))
        }
        val next = mutableListOf<FirLocalScope>()
        var i = 0
        while (i < localScopes.size - 1) {
            next.add(localScopes[i])
            i = i + 1
        }
        next.add(localScopes[localScopes.size - 1].storeVariable(variable))
        return FirTowerDataContext(next)
    }
}

fun newFirTowerDataContext(): FirTowerDataContext {
    val scopes = mutableListOf<FirLocalScope>()
    return FirTowerDataContext(scopes)
}
