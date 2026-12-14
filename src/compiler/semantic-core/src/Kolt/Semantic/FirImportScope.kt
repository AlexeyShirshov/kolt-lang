/*
 * Adapted from JetBrains/kotlin v2.4.21 (9180ce6a7a7d3627f88b424717583f28ddca052d)
 * compiler/fir/providers/src/org/jetbrains/kotlin/fir/scopes/impl/FirExplicitSimpleImportingScope.kt
 * (simple imports grouped by imported simple name) and
 * compiler/fir/providers/src/org/jetbrains/kotlin/fir/scopes/impl/FirAbstractImportingScope.kt
 * (getStaticsScope/processCallablesFromImportsByName: an import qualified by a class resolves through
 * that class's statics scope and retains only static callables).
 * Copyright 2010-2021 JetBrains s.r.o. and Kotlin Programming Language contributors.
 * Use of this source code is governed by the Apache 2.0 license that can be found in the license/LICENSE.txt file.
 *
 * Kolt adaptation for the bounded #61 step-03 slice: explicit simple imports of the form
 * Namespace.Type.Member bind the public static callable family of one ordinary CLR owner type
 * imported from the target compile-reference set. The adapted mechanism is the importing-scope
 * lookup shape: candidate families are keyed by the imported simple name and exposed through
 * processFunctionsByName, while only static members are retained. Star imports, aliases,
 * top-level package callables, conflict resolvers, receivers and FIR sessions are omitted;
 * exact applicability filtering lives in AstBinder for the narrow primitive signature slice.
 */

package Kolt.Semantic

class ClrImportBinding(
    val simpleName: String,
    val owner: String,
    val candidates: List<ClrMethodSymbol>
)

class ClrImportLookupResult(
    val found: Boolean,
    val candidates: List<ClrMethodSymbol>
)

class FirImportScope(val bindings: List<ClrImportBinding>) {
    fun mayContainName(name: String): Boolean {
        var i = 0
        while (i < bindings.size) {
            if (bindings[i].simpleName == name) {
                return true
            }
            i = i + 1
        }
        return false
    }

    fun processFunctionsByName(name: String): ClrImportLookupResult {
        val result = mutableListOf<ClrMethodSymbol>()
        var found = false
        if (mayContainName(name)) {
            var i = 0
            while (i < bindings.size) {
                val binding = bindings[i]
                if (binding.simpleName == name) {
                    found = true
                    var candidateIndex = 0
                    while (candidateIndex < binding.candidates.size) {
                        result.add(binding.candidates[candidateIndex])
                        candidateIndex = candidateIndex + 1
                    }
                }
                i = i + 1
            }
        }
        return ClrImportLookupResult(found, result)
    }
}
