/*
 * Kolt-authored semantic binder for the bounded #61 step-02/step-03/step-05/step-06/step-07/step-08 slices.
 * Input: the real #59 typed AST obtained through the typed CLR API
 * (KoltFrontend.CheckExecutable -> ExecutableCheckResult.SourceFile) for one or more source files.
 * Output: a bound model with logical signatures, exact source declaration links, package/import
 * bindings (source, selected stdlib, separately compiled Kolt library metadata and target CLR), original AST spans, target CLR call
 * identities, conditional/while statements, initialized local declarations, assignments and
 * Unit expression statements, IntArray construction/size/index operations resolved from target
 * compile references, binary operations, same-file/imported Kotlin calls, selected stdlib
 * function calls and return-reachability flow facts, or source-located semantic diagnostics.
 *
 * The name-resolution, return-checking, call-applicability and flow mechanisms are
 * adapted from FIR sources pinned in PROVENANCE.md; the model has no dependency on BIR/CIR.
 */

package Kolt.Semantic

import Kolt.Frontend.KoltFrontend
import Kolt.Frontend.Syntax.SourceFile
import Kolt.Frontend.Syntax.FunctionDecl
import Kolt.Frontend.Syntax.Parameter
import Kolt.Frontend.Syntax.TypeRef
import Kolt.Frontend.Syntax.Stmt
import Kolt.Frontend.Syntax.ReturnStmt
import Kolt.Frontend.Syntax.LocalDecl
import Kolt.Frontend.Syntax.ExpressionStmt
import Kolt.Frontend.Syntax.AssignmentStmt
import Kolt.Frontend.Syntax.IfStmt
import Kolt.Frontend.Syntax.WhileStmt
import Kolt.Frontend.Syntax.Expr
import Kolt.Frontend.Syntax.NameExpr
import Kolt.Frontend.Syntax.IntLiteral
import Kolt.Frontend.Syntax.BoolLiteral
import Kolt.Frontend.Syntax.CallExpr
import Kolt.Frontend.Syntax.MemberAccessExpr
import Kolt.Frontend.Syntax.IndexExpr
import Kolt.Frontend.Syntax.BinaryExpr
import Kolt.Frontend.Syntax.UnaryExpr
import Kolt.Frontend.Syntax.IfExpr
import Kolt.Frontend.Syntax.ErrorExpr
import Microsoft.CodeAnalysis.Text.TextSpan

fun spanOf(span: TextSpan): SourceSpan = SourceSpan(span.Start, span.Length)

class BindScopeState(var towerDataContext: FirTowerDataContext)

class SourceInput(val sourcePath: String, val sourceText: String)

class ModuleFunctionEntry(val signature: BoundSignature, val filePath: String)

class ClrImportSlot(val path: String, val span: SourceSpan, val resolutionIndex: Int)

class ParsedFileState(
    val input: SourceInput,
    val file: SourceFile,
    val packageName: String?
) {
    val signatures: MutableList<BoundSignature?> = mutableListOf<BoundSignature?>()
    var importScope: FirImportScope = FirImportScope(emptyList())
    val sourceImports: MutableList<BoundSourceImport> = mutableListOf<BoundSourceImport>()
    val stdlibImports: MutableList<BoundStdlibImport> = mutableListOf<BoundStdlibImport>()
    val metadataImports: MutableList<BoundMetadataImport> = mutableListOf<BoundMetadataImport>()
    val clrSlots: MutableList<ClrImportSlot> = mutableListOf<ClrImportSlot>()
    val clrBindings: MutableList<ClrImportBinding> = mutableListOf<ClrImportBinding>()
}

