/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/FirTowerResolveTask.kt
 * (TowerDataElementsForName.reversedFilteredLocalScopes) and
 * compiler/fir/resolve/src/org/jetbrains/kotlin/fir/resolve/calls/tower/TowerLevels.kt
 * (ScopeBasedTowerLevel.processPropertiesByName: stop at the first non-empty tower level)
 * Copyright 2010-2020 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-02 slice: local scopes are filtered from the
 * innermost scope outwards when mayContainName is true, and the first scope that yields
 * property candidates wins. Non-local levels, functions/calls and implicit receivers are omitted.
 */

package Kolt.Semantic

class TowerDataElementsForName(
    val name: String,
    val towerDataContext: FirTowerDataContext
) {
    val reversedFilteredLocalScopes: List<FirLocalScope>
        get() {
            val result = mutableListOf<FirLocalScope>()
            var i = towerDataContext.localScopes.size - 1
            while (i >= 0) {
                val localScope = towerDataContext.localScopes[i]
                if (localScope.mayContainName(name)) {
                    result.add(localScope)
                }
                i = i - 1
            }
            return result
        }
}

class LocalScopeLookupResult(
    val found: Boolean,
    val candidates: List<FirVariableSymbol>
)

fun resolveLocalPropertyByTower(
    name: String,
    towerDataContext: FirTowerDataContext
): LocalScopeLookupResult {
    val elements = TowerDataElementsForName(name, towerDataContext)
    val scopes = elements.reversedFilteredLocalScopes
    var i = 0
    while (i < scopes.size) {
        val candidates = scopes[i].getProperties(name)
        if (candidates.size > 0) {
            return LocalScopeLookupResult(true, candidates)
        }
        i = i + 1
    }
    val none = mutableListOf<FirVariableSymbol>()
    return LocalScopeLookupResult(false, none)
}