class AstBinder(
    val inputs: List<SourceInput>,
    val compileReferencePaths: List<String>
) {
    val diagnostics: MutableList<SemanticDiagnostic> = mutableListOf<SemanticDiagnostic>()
    private var currentSourcePath: String = ""
    private var currentSourceText: String = ""
    private var currentFileState: ParsedFileState? = null
    private var intArrayResolutionLoaded: Boolean = false
    private var intArrayResolution: IntArrayResolution? = null
    private var resolvedIntArrayDeclarations: IntArrayDeclarations? = null
    private val moduleFunctions: MutableList<ModuleFunctionEntry> = mutableListOf<ModuleFunctionEntry>()
    private val modulePackages: MutableList<String> = mutableListOf<String>()
    private val usedStdlibFunctions: MutableList<StdlibFunctionDeclaration> = mutableListOf<StdlibFunctionDeclaration>()
    private val stdlibResolutionCache: MutableMap<String, StdlibFunctionFamilyResolution> = mutableMapOf<String, StdlibFunctionFamilyResolution>()
    private val usedMetadataFunctions: MutableList<MetadataFunctionDeclaration> = mutableListOf<MetadataFunctionDeclaration>()
    private val metadataResolutionCache: MutableMap<String, MetadataFunctionFamilyResolution> = mutableMapOf<String, MetadataFunctionFamilyResolution>()
    // Bounded definite-assignment state for the function body currently being bound
    // (step 12): declaration ids definitely assigned (resp. assigned on some path)
    // reaching the current point. Branch/loop binding snapshots and merges these
    // lists; expressions never assign locals, so a single sequential pass suffices.
    private var definiteAssigned: MutableList<String> = mutableListOf<String>()
    private var maybeAssigned: MutableList<String> = mutableListOf<String>()

    private fun containsId(ids: List<String>, id: String): Boolean {
        var i = 0
        while (i < ids.size) {
            if (ids[i] == id) {
                return true
            }
            i = i + 1
        }
        return false
    }

    private fun addId(ids: MutableList<String>, id: String) {
        if (!containsId(ids, id)) {
            ids.add(id)
        }
    }

    private fun copyIds(ids: List<String>): MutableList<String> {
        val result = mutableListOf<String>()
        var i = 0
        while (i < ids.size) {
            result.add(ids[i])
            i = i + 1
        }
        return result
    }

    private fun intersectIds(first: List<String>, second: List<String>): MutableList<String> {
        val result = mutableListOf<String>()
        var i = 0
        while (i < first.size) {
            if (containsId(second, first[i])) {
                result.add(first[i])
            }
            i = i + 1
        }
        return result
    }

    private fun unionIds(first: List<String>, second: List<String>): MutableList<String> {
        val result = copyIds(first)
        var i = 0
        while (i < second.size) {
            addId(result, second[i])
            i = i + 1
        }
        return result
    }

    private fun markAssigned(declarationId: String) {
        addId(definiteAssigned, declarationId)
        addId(maybeAssigned, declarationId)
    }

    private fun topScopeContainsName(towerDataContext: FirTowerDataContext, name: String): Boolean {
        if (towerDataContext.localScopes.size == 0) {
            return false
        }
        val topScope = towerDataContext.localScopes[towerDataContext.localScopes.size - 1]
        var i = 0
        while (i < topScope.properties.size) {
            if (topScope.properties[i].name == name) {
                return true
            }
            i = i + 1
        }
        return false
    }

    private fun report(id: String, span: SourceSpan, message: String) {
        diagnostics.add(SemanticDiagnostic(id, message, span, currentSourcePath))
    }

    private fun intArrayDeclarations(usageSpan: SourceSpan, usage: String): IntArrayDeclarations? {
        if (!intArrayResolutionLoaded) {
            intArrayResolution = resolveIntArrayDeclarations(compileReferencePaths)
            intArrayResolutionLoaded = true
        }
        val loaded = intArrayResolution
        var errorText = "kotlin.IntArray declaration resolution failed"
        var declarations: IntArrayDeclarations? = null
        if (loaded != null) {
            if (loaded.error != null) {
                errorText = loaded.error
            } else {
                declarations = loaded.declarations
            }
        }
        if (declarations == null) {
            report("KSE0019", usageSpan, "kotlin.IntArray declaration resolution failed for " + usage + ": " + errorText)
            return null
        }
        resolvedIntArrayDeclarations = declarations
        return declarations
    }

    private fun containsName(names: List<String>, name: String): Boolean {
        var i = 0
        while (i < names.size) {
            if (names[i] == name) {
                return true
            }
            i = i + 1
        }
        return false
    }

    private fun startsWithPrefix(text: String, prefix: String): Boolean {
        if (text.length < prefix.length) {
            return false
        }
        var i = 0
        while (i < prefix.length) {
            if (text.substring(i, i + 1) != prefix.substring(i, i + 1)) {
                return false
            }
            i = i + 1
        }
        return true
    }

    private fun lastDotIndex(text: String): Int {
        var lastDot = -1
        var i = 0
        while (i < text.length) {
            if (text.substring(i, i + 1) == ".") {
                lastDot = i
            }
            i = i + 1
        }
        return lastDot
    }

    private fun packagePrefixOf(importPath: String): String? {
        val lastDot = lastDotIndex(importPath)
        if (lastDot <= 0) {
            return null
        }
        return importPath.substring(0, lastDot)
    }

    private fun simpleNameOf(importPath: String): String {
        val lastDot = lastDotIndex(importPath)
        if (lastDot < 0) {
            return importPath
        }
        return importPath.substring(lastDot + 1, importPath.length)
    }

    private fun isKotlinStdlibPackage(packageName: String): Boolean {
        return packageName == "kotlin" || startsWithPrefix(packageName, "kotlin.")
    }

    private fun sortedSourceInputs(): List<SourceInput> {
        val sorted = mutableListOf<SourceInput>()
        var copyIndex = 0
        while (copyIndex < inputs.size) {
            sorted.add(inputs[copyIndex])
            copyIndex = copyIndex + 1
        }
        var i = 1
        while (i < sorted.size) {
            val item = sorted[i]
            var j = i - 1
            while (j >= 0 && sorted[j].sourcePath > item.sourcePath) {
                sorted[j + 1] = sorted[j]
                j = j - 1
            }
            sorted[j + 1] = item
            i = i + 1
        }
        return sorted
    }

    private fun findModuleFunctionsByLogicalName(logicalName: String): List<ModuleFunctionEntry> {
        val result = mutableListOf<ModuleFunctionEntry>()
        var i = 0
        while (i < moduleFunctions.size) {
            if (moduleFunctions[i].signature.symbol.logicalName == logicalName) {
                result.add(moduleFunctions[i])
            }
            i = i + 1
        }
        return result
    }

    // Step 15: overload identity for source declarations is the parameter-type list.
    // Two declarations with the same name are overloads only when their parameter
    // type lists differ; identical parameter lists are duplicates (KSE0005), exactly
    // as before overload support. Return type alone never distinguishes.
    private fun parameterTypesKey(symbol: FirNamedFunctionSymbol): String {
        var text = ""
        var i = 0
        while (i < symbol.parameters.size) {
            if (i > 0) {
                text = text + ","
            }
            text = text + symbol.parameters[i].type.name
            i = i + 1
        }
        return text
    }

    private fun targetsHaveDuplicateSignature(targets: List<FirNamedFunctionSymbol>): Boolean {
        var i = 0
        while (i < targets.size) {
            var j = i + 1
            while (j < targets.size) {
                if (parameterTypesKey(targets[i]) == parameterTypesKey(targets[j])) {
                    return true
                }
                j = j + 1
            }
            i = i + 1
        }
        return false
    }

    private fun sameSourceTargets(
        first: List<FirNamedFunctionSymbol>,
        second: List<FirNamedFunctionSymbol>
    ): Boolean {
        if (first.size != second.size) {
            return false
        }
        var i = 0
        while (i < first.size) {
            var found = false
            var j = 0
            while (j < second.size) {
                if (second[j].declarationId == first[i].declarationId) {
                    found = true
                }
                j = j + 1
            }
            if (!found) {
                return false
            }
            i = i + 1
        }
        return true
    }

    private fun resolveStdlibFamily(packageName: String, functionName: String): StdlibFunctionFamilyResolution {
        val key = packageName + "|" + functionName
        val cached = stdlibResolutionCache[key]
        if (cached != null) {
            return cached
        }
        val resolution = resolveStdlibFunctionFamily(compileReferencePaths, packageName, functionName)
        stdlibResolutionCache[key] = resolution
        return resolution
    }

    private fun resolveMetadataFamily(packageName: String, functionName: String): MetadataFunctionFamilyResolution {
        val key = packageName + "|" + functionName
        val cached = metadataResolutionCache[key]
        if (cached != null) {
            return cached
        }
        val resolution = resolveMetadataFunctionFamily(compileReferencePaths, packageName, functionName)
        metadataResolutionCache[key] = resolution
        return resolution
    }

    private fun addUsedMetadataDeclaration(declaration: MetadataFunctionDeclaration) {
        var i = 0
        while (i < usedMetadataFunctions.size) {
            val existing = usedMetadataFunctions[i]
            if (existing.declarationId == declaration.declarationId &&
                existing.clrSignature == declaration.clrSignature &&
                existing.assemblyName == declaration.assemblyName) {
                return
            }
            i = i + 1
        }
        usedMetadataFunctions.add(declaration)
    }

    private fun addUsedStdlibDeclaration(declaration: StdlibFunctionDeclaration) {
        var i = 0
        while (i < usedStdlibFunctions.size) {
            val existing = usedStdlibFunctions[i]
            if (existing.declarationId == declaration.declarationId &&
                existing.clrSignature == declaration.clrSignature &&
                existing.assemblyName == declaration.assemblyName) {
                return
            }
            i = i + 1
        }
        usedStdlibFunctions.add(declaration)
    }

    private fun addSourceImportByName(
        state: ParsedFileState,
        simpleName: String,
        binding: BoundSourceImport
    ) {
        var i = 0
        while (i < state.sourceImports.size) {
            val existing = state.sourceImports[i]
            if (existing.simpleName == simpleName && existing !== binding &&
                !sameSourceTargets(existing.targets, binding.targets)) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous source import '" + sanitizeMetadataName(binding.path) + "': simple name '" + simpleName +
                        "' is already bound to '" + sanitizeMetadataName(existing.path) + "'"
                )
            }
            i = i + 1
        }
        i = 0
        while (i < state.stdlibImports.size) {
            if (state.stdlibImports[i].simpleName == simpleName) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous import for simple name '" + simpleName + "': source import '" +
                        sanitizeMetadataName(binding.path) + "' conflicts with standard-library import '" +
                        sanitizeMetadataName(state.stdlibImports[i].path) + "'"
                )
            }
            i = i + 1
        }
        i = 0
        while (i < state.clrBindings.size) {
            if (state.clrBindings[i].simpleName == simpleName) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous import for simple name '" + simpleName + "': source import '" +
                        sanitizeMetadataName(binding.path) + "' conflicts with CLR import"
                )
            }
            i = i + 1
        }
        state.sourceImports.add(binding)
    }

    private fun addStdlibImportByName(
        state: ParsedFileState,
        simpleName: String,
        binding: BoundStdlibImport
    ) {
        var i = 0
        while (i < state.stdlibImports.size) {
            val existing = state.stdlibImports[i]
            if (existing.simpleName == simpleName && existing !== binding) {
                var same = existing.declarations.size == binding.declarations.size
                if (same) {
                    var d = 0
                    while (d < existing.declarations.size) {
                        if (existing.declarations[d].declarationId != binding.declarations[d].declarationId ||
                            existing.declarations[d].clrSignature != binding.declarations[d].clrSignature) {
                            same = false
                        }
                        d = d + 1
                    }
                }
                if (!same) {
                    report(
                        "KSE0020",
                        binding.span,
                        "ambiguous standard-library import for simple name '" + simpleName + "': '" +
                            sanitizeMetadataName(binding.path) + "' conflicts with '" +
                            sanitizeMetadataName(existing.path) + "'"
                    )
                }
            }
            i = i + 1
        }
        i = 0
        while (i < state.sourceImports.size) {
            if (state.sourceImports[i].simpleName == simpleName) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous import for simple name '" + simpleName + "': standard-library import '" +
                        sanitizeMetadataName(binding.path) + "' conflicts with source import '" +
                        sanitizeMetadataName(state.sourceImports[i].path) + "'"
                )
            }
            i = i + 1
        }
        i = 0
        while (i < state.clrBindings.size) {
            if (state.clrBindings[i].simpleName == simpleName) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous import for simple name '" + simpleName + "': standard-library import '" +
                        sanitizeMetadataName(binding.path) + "' conflicts with CLR import"
                )
            }
            i = i + 1
        }
        state.stdlibImports.add(binding)
    }

    private fun addMetadataImportByName(
        state: ParsedFileState,
        simpleName: String,
        binding: BoundMetadataImport
    ) {
        var i = 0
        while (i < state.metadataImports.size) {
            val existing = state.metadataImports[i]
            if (existing.simpleName == simpleName && existing !== binding) {
                var same = existing.declarations.size == binding.declarations.size
                if (same) {
                    var d = 0
                    while (d < existing.declarations.size) {
                        if (existing.declarations[d].declarationId != binding.declarations[d].declarationId ||
                            existing.declarations[d].clrSignature != binding.declarations[d].clrSignature ||
                            existing.declarations[d].assemblyName != binding.declarations[d].assemblyName) {
                            same = false
                        }
                        d = d + 1
                    }
                }
                if (!same) {
                    report(
                        "KSE0020",
                        binding.span,
                        "ambiguous Kolt library import for simple name '" + simpleName + "': '" +
                            sanitizeMetadataName(binding.path) + "' conflicts with '" +
                            sanitizeMetadataName(existing.path) + "'"
                    )
                }
            }
            i = i + 1
        }
        i = 0
        while (i < state.sourceImports.size) {
            if (state.sourceImports[i].simpleName == simpleName) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous import for simple name '" + simpleName + "': Kolt library import '" +
                        sanitizeMetadataName(binding.path) + "' conflicts with source import '" +
                        sanitizeMetadataName(state.sourceImports[i].path) + "'"
                )
            }
            i = i + 1
        }
        i = 0
        while (i < state.stdlibImports.size) {
            if (state.stdlibImports[i].simpleName == simpleName) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous import for simple name '" + simpleName + "': Kolt library import '" +
                        sanitizeMetadataName(binding.path) + "' conflicts with standard-library import '" +
                        sanitizeMetadataName(state.stdlibImports[i].path) + "'"
                )
            }
            i = i + 1
        }
        i = 0
        while (i < state.clrBindings.size) {
            if (state.clrBindings[i].simpleName == simpleName) {
                report(
                    "KSE0020",
                    binding.span,
                    "ambiguous import for simple name '" + simpleName + "': Kolt library import '" +
                        sanitizeMetadataName(binding.path) + "' conflicts with CLR import"
                )
            }
            i = i + 1
        }
        state.metadataImports.add(binding)
    }

    fun bind(): BindResult {
        val sortedInputs = sortedSourceInputs()
        val parsedFiles = mutableListOf<ParsedFileState>()
        val admissionDiagnostics = mutableListOf<SemanticDiagnostic>()
        var inputIndex = 0
        while (inputIndex < sortedInputs.size) {
            val input = sortedInputs[inputIndex]
            val check = KoltFrontend.CheckExecutable(input.sourceText, input.sourcePath)
            var di = 0
            val returnedDiagnostics = check.Diagnostics
            while (di < returnedDiagnostics.Length) {
                val diagnostic = returnedDiagnostics[di]
                val diagnosticSpan = diagnostic.Location.SourceSpan
                admissionDiagnostics.add(
                    SemanticDiagnostic(
                        diagnostic.Id,
                        diagnostic.GetMessage(),
                        SourceSpan(diagnosticSpan.Start, diagnosticSpan.Length),
                        input.sourcePath
                    )
                )
                di = di + 1
            }
            val file = check.SourceFile
            if (!check.HasErrors && file != null) {
                val state = ParsedFileState(input, file, file.PackageName)
                parsedFiles.add(state)
                val packageName = file.PackageName
                if (packageName != null && packageName.length > 0 && !containsName(modulePackages, packageName)) {
                    modulePackages.add(packageName)
                }
            }
            inputIndex = inputIndex + 1
        }
        if (admissionDiagnostics.size > 0) {
            return BindResult(null, admissionDiagnostics)
        }

        // First pass: bind every function signature/symbol across all source files so calls
        // (including recursion, forward and cross-file references) resolve to an exact source
        // declaration identity independent of input file order.
        var fileIndex = 0
        while (fileIndex < parsedFiles.size) {
            val state = parsedFiles[fileIndex]
            currentSourcePath = state.input.sourcePath
            currentSourceText = state.input.sourceText
            val seenFunctionSignatures = mutableListOf<String>()
            var fi = 0
            while (fi < state.file.Functions.Count) {
                val signature = bindSignature(state.file.Functions[fi], state.packageName, seenFunctionSignatures)
                state.signatures.add(signature)
                if (signature != null) {
                    moduleFunctions.add(ModuleFunctionEntry(signature, state.input.sourcePath))
                }
                fi = fi + 1
            }
            fileIndex = fileIndex + 1
        }

        // Step 15: cross-file duplicates are keyed by logical name + parameter types.
        // Same name with different parameter types across files is an overload (allowed);
        // the identical signature in another file remains the KSE0005 duplicate below.
        val seenLogicalSignatures = mutableListOf<String>()
        val seenLogicalPaths = mutableListOf<String>()
        var moduleIndex = 0
        while (moduleIndex < moduleFunctions.size) {
            val entry = moduleFunctions[moduleIndex]
            val signatureKey = entry.signature.symbol.logicalName + "(" +
                parameterTypesKey(entry.signature.symbol) + ")"
            val seenIndex = seenLogicalSignatures.indexOf(signatureKey)
            if (seenIndex >= 0) {
                if (seenLogicalPaths[seenIndex] != entry.filePath) {
                    currentSourcePath = entry.filePath
                    report(
                        "KSE0005",
                        entry.signature.symbol.nameSpan,
                        "duplicate function declaration '" + entry.signature.symbol.logicalName + "' across source files"
                    )
                }
            } else {
                seenLogicalSignatures.add(signatureKey)
                seenLogicalPaths.add(entry.filePath)
            }
            moduleIndex = moduleIndex + 1
        }

        // Resolve each file's imports: source declarations in this compilation, selected stdlib
        // top-level functions from Kolt.Private.Stdlib metadata, or existing CLR member imports.
        val allClrPaths = mutableListOf<String>()
        fileIndex = 0
        while (fileIndex < parsedFiles.size) {
            val state = parsedFiles[fileIndex]
            currentSourcePath = state.input.sourcePath
            currentSourceText = state.input.sourceText
            var importIndex = 0
            while (importIndex < state.file.Imports.Count) {
                val importDecl = state.file.Imports[importIndex]
                val path = importDecl.Path
                val importSpan = spanOf(importDecl.Span)
                val simpleName = simpleNameOf(path)
                val logicalMatches = findModuleFunctionsByLogicalName(path)
                val splitPackage = packagePrefixOf(path)
                val inSourcePackage = splitPackage != null && containsName(modulePackages, splitPackage)
                if (logicalMatches.size > 0 || inSourcePackage) {
                    if (logicalMatches.size >= 1) {
                        val targets = mutableListOf<FirNamedFunctionSymbol>()
                        var matchIndex = 0
                        while (matchIndex < logicalMatches.size) {
                            targets.add(logicalMatches[matchIndex].signature.symbol)
                            matchIndex = matchIndex + 1
                        }
                        if (targetsHaveDuplicateSignature(targets)) {
                            report(
                                "KSE0020",
                                importSpan,
                                "ambiguous source import '" + sanitizeMetadataName(path) + "': " +
                                    logicalMatches.size.toString() + " declarations in this compilation"
                            )
                        } else {
                            val binding = BoundSourceImport(path, importSpan, simpleName, targets[0], targets)
                            addSourceImportByName(state, simpleName, binding)
                        }
                    } else {
                        report(
                            "KSE0020",
                            importSpan,
                            "unresolved source import '" + sanitizeMetadataName(path) +
                                "' in source packages of this compilation"
                        )
                    }
                } else if (splitPackage != null && isKotlinStdlibPackage(splitPackage)) {
                    if (simpleName.length == 0) {
                        report(
                            "KSE0021",
                            importSpan,
                            "unresolved or unsupported standard-library import '" + sanitizeMetadataName(path) + "'"
                        )
                    } else {
                        val resolution = resolveStdlibFamily(splitPackage, simpleName)
                        var problem = resolution.error
                        if (problem == null && resolution.candidates.size == 0) {
                            problem = "standard-library function '" + sanitizeMetadataName(path) +
                                "' was not found in Kolt.Private.Stdlib within target compile references"
                        }
                        if (problem != null) {
                            report(
                                "KSE0021",
                                importSpan,
                                "standard-library import '" + sanitizeMetadataName(path) + "' failed: " + problem
                            )
                        } else {
                            val binding = BoundStdlibImport(path, importSpan, simpleName, resolution.candidates)
                            addStdlibImportByName(state, simpleName, binding)
                        }
                    }
                } else {
                    // Separately compiled Kolt library (step 08): resolve the logical
                    // import from producer metadata carriers in the exact target compile
                    // references. A carrier-bearing namespace/name match binds here; a
                    // malformed/missing/conflicting identity fact is a KSE0024 refusal.
                    // No match at all falls through to the existing CLR import path
                    // unchanged (ordinary CLR members never gain a Kolt identity).
                    var metadataHandled = false
                    if (splitPackage != null) {
                        val metadataResolution = resolveMetadataFamily(splitPackage, simpleName)
                        if (metadataResolution.error != null) {
                            report(
                                "KSE0024",
                                importSpan,
                                "Kolt library import '" + sanitizeMetadataName(path) + "' failed: " +
                                    metadataResolution.error
                            )
                            metadataHandled = true
                        } else if (metadataResolution.candidates.size > 0) {
                            val binding = BoundMetadataImport(path, importSpan, simpleName, metadataResolution.candidates)
                            addMetadataImportByName(state, simpleName, binding)
                            metadataHandled = true
                        }
                    }
                    if (!metadataHandled) {
                        val resolutionIndex = allClrPaths.size
                        allClrPaths.add(path)
                        state.clrSlots.add(ClrImportSlot(path, importSpan, resolutionIndex))
                    }
                }
                importIndex = importIndex + 1
            }
            fileIndex = fileIndex + 1
        }

        if (allClrPaths.size > 0) {
            val importResolutions = resolveClrImports(allClrPaths, compileReferencePaths)
            if (parsedFiles.size > 0) {
                currentSourcePath = parsedFiles[0].input.sourcePath
            }
            var metadataErrorIndex = 0
            while (metadataErrorIndex < importResolutions.metadataErrors.size) {
                report(
                    "KSE0010",
                    SourceSpan(0, 0),
                    importResolutions.metadataErrors[metadataErrorIndex]
                )
                metadataErrorIndex = metadataErrorIndex + 1
            }
            fileIndex = 0
            while (fileIndex < parsedFiles.size) {
                val state = parsedFiles[fileIndex]
                currentSourcePath = state.input.sourcePath
                var slotIndex = 0
                while (slotIndex < state.clrSlots.size) {
                    val slot = state.clrSlots[slotIndex]
                    val resolution = importResolutions.resolutions[slot.resolutionIndex]
                    if (resolution.error != null) {
                        report("KSE0007", slot.span, resolution.error)
                    } else {
                        val memberName = resolution.memberName
                        val owner = resolution.owner
                        if (memberName != null && owner != null) {
                            val binding = ClrImportBinding(memberName, owner, resolution.candidates)
                            state.clrBindings.add(binding)
                            var sourceIndex = 0
                            while (sourceIndex < state.sourceImports.size) {
                                if (state.sourceImports[sourceIndex].simpleName == memberName) {
                                    report(
                                        "KSE0020",
                                        state.sourceImports[sourceIndex].span,
                                        "ambiguous import for simple name '" + memberName +
                                            "': source import conflicts with CLR import"
                                    )
                                }
                                sourceIndex = sourceIndex + 1
                            }
                            sourceIndex = 0
                            while (sourceIndex < state.stdlibImports.size) {
                                if (state.stdlibImports[sourceIndex].simpleName == memberName) {
                                    report(
                                        "KSE0020",
                                        state.stdlibImports[sourceIndex].span,
                                        "ambiguous import for simple name '" + memberName +
                                            "': standard-library import conflicts with CLR import"
                                    )
                                }
                                sourceIndex = sourceIndex + 1
                            }
                            sourceIndex = 0
                            while (sourceIndex < state.metadataImports.size) {
                                if (state.metadataImports[sourceIndex].simpleName == memberName) {
                                    report(
                                        "KSE0020",
                                        state.metadataImports[sourceIndex].span,
                                        "ambiguous import for simple name '" + memberName +
                                            "': Kolt library import conflicts with CLR import"
                                    )
                                }
                                sourceIndex = sourceIndex + 1
                            }
                        } else {
                            report(
                                "KSE0007",
                                slot.span,
                                "unresolved or unsupported CLR member import '" + sanitizeMetadataName(slot.path) + "'"
                            )
                        }
                    }
                    slotIndex = slotIndex + 1
                }
                fileIndex = fileIndex + 1
            }
        }

        fileIndex = 0
        while (fileIndex < parsedFiles.size) {
            val state = parsedFiles[fileIndex]
            state.importScope = FirImportScope(state.clrBindings)
            fileIndex = fileIndex + 1
        }

        val boundFiles = mutableListOf<BoundFile>()
        fileIndex = 0
        while (fileIndex < parsedFiles.size) {
            val state = parsedFiles[fileIndex]
            currentSourcePath = state.input.sourcePath
            currentSourceText = state.input.sourceText
            currentFileState = state
            val boundFunctions = mutableListOf<BoundFunction>()
            var bodyIndex = 0
            while (bodyIndex < state.file.Functions.Count) {
                val functionDecl = state.file.Functions[bodyIndex]
                val signature = state.signatures[bodyIndex]
                if (signature != null) {
                    val bound = bindFunctionBody(functionDecl, signature, state.importScope, state.signatures)
                    if (bound != null) {
                        boundFunctions.add(bound)
                    }
                }
                bodyIndex = bodyIndex + 1
            }
            boundFiles.add(
                BoundFile(
                    state.input.sourcePath,
                    state.packageName,
                    boundFunctions,
                    resolvedIntArrayDeclarations,
                    state.sourceImports,
                    state.stdlibImports,
                    state.metadataImports
                )
            )
            fileIndex = fileIndex + 1
        }

        if (diagnostics.size > 0) {
            return BindResult(null, diagnostics)
        }
        return BindResult(BoundCompilation(boundFiles, usedStdlibFunctions, usedMetadataFunctions), diagnostics)
    }

    private fun bindSignature(
        functionDecl: FunctionDecl,
        packageName: String?,
        seenFunctionSignatures: MutableList<String>
    ): BoundSignature? {
        val functionSpan = spanOf(functionDecl.Span)
        val nameSpan = spanOf(functionDecl.NameSpan)
        val logicalName = if (packageName != null) packageName + "." + functionDecl.Name else functionDecl.Name
        val functionDeclarationId = "kolt-source-v1:" + currentSourcePath + "#" + logicalName +
            "@" + functionSpan.start.toString() + ":" + functionSpan.length.toString()

        val returnTypeRef = functionDecl.ReturnType
        var returnType = logicalUnitType()
        var returnTypeSpan = SourceSpan(functionSpan.start, 0)
        if (returnTypeRef != null) {
            returnTypeSpan = spanOf(returnTypeRef.Span)
            val resolvedReturnType = resolveLogicalType(returnTypeRef.Name)
            if (resolvedReturnType == null) {
                report(
                    "KSE0002",
                    returnTypeSpan,
                    "unsupported return type '" + returnTypeRef.Name + "' in the bounded slice (supported: Int, Boolean, Unit)"
                )
                return null
            }
            returnType = resolvedReturnType
        }

        val parameterSymbols = mutableListOf<FirVariableSymbol>()
        val seenParameterNames = mutableListOf<String>()
        var parameterIndex = 0
        while (parameterIndex < functionDecl.Parameters.Count) {
            val parameter = functionDecl.Parameters[parameterIndex]
            val parameterNameSpan = spanOf(parameter.NameSpan)
            val parameterTypeSpan = spanOf(parameter.Type.Span)
            val parameterSpan = spanOf(parameter.Span)
            val parameterType = resolveLogicalType(parameter.Type.Name)
            if (parameterType == null || parameterType.name == "Unit") {
                report(
                    "KSE0002",
                    parameterTypeSpan,
                    "unsupported parameter type '" + parameter.Type.Name + "' in the bounded slice (supported: Int, Boolean)"
                )
                return null
            }
            if (containsName(seenParameterNames, parameter.Name)) {
                report("KSE0005", parameterNameSpan, "duplicate parameter '" + parameter.Name + "'")
                return null
            }
            seenParameterNames.add(parameter.Name)
            val parameterDeclarationId = functionDeclarationId + "/param/" + parameterIndex.toString() +
                "@" + parameterNameSpan.start.toString() + ":" + parameterNameSpan.length.toString()
            parameterSymbols.add(
                FirVariableSymbol(
                    parameterDeclarationId,
                    parameter.Name,
                    parameterType,
                    parameterNameSpan,
                    parameterTypeSpan,
                    parameterSpan,
                    functionDeclarationId,
                    true,
                    false
                )
            )
            parameterIndex = parameterIndex + 1
        }

        // Step 15: same-file overloads are allowed when the parameter-type list
        // differs; an identical name + parameter-type list is a duplicate (KSE0005).
        var signatureKey = functionDecl.Name + "("
        var signatureIndex = 0
        while (signatureIndex < parameterSymbols.size) {
            if (signatureIndex > 0) {
                signatureKey = signatureKey + ","
            }
            signatureKey = signatureKey + parameterSymbols[signatureIndex].type.name
            signatureIndex = signatureIndex + 1
        }
        signatureKey = signatureKey + ")"
        if (containsName(seenFunctionSignatures, signatureKey)) {
            report(
                "KSE0005",
                nameSpan,
                "duplicate function declaration '" + functionDecl.Name +
                    "' with identical parameter signature in the bounded slice"
            )
        }
        seenFunctionSignatures.add(signatureKey)

        val expressionBody = functionDecl.ExpressionBody
        if (expressionBody != null) {
            report(
                "KSE0002",
                spanOf(expressionBody.Span),
                "expression-body functions are not supported in the bounded slice"
            )
            return null
        }

        val boundParameters = mutableListOf<BoundParameter>()
        var i = 0
        while (i < parameterSymbols.size) {
            boundParameters.add(BoundParameter(parameterSymbols[i], i))
            i = i + 1
        }
        val functionSymbol = FirNamedFunctionSymbol(
            functionDeclarationId,
            functionDecl.Name,
            logicalName,
            parameterSymbols,
            returnType,
            returnTypeSpan,
            nameSpan,
            functionSpan,
            currentSourcePath,
            packageName
        )
        return BoundSignature(functionSymbol, boundParameters)
    }

    private fun bindFunctionBody(
        functionDecl: FunctionDecl,
        signature: BoundSignature,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundFunction? {
        val symbol = signature.symbol
        val parameterSymbols = symbol.parameters
        // Adapted FIR forFunctionBody/withParameters: every parameter is stored in a fresh
        // local scope before the body is resolved (BodyResolveContext.kt).
        var parameterScope = newFirLocalScope()
        var scopeIndex = 0
        while (scopeIndex < parameterSymbols.size) {
            parameterScope = parameterScope.storeVariable(parameterSymbols[scopeIndex])
            scopeIndex = scopeIndex + 1
        }
        val parameterTower = newFirTowerDataContext().addLocalScope(parameterScope)
        val bodyScopeState = BindScopeState(parameterTower.addLocalScope(newFirLocalScope()))
        definiteAssigned = mutableListOf<String>()
        maybeAssigned = mutableListOf<String>()
        var seedIndex = 0
        while (seedIndex < parameterSymbols.size) {
            markAssigned(parameterSymbols[seedIndex].declarationId)
            seedIndex = seedIndex + 1
        }

        val boundStatements = mutableListOf<BoundStatement>()
        var statementIndex = 0
        while (statementIndex < functionDecl.Body.Count) {
            val statement = functionDecl.Body[statementIndex]
            val boundStatement = bindStatement(
                statement,
                symbol.returnType,
                bodyScopeState,
                symbol.declarationId,
                importScope,
                signatures
            )
            if (boundStatement != null) {
                boundStatements.add(boundStatement)
            }
            statementIndex = statementIndex + 1
        }

        val canCompleteNormally = blockMayCompleteNormally(boundStatements)
        if (functionRequiresReturn(symbol.returnType) && canCompleteNormally) {
            report(
                "KSE0004",
                symbol.sourceSpan,
                "missing return in function '" + symbol.name + "' with return type " + symbol.returnType.name
            )
        }

        return BoundFunction(symbol, signature.parameters, boundStatements, canCompleteNormally)
    }

    private fun bindStatement(
        statement: Stmt,
        expectedReturnType: LogicalType,
        scopeState: BindScopeState,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundStatement? {
        if (statement is ReturnStmt) {
            return bindReturn(
                statement,
                expectedReturnType,
                scopeState.towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
        }
        if (statement is IfStmt) {
            return bindIf(
                statement,
                expectedReturnType,
                scopeState,
                ownerFunctionId,
                importScope,
                signatures
            )
        }
        if (statement is WhileStmt) {
            return bindWhile(
                statement,
                expectedReturnType,
                scopeState,
                ownerFunctionId,
                importScope,
                signatures
            )
        }
        if (statement is LocalDecl) {
            return bindLocalDecl(statement, scopeState, ownerFunctionId, importScope, signatures)
        }
        if (statement is AssignmentStmt) {
            return bindAssignment(statement, scopeState, ownerFunctionId, importScope, signatures)
        }
        if (statement is ExpressionStmt) {
            val expression = bindExpression(
                statement.Expression,
                scopeState.towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (expression == null) {
                return null
            }
            val statementSpan = spanOf(statement.Span)
            if (expression.type.name != "Unit") {
                report(
                    "KSE0002",
                    statementSpan,
                    "expression statement must have type Unit but found " + expression.type.name +
                        " in the bounded slice"
                )
                return null
            }
            return BoundExpressionStatement(statementSpan, expression)
        }
        reportUnsupportedStatement(statement)
        return null
    }

    private fun bindStatementList(
        statements: List<Stmt>,
        expectedReturnType: LogicalType,
        scopeState: BindScopeState,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): List<BoundStatement> {
        val result = mutableListOf<BoundStatement>()
        var i = 0
        while (i < statements.size) {
            val bound = bindStatement(
                statements[i],
                expectedReturnType,
                scopeState,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (bound != null) {
                result.add(bound)
            }
            i = i + 1
        }
        return result
    }

    private fun bindIf(
        statement: IfStmt,
        expectedReturnType: LogicalType,
        scopeState: BindScopeState,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundIf? {
        val statementSpan = spanOf(statement.Span)
        val condition = bindExpression(
            statement.Condition,
            scopeState.towerDataContext,
            ownerFunctionId,
            importScope,
            signatures
        )
        if (condition == null) {
            return null
        }
        if (condition.type.name != "Boolean") {
            report(
                "KSE0012",
                condition.span,
                "if condition must be Boolean but found " + condition.type.name
            )
        }
        val thenStatements = mutableListOf<Stmt>()
        var thenIndex = 0
        while (thenIndex < statement.ThenBody.Count) {
            thenStatements.add(statement.ThenBody[thenIndex])
            thenIndex = thenIndex + 1
        }
        val incomingDefinite = copyIds(definiteAssigned)
        val incomingMaybe = copyIds(maybeAssigned)
        val thenScope = BindScopeState(scopeState.towerDataContext.addLocalScope(newFirLocalScope()))
        val thenBody = bindStatementList(
            thenStatements,
            expectedReturnType,
            thenScope,
            ownerFunctionId,
            importScope,
            signatures
        )
        val thenDefinite = copyIds(definiteAssigned)
        val thenMaybe = copyIds(maybeAssigned)
        definiteAssigned = copyIds(incomingDefinite)
        maybeAssigned = copyIds(incomingMaybe)
        val elseDecl = statement.ElseBody
        var elseBody: List<BoundStatement>? = null
        if (elseDecl != null) {
            val elseStatements = mutableListOf<Stmt>()
            var elseIndex = 0
            while (elseIndex < elseDecl.Count) {
                elseStatements.add(elseDecl[elseIndex])
                elseIndex = elseIndex + 1
            }
            val elseScope = BindScopeState(scopeState.towerDataContext.addLocalScope(newFirLocalScope()))
            elseBody = bindStatementList(
                elseStatements,
                expectedReturnType,
                elseScope,
                ownerFunctionId,
                importScope,
                signatures
            )
        }
        val elseDefinite = copyIds(definiteAssigned)
        val elseMaybe = copyIds(maybeAssigned)
        // Step 15: only branches that can complete normally reach the join. A branch that
        // always returns (e.g. `if (flag) { return 1 } else { value = 9 }`) contributes
        // nothing at the join, so the other branch's assignments alone decide definite
        // assignment after the `if`; a missing `else` is the incoming path, which always
        // can complete. When neither branch completes, the join is unreachable and the
        // incoming sets are kept.
        val thenCompletes = blockMayCompleteNormally(thenBody)
        val elseCompletes = elseBody == null || blockMayCompleteNormally(elseBody)
        if (thenCompletes && elseCompletes) {
            definiteAssigned = intersectIds(thenDefinite, elseDefinite)
            maybeAssigned = unionIds(thenMaybe, elseMaybe)
        } else if (thenCompletes) {
            definiteAssigned = copyIds(thenDefinite)
            maybeAssigned = copyIds(thenMaybe)
        } else if (elseCompletes) {
            definiteAssigned = copyIds(elseDefinite)
            maybeAssigned = copyIds(elseMaybe)
        } else {
            definiteAssigned = copyIds(incomingDefinite)
            maybeAssigned = copyIds(incomingMaybe)
        }
        return BoundIf(statementSpan, condition, thenBody, elseBody)
    }

    private fun bindWhile(
        statement: WhileStmt,
        expectedReturnType: LogicalType,
        scopeState: BindScopeState,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundWhile? {
        val statementSpan = spanOf(statement.Span)
        val condition = bindExpression(
            statement.Condition,
            scopeState.towerDataContext,
            ownerFunctionId,
            importScope,
            signatures
        )
        if (condition == null) {
            return null
        }
        if (condition.type.name != "Boolean") {
            report(
                "KSE0012",
                condition.span,
                "while condition must be Boolean but found " + condition.type.name
            )
        }
        val bodyStatements = mutableListOf<Stmt>()
        var bodyIndex = 0
        while (bodyIndex < statement.Body.Count) {
            bodyStatements.add(statement.Body[bodyIndex])
            bodyIndex = bodyIndex + 1
        }
        val incomingDefinite = copyIds(definiteAssigned)
        val incomingMaybe = copyIds(maybeAssigned)
        val bodyScope = BindScopeState(scopeState.towerDataContext.addLocalScope(newFirLocalScope()))
        val body = bindStatementList(
            bodyStatements,
            expectedReturnType,
            bodyScope,
            ownerFunctionId,
            importScope,
            signatures
        )
        val bodyMaybe = copyIds(maybeAssigned)
        definiteAssigned = copyIds(incomingDefinite)
        maybeAssigned = unionIds(incomingMaybe, bodyMaybe)
        return BoundWhile(statementSpan, condition, body)
    }

    private fun bindLocalDecl(
        statement: LocalDecl,
        scopeState: BindScopeState,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundStatement? {
        val statementSpan = spanOf(statement.Span)
        val nameSpan = spanOf(statement.NameSpan)
        if (topScopeContainsName(scopeState.towerDataContext, statement.Name)) {
            report("KSE0005", nameSpan, "duplicate local declaration '" + statement.Name + "'")
            return null
        }
        val declaredTypeRef = statement.DeclaredType
        var declaredType: LogicalType? = null
        var declaredTypeSpan = SourceSpan(nameSpan.start + nameSpan.length, 0)
        if (declaredTypeRef != null) {
            declaredTypeSpan = spanOf(declaredTypeRef.Span)
            val resolvedType = resolveLocalDeclaredType(declaredTypeRef.Name)
            if (resolvedType == null) {
                report(
                    "KSE0002",
                    declaredTypeSpan,
                    "unsupported local type '" + declaredTypeRef.Name +
                        "' in the bounded slice (supported: Int, Boolean, IntArray)"
                )
                return null
            }
            if (resolvedType.name == "IntArray") {
                val facts = intArrayDeclarations(declaredTypeSpan, "local type IntArray")
                if (facts == null) {
                    return null
                }
            }
            declaredType = resolvedType
        }
        val initializerExpression = statement.Initializer
        if (initializerExpression == null) {
            val declaredKnown = declaredType
            if (declaredKnown == null) {
                report("KSE0002", statementSpan, "local declarations without an initializer are not supported in the bounded slice")
                return null
            }
            val pendingDeclarationId = ownerFunctionId + "/local@" +
                nameSpan.start.toString() + ":" + nameSpan.length.toString()
            val pendingSymbol = FirVariableSymbol(
                pendingDeclarationId,
                statement.Name,
                declaredKnown,
                nameSpan,
                declaredTypeSpan,
                statementSpan,
                ownerFunctionId,
                false,
                statement.IsMutable
            )
            scopeState.towerDataContext = scopeState.towerDataContext.storeVariableInTopScope(pendingSymbol)
            return BoundLocalDecl(statementSpan, pendingSymbol, true, null, null)
        }
        val initializer = bindExpression(
            initializerExpression,
            scopeState.towerDataContext,
            ownerFunctionId,
            importScope,
            signatures
        )
        if (initializer == null) {
            return null
        }
        val initializerSpan = spanOf(initializerExpression.Span)
        val declared = declaredType
        var localType = initializer.type
        if (declared != null) {
            if (declared.name != initializer.type.name) {
                report(
                    "KSE0013",
                    initializerSpan,
                    "local initializer type mismatch: expected " + declared.name +
                        " but found " + initializer.type.name
                )
                return null
            }
            localType = declared
        }
        if (localType.name == "Unit") {
            report("KSE0002", statementSpan, "local declarations of type Unit are not supported in the bounded slice")
            return null
        }
        val declarationId = ownerFunctionId + "/local@" +
            nameSpan.start.toString() + ":" + nameSpan.length.toString()
        val symbol = FirVariableSymbol(
            declarationId,
            statement.Name,
            localType,
            nameSpan,
            declaredTypeSpan,
            statementSpan,
            ownerFunctionId,
            false,
            statement.IsMutable
        )
        scopeState.towerDataContext = scopeState.towerDataContext.storeVariableInTopScope(symbol)
        markAssigned(symbol.declarationId)
        val hasDeclaredType = declaredTypeRef != null
        return BoundLocalDecl(statementSpan, symbol, hasDeclaredType, initializer, initializerSpan)
    }

    private fun bindAssignment(
        statement: AssignmentStmt,
        scopeState: BindScopeState,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundStatement? {
        val statementSpan = spanOf(statement.Span)
        val target = statement.Target
        if (target is NameExpr) {
            val targetSpan = spanOf(target.Span)
            val lookup = resolveLocalPropertyByTower(target.Name, scopeState.towerDataContext)
            if (!lookup.found) {
                report("KSE0001", targetSpan, "unresolved reference '" + target.Name + "'")
                return null
            }
            if (lookup.candidates.size != 1) {
                report("KSE0006", targetSpan, "ambiguous reference '" + target.Name + "'")
                return null
            }
            val symbol = lookup.candidates[0]
            val alreadyDefinite = containsId(definiteAssigned, symbol.declarationId)
            val alreadyMaybe = containsId(maybeAssigned, symbol.declarationId)
            if (!symbol.isMutable && (alreadyDefinite || alreadyMaybe)) {
                if (alreadyDefinite) {
                    report("KSE0016", targetSpan, "cannot assign to immutable local '" + target.Name + "'")
                } else {
                    report(
                        "KSE0016",
                        targetSpan,
                        "cannot assign to immutable local '" + target.Name + "': it may already have been assigned"
                    )
                }
                return null
            }
            val valueExpression = statement.Value
            val value = bindExpression(
                valueExpression,
                scopeState.towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (value == null) {
                return null
            }
            val valueSpan = spanOf(valueExpression.Span)
            if (value.type.name != symbol.type.name) {
                report(
                    "KSE0013",
                    valueSpan,
                    "assignment type mismatch: expected " + symbol.type.name +
                        " but found " + value.type.name
                )
                return null
            }
            markAssigned(symbol.declarationId)
            return BoundLocalAssign(statementSpan, symbol, targetSpan, value)
        }
        if (target is IndexExpr) {
            val targetSpan = spanOf(target.Span)
            val arrayExpression = bindExpression(
                target.Receiver,
                scopeState.towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (arrayExpression == null) {
                return null
            }
            val indexExpression = target.Index
            val index = bindExpression(
                indexExpression,
                scopeState.towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (index == null) {
                return null
            }
            val valueExpression = statement.Value
            val value = bindExpression(
                valueExpression,
                scopeState.towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (value == null) {
                return null
            }
            if (arrayExpression.type.name != "IntArray") {
                report(
                    "KSE0014",
                    arrayExpression.span,
                    "array index receiver must be IntArray but found " + arrayExpression.type.name
                )
                return null
            }
            if (index.type.name != "Int") {
                report(
                    "KSE0014",
                    spanOf(indexExpression.Span),
                    "array index must be Int but found " + index.type.name
                )
                return null
            }
            if (value.type.name != "Int") {
                report(
                    "KSE0015",
                    spanOf(valueExpression.Span),
                    "array element value must be Int but found " + value.type.name
                )
                return null
            }
            val declarations = intArrayDeclarations(targetSpan, "array element assignment")
            if (declarations == null) {
                return null
            }
            return BoundArraySet(statementSpan, targetSpan, arrayExpression, index, value, declarations.setDecl)
        }
        report("KSE0002", statementSpan, "unsupported assignment target in the bounded slice")
        return null
    }

    private fun bindReturn(
        statement: ReturnStmt,
        expectedReturnType: LogicalType,
        towerDataContext: FirTowerDataContext,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundReturn? {
        val returnSpan = spanOf(statement.Span)
        val valueExpression = statement.Value
        if (valueExpression == null) {
            val check = checkReturnExpressionType(logicalUnitType(), expectedReturnType)
            if (!check.compatible) {
                report(
                    "KSE0003",
                    returnSpan,
                    "return type mismatch: expected " + check.expected.name + " but found " + check.actual.name
                )
            }
            return BoundReturn(returnSpan, null)
        }

        val valueSpan = spanOf(valueExpression.Span)
        val boundValue = bindExpression(
            valueExpression,
            towerDataContext,
            ownerFunctionId,
            importScope,
            signatures
        )
        if (boundValue == null) {
            // Keep the return statement in the reachability shape so an expression error does
            // not additionally report the function as missing its return (diagnostics still
            // refuse the model and no BIR is emitted).
            return BoundReturn(returnSpan, null)
        }
        val check = checkReturnExpressionType(boundValue.type, expectedReturnType)
        if (!check.compatible) {
            report(
                "KSE0003",
                valueSpan,
                "return type mismatch: expected " + check.expected.name + " but found " + check.actual.name
            )
        }
        return BoundReturn(returnSpan, boundValue)
    }

    private fun bindExpression(
        expression: Expr,
        towerDataContext: FirTowerDataContext,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundExpression? {
        val span = spanOf(expression.Span)
        if (expression is NameExpr) {
            val referenceName = expression.Name
            val lookup = resolveLocalPropertyByTower(referenceName, towerDataContext)
            if (!lookup.found) {
                report("KSE0001", span, "unresolved reference '" + referenceName + "'")
                return null
            }
            if (lookup.candidates.size != 1) {
                report("KSE0006", span, "ambiguous reference '" + referenceName + "'")
                return null
            }
            val resolvedSymbol = lookup.candidates[0]
            if (!resolvedSymbol.isParameter && !containsId(definiteAssigned, resolvedSymbol.declarationId)) {
                report("KSE0027", span, "variable '" + referenceName + "' is used before definite assignment")
                return null
            }
            return BoundNameReference(span, referenceName, resolvedSymbol, ownerFunctionId)
        }
        if (expression is IntLiteral) {
            return BoundIntLiteral(span, expression.Value)
        }
        if (expression is BoolLiteral) {
            return BoundBoolLiteral(span, expression.Value)
        }
        if (expression is CallExpr) {
            return bindCall(expression, towerDataContext, ownerFunctionId, importScope, signatures)
        }
        if (expression is BinaryExpr) {
            return bindBinaryExpression(expression, towerDataContext, ownerFunctionId, importScope, signatures)
        }
        if (expression is MemberAccessExpr) {
            val receiver = bindExpression(
                expression.Receiver,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (receiver == null) {
                return null
            }
            val memberSpan = spanOf(expression.MemberSpan)
            if (receiver.type.name == "IntArray" && expression.MemberName == "size") {
                val declarations = intArrayDeclarations(span, "IntArray.size")
                if (declarations == null) {
                    return null
                }
                return BoundArraySize(span, receiver, spanOf(expression.Receiver.Span), declarations.sizeGetterDecl)
            }
            report(
                "KSE0017",
                memberSpan,
                "unsupported member access '" + expression.MemberName + "' on type " + receiver.type.name +
                    " in the bounded slice (supported: IntArray.size)"
            )
            return null
        }
        if (expression is IndexExpr) {
            val arrayExpression = bindExpression(
                expression.Receiver,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (arrayExpression == null) {
                return null
            }
            val indexExpression = expression.Index
            val index = bindExpression(
                indexExpression,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (index == null) {
                return null
            }
            if (arrayExpression.type.name != "IntArray") {
                report(
                    "KSE0014",
                    arrayExpression.span,
                    "array index receiver must be IntArray but found " + arrayExpression.type.name
                )
                return null
            }
            if (index.type.name != "Int") {
                report(
                    "KSE0014",
                    spanOf(indexExpression.Span),
                    "array index must be Int but found " + index.type.name
                )
                return null
            }
            val declarations = intArrayDeclarations(span, "array element read")
            if (declarations == null) {
                return null
            }
            return BoundArrayGet(span, arrayExpression, index, declarations.getDecl)
        }
        if (expression is UnaryExpr) {
            val operand = bindExpression(
                expression.Operand,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (operand == null) {
                return null
            }
            val op = expression.Operator
            if (op == "!" && operand.type.name == "Boolean") {
                return BoundUnary(span, op, operand, logicalBooleanType())
            }
            if ((op == "-" || op == "+") && operand.type.name == "Int") {
                return BoundUnary(span, op, operand, logicalIntType())
            }
            report(
                "KSE0002",
                span,
                "unary expression '" + op + "' is not supported in the bounded slice for operand type " +
                    operand.type.name
            )
            return null
        }
        if (expression is IfExpr) {
            val condition = bindExpression(
                expression.Condition,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (condition == null) {
                return null
            }
            if (condition.type.name != "Boolean") {
                report(
                    "KSE0012",
                    condition.span,
                    "if condition must be Boolean but found " + condition.type.name
                )
            }
            val thenBranch = bindExpression(
                expression.ThenBranch,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (thenBranch == null) {
                return null
            }
            val elseBranch = bindExpression(
                expression.ElseBranch,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (elseBranch == null) {
                return null
            }
            if (thenBranch.type.name != elseBranch.type.name) {
                report(
                    "KSE0028",
                    span,
                    "if expression branches have incompatible types: " + thenBranch.type.name +
                        " and " + elseBranch.type.name
                )
                return null
            }
            return BoundIfExpression(span, condition, thenBranch, elseBranch, thenBranch.type)
        }
        if (expression is ErrorExpr) {
            report("KSE0002", span, "error expression is not supported in the bounded slice")
            return null
        }
        report("KSE0002", span, "unsupported expression in the bounded slice")
        return null
    }

    private fun bindBinaryExpression(
        expression: BinaryExpr,
        towerDataContext: FirTowerDataContext,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundExpression? {
        val span = spanOf(expression.Span)
        val left = bindExpression(expression.Left, towerDataContext, ownerFunctionId, importScope, signatures)
        if (left == null) {
            return null
        }
        val right = bindExpression(expression.Right, towerDataContext, ownerFunctionId, importScope, signatures)
        if (right == null) {
            return null
        }
        val op = expression.Operator
        val leftType = left.type.name
        val rightType = right.type.name
        if (leftType == "Int" && rightType == "Int") {
            if (op == "+" || op == "-" || op == "*" || op == "/" || op == "%") {
                return BoundBinary(span, op, left, right, logicalIntType())
            }
            if (op == "<" || op == "<=" || op == ">" || op == ">=" || op == "==" || op == "!=") {
                return BoundBinary(span, op, left, right, logicalBooleanType())
            }
        }
        if (leftType == "Boolean" && rightType == "Boolean" && (op == "==" || op == "!=")) {
            return BoundBinary(span, op, left, right, logicalBooleanType())
        }
        if (leftType == "Boolean" && rightType == "Boolean" && (op == "&&" || op == "||")) {
            return BoundBinary(span, op, left, right, logicalBooleanType())
        }
        report(
            "KSE0002",
            span,
            "binary expressions are not supported in the bounded slice for operator '" + op +
                "' with operand types (" + leftType + ", " + rightType + ")"
        )
        return null
    }

    private fun findDeclaredFunctions(
        signatures: List<BoundSignature?>,
        name: String
    ): List<FirNamedFunctionSymbol> {
        val result = mutableListOf<FirNamedFunctionSymbol>()
        var i = 0
        while (i < signatures.size) {
            val signature = signatures[i]
            if (signature != null && signature.symbol.name == name) {
                result.add(signature.symbol)
            }
            i = i + 1
        }
        return result
    }

    // Step 15: select among same-name source declarations by exact signature
    // (arity + argument types). Never by name or declaration order: zero applicable
    // declarations is KSE0011, more than one is KSE0006, both at the call span.
    private fun selectSourceCall(
        callSpan: SourceSpan,
        calleeName: String,
        targets: List<FirNamedFunctionSymbol>,
        boundArguments: List<BoundExpression>
    ): BoundExpression? {
        val applicable = mutableListOf<FirNamedFunctionSymbol>()
        var targetIndex = 0
        while (targetIndex < targets.size) {
            val target = targets[targetIndex]
            var matches = boundArguments.size == target.parameters.size
            if (matches) {
                var argIndex = 0
                while (argIndex < boundArguments.size) {
                    if (boundArguments[argIndex].type.name != target.parameters[argIndex].type.name) {
                        matches = false
                    }
                    argIndex = argIndex + 1
                }
            }
            if (matches) {
                applicable.add(target)
            }
            targetIndex = targetIndex + 1
        }
        if (applicable.size == 0) {
            report(
                "KSE0011",
                callSpan,
                "no applicable Kotlin function declaration for call '" + calleeName +
                    "' with argument types (" + argumentTypesText(boundArguments) + ")"
            )
            return null
        }
        if (applicable.size > 1) {
            report(
                "KSE0006",
                callSpan,
                "ambiguous Kotlin function declaration for call '" + calleeName +
                    "': " + applicable.size.toString() + " applicable declarations"
            )
            return null
        }
        return BoundKotlinCall(callSpan, calleeName, boundArguments, applicable[0])
    }

    private fun selectStdlibCall(
        callSpan: SourceSpan,
        calleeName: String,
        boundArguments: List<BoundExpression>,
        candidates: List<StdlibFunctionDeclaration>
    ): BoundExpression? {
        val applicable = mutableListOf<StdlibFunctionDeclaration>()
        var candidateIndex = 0
        while (candidateIndex < candidates.size) {
            val candidate = candidates[candidateIndex]
            var matches = candidate.parameterTypes.size == boundArguments.size
            if (matches) {
                var argIndex = 0
                while (argIndex < boundArguments.size) {
                    if (!isAssignableArgument(
                            boundArguments[argIndex].type,
                            candidate.parameterTypes[argIndex]
                        )
                    ) {
                        matches = false
                    }
                    argIndex = argIndex + 1
                }
            }
            if (matches) {
                applicable.add(candidate)
            }
            candidateIndex = candidateIndex + 1
        }
        if (applicable.size == 0) {
            report(
                "KSE0022",
                callSpan,
                "no applicable standard-library function declaration for call '" + calleeName +
                    "' with argument types (" + argumentTypesText(boundArguments) +
                    ") in Kolt.Private.Stdlib target compile references"
            )
            return null
        }
        if (applicable.size > 1) {
            report(
                "KSE0023",
                callSpan,
                "ambiguous standard-library function declaration for call '" + calleeName +
                    "': " + applicable.size.toString() + " applicable declarations"
            )
            return null
        }
        val selected = applicable[0]
        addUsedStdlibDeclaration(selected)
        return BoundStdlibCall(callSpan, calleeName, boundArguments, selected)
    }

    private fun findSourceImport(simpleName: String): BoundSourceImport? {
        val state = currentFileState
        if (state == null) {
            return null
        }
        var found: BoundSourceImport? = null
        var i = 0
        while (i < state.sourceImports.size) {
            val binding = state.sourceImports[i]
            if (binding.simpleName == simpleName) {
                if (found == null) {
                    found = binding
                } else if (!sameSourceTargets(found.targets, binding.targets)) {
                    return null
                }
            }
            i = i + 1
        }
        return found
    }

    private fun findStdlibImport(simpleName: String): BoundStdlibImport? {
        val state = currentFileState
        if (state == null) {
            return null
        }
        var found: BoundStdlibImport? = null
        var i = 0
        while (i < state.stdlibImports.size) {
            val binding = state.stdlibImports[i]
            if (binding.simpleName == simpleName) {
                if (found == null) {
                    found = binding
                } else {
                    val first = found
                    var same = first.declarations.size == binding.declarations.size
                    if (same) {
                        var d = 0
                        while (d < first.declarations.size) {
                            if (first.declarations[d].declarationId != binding.declarations[d].declarationId ||
                                first.declarations[d].clrSignature != binding.declarations[d].clrSignature) {
                                same = false
                            }
                            d = d + 1
                        }
                    }
                    if (!same) {
                        return null
                    }
                }
            }
            i = i + 1
        }
        return found
    }

    private fun selectMetadataCall(
        callSpan: SourceSpan,
        calleeName: String,
        boundArguments: List<BoundExpression>,
        candidates: List<MetadataFunctionDeclaration>
    ): BoundExpression? {
        val applicable = mutableListOf<MetadataFunctionDeclaration>()
        var candidateIndex = 0
        while (candidateIndex < candidates.size) {
            val candidate = candidates[candidateIndex]
            var matches = candidate.parameterTypes.size == boundArguments.size
            if (matches) {
                var argIndex = 0
                while (argIndex < boundArguments.size) {
                    if (!isAssignableArgument(
                            boundArguments[argIndex].type,
                            candidate.parameterTypes[argIndex]
                        )
                    ) {
                        matches = false
                    }
                    argIndex = argIndex + 1
                }
            }
            if (matches) {
                applicable.add(candidate)
            }
            candidateIndex = candidateIndex + 1
        }
        if (applicable.size == 0) {
            report(
                "KSE0025",
                callSpan,
                "no applicable Kolt library function declaration for call '" + calleeName +
                    "' with argument types (" + argumentTypesText(boundArguments) +
                    ") in target compile references"
            )
            return null
        }
        if (applicable.size > 1) {
            report(
                "KSE0026",
                callSpan,
                "ambiguous Kolt library function declaration for call '" + calleeName +
                    "': " + applicable.size.toString() + " applicable declarations"
            )
            return null
        }
        val selected = applicable[0]
        addUsedMetadataDeclaration(selected)
        return BoundMetadataCall(callSpan, calleeName, boundArguments, selected)
    }

    private fun findMetadataImport(simpleName: String): BoundMetadataImport? {
        val state = currentFileState
        if (state == null) {
            return null
        }
        var found: BoundMetadataImport? = null
        var i = 0
        while (i < state.metadataImports.size) {
            val binding = state.metadataImports[i]
            if (binding.simpleName == simpleName) {
                if (found == null) {
                    found = binding
                } else {
                    val first = found
                    var same = first.declarations.size == binding.declarations.size
                    if (same) {
                        var d = 0
                        while (d < first.declarations.size) {
                            if (first.declarations[d].declarationId != binding.declarations[d].declarationId ||
                                first.declarations[d].clrSignature != binding.declarations[d].clrSignature ||
                                first.declarations[d].assemblyName != binding.declarations[d].assemblyName) {
                                same = false
                            }
                            d = d + 1
                        }
                    }
                    if (!same) {
                        return null
                    }
                }
            }
            i = i + 1
        }
        return found
    }

    private fun bindCall(
        call: CallExpr,
        towerDataContext: FirTowerDataContext,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundExpression? {
        val callSpan = spanOf(call.Span)
        val boundArguments = mutableListOf<BoundExpression>()
        var argumentIndex = 0
        while (argumentIndex < call.Arguments.Count) {
            val argumentExpression = call.Arguments[argumentIndex]
            val boundArgument = bindExpression(
                argumentExpression,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
            if (boundArgument == null) {
                return null
            }
            boundArguments.add(boundArgument)
            argumentIndex = argumentIndex + 1
        }

        val declared = findDeclaredFunctions(signatures, call.CalleeName)
        if (declared.size > 0) {
            return selectSourceCall(callSpan, call.CalleeName, declared, boundArguments)
        }

        val sourceImport = findSourceImport(call.CalleeName)
        if (sourceImport != null) {
            return selectSourceCall(callSpan, call.CalleeName, sourceImport.targets, boundArguments)
        }

        val stdlibImport = findStdlibImport(call.CalleeName)
        if (stdlibImport != null) {
            return selectStdlibCall(callSpan, call.CalleeName, boundArguments, stdlibImport.declarations)
        }

        val metadataImport = findMetadataImport(call.CalleeName)
        if (metadataImport != null) {
            return selectMetadataCall(callSpan, call.CalleeName, boundArguments, metadataImport.declarations)
        }

        val lookup = importScope.processFunctionsByName(call.CalleeName)
        if (lookup.found && lookup.candidates.size > 0) {
            val applicable = mutableListOf<ClrMethodSymbol>()
            var candidateIndex = 0
            while (candidateIndex < lookup.candidates.size) {
                val candidate = lookup.candidates[candidateIndex]
                var matches = candidate.supported && candidate.argumentTypes.size == boundArguments.size
                if (matches) {
                    var argIndex = 0
                    while (argIndex < boundArguments.size) {
                        if (candidate.argumentTypes[argIndex].name != boundArguments[argIndex].type.name) {
                            matches = false
                        }
                        argIndex = argIndex + 1
                    }
                }
                if (matches) {
                    applicable.add(candidate)
                }
                candidateIndex = candidateIndex + 1
            }

            if (applicable.size == 0) {
                report(
                    "KSE0008",
                    callSpan,
                    "no applicable public static CLR member for call '" + call.CalleeName +
                        "' with argument types (" + argumentTypesText(boundArguments) +
                        ") in target compile references"
                )
                return null
            }
            if (applicable.size > 1) {
                report(
                    "KSE0009",
                    callSpan,
                    "ambiguous public static CLR member for call '" + call.CalleeName +
                        "': " + applicable.size.toString() + " applicable declarations"
                )
                return null
            }
            return BoundCall(callSpan, call.CalleeName, boundArguments, applicable[0])
        }

        if (call.CalleeName == "IntArray") {
            val declarations = intArrayDeclarations(callSpan, "IntArray constructor")
            if (declarations == null) {
                return null
            }
            if (boundArguments.size != 1) {
                report(
                    "KSE0018",
                    callSpan,
                    "IntArray constructor expects (Int) but found arity " + boundArguments.size.toString()
                )
                return null
            }
            val sizeArgument = boundArguments[0]
            if (sizeArgument.type.name != "Int") {
                report(
                    "KSE0018",
                    sizeArgument.span,
                    "IntArray size argument must be Int but found " + sizeArgument.type.name
                )
                return null
            }
            return BoundIntArrayNew(callSpan, sizeArgument, declarations)
        }

        // Kotlin default-import package for the bounded stdlib slice: resolve the top-level
        // function family from the exact Kolt.Private.Stdlib binding metadata in the target
        // compile references (never from runtime assemblies or name/arity substitution).
        val defaultStdlib = resolveStdlibFamily("kotlin.io", call.CalleeName)
        if (defaultStdlib.error != null) {
            report(
                "KSE0021",
                callSpan,
                "standard-library declaration resolution failed for call '" + call.CalleeName +
                    "': " + defaultStdlib.error
            )
            return null
        }
        if (defaultStdlib.candidates.size > 0) {
            return selectStdlibCall(callSpan, call.CalleeName, boundArguments, defaultStdlib.candidates)
        }

        report(
            "KSE0008",
            callSpan,
            "no applicable public static CLR member for call '" + call.CalleeName +
                "' in target compile references"
        )
        return null
    }

    private fun argumentTypesText(arguments: List<BoundExpression>): String {
        var text = ""
        var i = 0
        while (i < arguments.size) {
            if (i > 0) {
                text = text + ", "
            }
            text = text + arguments[i].type.name
            i = i + 1
        }
        return text
    }

    private fun reportUnsupportedStatement(statement: Stmt) {
        val statementSpan = spanOf(statement.Span)
        if (statement is LocalDecl) {
            report("KSE0002", statementSpan, "local declarations are not supported in the bounded slice")
        } else if (statement is AssignmentStmt) {
            report("KSE0002", statementSpan, "assignments are not supported in the bounded slice")
        } else if (statement is ExpressionStmt) {
            report("KSE0002", statementSpan, "expression statements are not supported in the bounded slice")
        } else if (statement is IfStmt) {
            report("KSE0002", statementSpan, "if statements are not supported in the bounded slice")
        } else if (statement is WhileStmt) {
            report("KSE0002", statementSpan, "while statements are not supported in the bounded slice")
        } else {
            report("KSE0002", statementSpan, "unsupported statement in the bounded slice")
        }
    }
}

fun analyzeSources(inputs: List<SourceInput>, compileReferencePaths: List<String>): BindResult {
    val binder = AstBinder(inputs, compileReferencePaths)
    return binder.bind()
}

fun analyzeSource(sourcePath: String, sourceText: String): BindResult {
    return analyzeSource(sourcePath, sourceText, emptyList())
}

fun analyzeSource(
    sourcePath: String,
    sourceText: String,
    compileReferencePaths: List<String>
): BindResult {
    val inputs = mutableListOf<SourceInput>()
    inputs.add(SourceInput(sourcePath, sourceText))
    return analyzeSources(inputs, compileReferencePaths)
}
