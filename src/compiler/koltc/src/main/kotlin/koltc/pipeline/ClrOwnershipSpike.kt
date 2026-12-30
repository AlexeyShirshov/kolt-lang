@file:OptIn(org.jetbrains.kotlin.fir.symbols.SymbolInternals::class)

package koltc.pipeline

import org.jetbrains.kotlin.KtSourceElement
import org.jetbrains.kotlin.diagnostics.DiagnosticReporter
import org.jetbrains.kotlin.diagnostics.reportOn
import org.jetbrains.kotlin.fir.FirAnnotationContainer
import org.jetbrains.kotlin.fir.FirElement
import org.jetbrains.kotlin.fir.FirSession
import org.jetbrains.kotlin.fir.analysis.checkers.MppCheckerKind
import org.jetbrains.kotlin.fir.analysis.checkers.context.CheckerContext
import org.jetbrains.kotlin.fir.analysis.checkers.declaration.DeclarationCheckers
import org.jetbrains.kotlin.fir.analysis.checkers.declaration.FirDeclarationChecker
import org.jetbrains.kotlin.fir.analysis.diagnostics.FirErrors
import org.jetbrains.kotlin.fir.analysis.extensions.FirAdditionalCheckersExtension
import org.jetbrains.kotlin.fir.declarations.FirAnonymousFunction
import org.jetbrains.kotlin.fir.declarations.FirAnonymousObject
import org.jetbrains.kotlin.fir.declarations.FirClassLikeDeclaration
import org.jetbrains.kotlin.fir.declarations.FirFunction
import org.jetbrains.kotlin.fir.declarations.FirNamedFunction
import org.jetbrains.kotlin.fir.declarations.FirProperty
import org.jetbrains.kotlin.fir.declarations.FirRegularClass
import org.jetbrains.kotlin.fir.declarations.FirValueParameter
import org.jetbrains.kotlin.fir.declarations.FirVariable
import org.jetbrains.kotlin.fir.declarations.hasAnnotation
import org.jetbrains.kotlin.fir.expressions.FirAnonymousFunctionExpression
import org.jetbrains.kotlin.fir.expressions.FirAnonymousObjectExpression
import org.jetbrains.kotlin.fir.expressions.FirAugmentedAssignment
import org.jetbrains.kotlin.fir.expressions.FirBlock
import org.jetbrains.kotlin.fir.expressions.FirBooleanOperatorExpression
import org.jetbrains.kotlin.fir.expressions.FirCheckedSafeCallSubject
import org.jetbrains.kotlin.fir.expressions.FirCollectionLiteral
import org.jetbrains.kotlin.fir.expressions.FirComparisonExpression
import org.jetbrains.kotlin.fir.expressions.FirElvisExpression
import org.jetbrains.kotlin.fir.expressions.impl.FirElseIfTrueCondition
import org.jetbrains.kotlin.fir.expressions.FirEqualityOperatorCall
import org.jetbrains.kotlin.fir.expressions.FirExpression
import org.jetbrains.kotlin.fir.expressions.FirFunctionCall
import org.jetbrains.kotlin.fir.expressions.FirFunctionCallOrigin
import org.jetbrains.kotlin.fir.expressions.FirIncrementDecrementExpression
import org.jetbrains.kotlin.fir.expressions.FirLiteralExpression
import org.jetbrains.kotlin.fir.expressions.FirLoop
import org.jetbrains.kotlin.fir.expressions.FirQualifiedAccessExpression
import org.jetbrains.kotlin.fir.expressions.FirReturnExpression
import org.jetbrains.kotlin.fir.expressions.FirSafeCallExpression
import org.jetbrains.kotlin.fir.expressions.FirSmartCastExpression
import org.jetbrains.kotlin.fir.expressions.FirSpreadArgumentExpression
import org.jetbrains.kotlin.fir.expressions.FirStatement
import org.jetbrains.kotlin.fir.expressions.FirThrowExpression
import org.jetbrains.kotlin.fir.expressions.FirTryExpression
import org.jetbrains.kotlin.fir.expressions.FirVarargArgumentsExpression
import org.jetbrains.kotlin.fir.expressions.FirVariableAssignment
import org.jetbrains.kotlin.fir.expressions.FirWhenExpression
import org.jetbrains.kotlin.fir.expressions.FirWrappedExpression
import org.jetbrains.kotlin.fir.expressions.impl.FirResolvedArgumentList
import org.jetbrains.kotlin.fir.extensions.FirExtensionRegistrar
import org.jetbrains.kotlin.fir.references.FirResolvedNamedReference
import org.jetbrains.kotlin.fir.symbols.FirBasedSymbol
import org.jetbrains.kotlin.fir.symbols.impl.FirConstructorSymbol
import org.jetbrains.kotlin.fir.symbols.impl.FirFunctionSymbol
import org.jetbrains.kotlin.fir.symbols.impl.FirVariableSymbol
import org.jetbrains.kotlin.fir.types.ConeTypeParameterType
import org.jetbrains.kotlin.fir.visitors.FirDefaultVisitorVoid
import org.jetbrains.kotlin.name.ClassId
import org.jetbrains.kotlin.name.FqName

/**
 * Disposable FIR-level ownership spike (issue #48). Tracks `@Owned` / `@Borrowed` variables and
 * `@Owned` / `@Consume` / `@Borrowed` parameters (package `kolt.spike`) with a small intraprocedural
 * state machine and reports violations as [FirErrors.UNSUPPORTED] diagnostics prefixed with
 * "ownership spike: ". Activation is annotation-driven only: a function is analyzed only when it
 * carries a spike annotation on itself, one of its parameters, or a local it declares.
 *
 * Implementation hook (verified against kotlin-compiler-embeddable 2.4.21): [DeclarationCheckers]
 * `namedFunctionCheckers` + `anonymousFunctionCheckers` (NOT the umbrella `functionCheckers`, so
 * constructors are excluded) plus a `propertyCheckers` pass that rejects spike annotations on
 * class-member properties. Each checker creates a fresh [Analyzer] that walks the resolved
 * [FirFunction.body] block directly; there is no per-expression checker state to keep in sync.
 */
internal class ClrOwnershipSpike(session: FirSession) : FirAdditionalCheckersExtension(session) {
    object Registrar : FirExtensionRegistrar() {
        override fun ExtensionRegistrarContext.configurePlugin() {
            +FirAdditionalCheckersExtension.Factory(::ClrOwnershipSpike)
        }
    }

    override val declarationCheckers = object : DeclarationCheckers() {
        override val namedFunctionCheckers = setOf(NamedFunctionChecker)
        override val anonymousFunctionCheckers = setOf(AnonymousFunctionChecker)
        override val propertyCheckers = setOf(PropertyChecker)
    }

    private object NamedFunctionChecker : FirDeclarationChecker<FirNamedFunction>(MppCheckerKind.Common) {
        context(context: CheckerContext, reporter: DiagnosticReporter)
        override fun check(declaration: FirNamedFunction) {
            Analyzer(context.session, { source, message ->
                if (source != null) reporter.reportOn(source, FirErrors.UNSUPPORTED, message)
            }, declaration).run()
        }
    }

    private object AnonymousFunctionChecker : FirDeclarationChecker<FirAnonymousFunction>(MppCheckerKind.Common) {
        context(context: CheckerContext, reporter: DiagnosticReporter)
        override fun check(declaration: FirAnonymousFunction) {
            Analyzer(context.session, { source, message ->
                if (source != null) reporter.reportOn(source, FirErrors.UNSUPPORTED, message)
            }, declaration).run()
        }
    }

    private object PropertyChecker : FirDeclarationChecker<FirProperty>(MppCheckerKind.Common) {
        context(context: CheckerContext, reporter: DiagnosticReporter)
        override fun check(declaration: FirProperty) {
            // Local properties are owned by the per-function walk; member properties are rejected here.
            if (declaration.isLocal) return
            if (declaration.hasAnnotation(OWNED_ID, context.session) ||
                declaration.hasAnnotation(BORROWED_ID, context.session) ||
                declaration.hasAnnotation(CONSUME_ID, context.session)
            ) {
                reporter.reportOn(
                    declaration.source, FirErrors.UNSUPPORTED,
                    "ownership spike: property '${declaration.name.asString()}' annotated @Owned/@Borrowed/@Consume: " +
                        "only locals and parameters supported",
                )
            }
        }
    }

    internal companion object {
        val OWNED_ID: ClassId = ClassId.topLevel(FqName("kolt.spike.Owned"))
        val BORROWED_ID: ClassId = ClassId.topLevel(FqName("kolt.spike.Borrowed"))
        val CONSUME_ID: ClassId = ClassId.topLevel(FqName("kolt.spike.Consume"))
        const val PREFIX = "ownership spike: "

        fun spikeAnnotated(container: FirAnnotationContainer, session: FirSession): Boolean =
            container.hasAnnotation(OWNED_ID, session) ||
                container.hasAnnotation(BORROWED_ID, session) ||
                container.hasAnnotation(CONSUME_ID, session)
    }

    private enum class Kind { Owned, Borrowed }

    // Possible states of one tracked symbol. At any program point a symbol carries a SET:
    // branch joins union the branch sets, so a value discharged on only one path is
    // {Owned, Consumed}/{Owned, Moved} (possible obligation + possible terminal), and a value
    // discharged on every path with different terminals is {Moved, Consumed} ("discharged").
    private enum class State { Owned, Borrowed, Moved, Consumed }
    private enum class Role { Owned, Consume, Borrowed, None }

    private class Entry(
        val symbol: FirBasedSymbol<*>,
        val name: String,
        val kind: Kind,
        var states: MutableSet<State>,
        val source: KtSourceElement?,
        // For a Borrowed alias: the ultimate owner symbol it borrows from (borrow-of-borrow
        // resolves transitively). Null/self for owned-kind symbols and @Borrowed parameters.
        var origin: FirBasedSymbol<*>? = null,
        // A may-have-been-terminal diagnostic was already reported for this symbol: later
        // move/consume attempts settle it silently instead of cascading a second diagnostic.
        var mayHaveReported: Boolean = false,
        // A live-borrow diagnostic was already reported at this alias's owner site: defense-in-depth
        // reads of this alias after the owner's terminal transition are suppressed (one diagnostic).
        var borrowErrorReported: Boolean = false,
    )

    private data class Snap(
        val kind: Kind,
        val states: Set<State>,
        val name: String,
        val source: KtSourceElement?,
        val origin: FirBasedSymbol<*>?,
        val mayHaveReported: Boolean,
        val borrowErrorReported: Boolean,
    )

    /** Scans a subtree for declarations carrying spike annotations. */
    private class DeclScan(
        private val session: FirSession,
        private val stopAtNestedFunctions: Boolean,
        private val localsOnly: Boolean,
    ) : FirDefaultVisitorVoid() {
        var found: Boolean = false

        override fun visitElement(element: FirElement) {
            element.acceptChildren(this)
        }

        override fun visitProperty(property: FirProperty) {
            if ((!localsOnly || property.isLocal) && spikeAnnotated(property, session)) found = true
            super.visitProperty(property)
        }

        override fun visitValueParameter(valueParameter: FirValueParameter) {
            if (spikeAnnotated(valueParameter, session)) found = true
            super.visitValueParameter(valueParameter)
        }

        override fun visitNamedFunction(function: FirNamedFunction) {
            if (!stopAtNestedFunctions) super.visitNamedFunction(function)
        }

        override fun visitAnonymousFunction(function: FirAnonymousFunction) {
            if (!stopAtNestedFunctions) super.visitAnonymousFunction(function)
        }

        override fun visitAnonymousObject(anonymousObject: FirAnonymousObject) {
            if (!stopAtNestedFunctions) super.visitAnonymousObject(anonymousObject)
        }

        override fun visitRegularClass(regularClass: FirRegularClass) {
            if (!stopAtNestedFunctions) super.visitRegularClass(regularClass)
        }
    }

    /** Collects property-access reads of a given set of symbols anywhere in a subtree. */
    private class RefScan(
        private val tracked: Set<FirBasedSymbol<*>>,
    ) : FirDefaultVisitorVoid() {
        val hits = mutableListOf<Pair<FirBasedSymbol<*>, KtSourceElement?>>()

        override fun visitElement(element: FirElement) {
            element.acceptChildren(this)
        }

        override fun visitPropertyAccessExpression(expression: org.jetbrains.kotlin.fir.expressions.FirPropertyAccessExpression) {
            val symbol = (expression.calleeReference as? FirResolvedNamedReference)?.resolvedSymbol
            if (symbol != null && symbol in tracked) hits += symbol to expression.source
            super.visitPropertyAccessExpression(expression)
        }
    }

    /**
     * Pre-pass: last reference offset per variable symbol in one function body (nested functions are
     * separate checker invocations and are not descended into). A reference without a usable offset
     * records [Int.MAX_VALUE], conservatively keeping that alias live until its scope exit.
     */
    private class LastUseScan : FirDefaultVisitorVoid() {
        val lastUse = mutableMapOf<FirBasedSymbol<*>, Int>()

        override fun visitElement(element: FirElement) {
            element.acceptChildren(this)
        }

        override fun visitPropertyAccessExpression(expression: org.jetbrains.kotlin.fir.expressions.FirPropertyAccessExpression) {
            val symbol = (expression.calleeReference as? FirResolvedNamedReference)?.resolvedSymbol
            if (symbol is FirVariableSymbol<*>) {
                val offset = expression.source?.startOffset?.takeIf { it >= 0 } ?: Int.MAX_VALUE
                val previous = lastUse[symbol]
                if (previous == null || offset > previous) lastUse[symbol] = offset
            }
            super.visitPropertyAccessExpression(expression)
        }

        override fun visitNamedFunction(function: FirNamedFunction) = Unit
        override fun visitAnonymousFunction(function: FirAnonymousFunction) = Unit
        override fun visitAnonymousObject(anonymousObject: FirAnonymousObject) = Unit
        override fun visitRegularClass(regularClass: FirRegularClass) = Unit
    }

    private class Analyzer(
        private val session: FirSession,
        private val report: (KtSourceElement?, String) -> Unit,
        private val function: FirFunction,
    ) {
        private val entries = linkedMapOf<FirBasedSymbol<*>, Entry>()
        private val frames = mutableListOf<MutableSet<FirBasedSymbol<*>>>()
        private var returnsOwned: Boolean = false
        private var lastUseOffsets: Map<FirBasedSymbol<*>, Int> = emptyMap()

        fun run() {
            if (!involvesSpike(function)) return
            if (function.status.isSuspend) {
                err(function.source, PREFIX + "suspend ownership tracking unsupported")
                return
            }
            val body = function.body ?: return
            val lastUseScan = LastUseScan()
            body.accept(lastUseScan)
            lastUseOffsets = lastUseScan.lastUse
            returnsOwned = function.hasAnnotation(OWNED_ID, session)
            frames.add(mutableSetOf())
            for (parameter in function.valueParameters) trackParameter(parameter)
            analyzeBlock(body)
            // Function-end obligation check for parameters (locals were checked at block exits).
            for (symbol in frames.removeLast()) {
                val entry = entries[symbol] ?: continue
                if (entry.kind == Kind.Owned && State.Owned in entry.states) {
                    err(entry.source, PREFIX + "owned variable '${entry.name}' is not consumed")
                }
            }
        }

        // ------------------------------------------------------------------ setup / activation

        private fun involvesSpike(fn: FirFunction): Boolean {
            if (spikeAnnotated(fn, session)) return true
            if (fn.valueParameters.any { spikeAnnotated(it, session) }) return true
            if (fn.contextParameters.any { spikeAnnotated(it, session) }) return true
            if (fn.receiverParameter?.let { spikeAnnotated(it, session) } == true) return true
            val body = fn.body ?: return false
            val scan = DeclScan(session, stopAtNestedFunctions = true, localsOnly = true)
            body.accept(scan)
            return scan.found
        }

        private fun trackParameter(parameter: FirValueParameter) {
            val role = roleOf(parameter)
            if (role == Role.None) return
            val name = parameter.name.asString()
            if (hasBoth(parameter)) {
                err(parameter.source, PREFIX + "variable '$name' has both @Owned and @Borrowed")
                return
            }
            if (isTypeParameterTyped(parameter.symbol)) {
                err(parameter.source, PREFIX + "variable '$name' has a type-parameter type, ownership tracking unsupported")
                return
            }
            val entry = when (role) {
                Role.Owned, Role.Consume ->
                    Entry(parameter.symbol, name, Kind.Owned, mutableSetOf(State.Owned), parameter.source)

                Role.Borrowed ->
                    Entry(parameter.symbol, name, Kind.Borrowed, mutableSetOf(State.Borrowed), parameter.source)

                Role.None -> return
            }
            register(entry)
        }

        private fun register(entry: Entry) {
            entries[entry.symbol] = entry
            frames.lastOrNull()?.add(entry.symbol)
        }

        // ------------------------------------------------------------------ statements / blocks

        private fun analyzeBlock(block: FirBlock) {
            frames.add(mutableSetOf())
            for (statement in block.statements) analyzeStatement(statement)
            val frame = frames.removeLast()
            for (symbol in frame) {
                val entry = entries[symbol] ?: continue
                if (entry.kind == Kind.Owned && State.Owned in entry.states) {
                    err(entry.source, PREFIX + "owned variable '${entry.name}' is not consumed")
                }
                entries.remove(symbol)
            }
        }

        private fun analyzeStatement(statement: FirStatement) {
            when (statement) {
                is FirVariable -> analyzeLocalDeclaration(statement)
                is FirNamedFunction -> analyzeCapturingFunction(statement)
                is FirClassLikeDeclaration -> analyzeCapturingFunction(statement)
                is FirVariableAssignment -> analyzeAssignment(statement)
                is FirAugmentedAssignment -> analyzeAugmentedAssignment(statement)
                is FirLoop -> analyzeLoop(statement)
                is FirExpression -> analyzeExpr(statement)
                else -> Unit
            }
        }

        private fun analyzeLocalDeclaration(declaration: FirVariable) {
            val name = declaration.name.asString()
            val initializer = declaration.initializer
            val delegate = declaration.delegate
            val owned = declaration.hasAnnotation(OWNED_ID, session)
            val borrowed = declaration.hasAnnotation(BORROWED_ID, session)
            val consume = declaration.hasAnnotation(CONSUME_ID, session)

            if (consume) {
                err(declaration.source, PREFIX + "@Consume on local variable '$name' is unsupported")
                initializer?.let { analyzeExpr(it) }
                delegate?.let { analyzeExpr(it) }
                return
            }
            if (owned && borrowed) {
                err(declaration.source, PREFIX + "variable '$name' has both @Owned and @Borrowed")
                initializer?.let { analyzeExpr(it) }
                delegate?.let { analyzeExpr(it) }
                return
            }
            val symbol = declaration.symbol
            if ((owned || borrowed) && isTypeParameterTyped(symbol)) {
                err(declaration.source, PREFIX + "variable '$name' has a type-parameter type, ownership tracking unsupported")
                initializer?.let { analyzeExpr(it) }
                delegate?.let { analyzeExpr(it) }
                return
            }

            when {
                owned -> analyzeOwnedDeclaration(declaration, initializer, delegate)
                borrowed -> analyzeBorrowedDeclaration(declaration, initializer)
                else -> {
                    val source = initializer?.let { trackedRefEntry(it) }
                    when {
                        source == null -> {
                            initializer?.let { analyzeExpr(it) }
                            delegate?.let { analyzeExpr(it) }
                        }
                        isTerminalOnly(source.states) -> errUseAfter(source, initializer?.source)
                        source.kind == Kind.Borrowed && checkBorrowOrigin(source, initializer?.source) -> Unit
                        else -> {
                            err(
                                initializer?.source,
                                PREFIX + "tracked variable '${source.name}' stored in untracked variable '$name' " +
                                    "(untracked alias escape)",
                            )
                            if (source.kind == Kind.Owned && source.states == setOf(State.Owned)) {
                                source.states = mutableSetOf(State.Moved)
                            }
                        }
                    }
                }
            }
        }

        private fun analyzeOwnedDeclaration(
            declaration: FirVariable,
            initializer: FirExpression?,
            delegate: FirExpression?,
        ) {
            val name = declaration.name.asString()
            if (initializer == null && delegate == null) {
                err(declaration.source, PREFIX + "owned requires initializer for variable '$name'")
                return
            }
            val sourceEntry = initializer?.let { trackedRefEntry(it) }
            if (sourceEntry == null) {
                (initializer ?: delegate)?.let { analyzeExpr(it) }
                register(Entry(declaration.symbol, name, Kind.Owned, mutableSetOf(State.Owned), declaration.source))
                return
            }
            when {
                isTerminalOnly(sourceEntry.states) -> {
                    errUseAfter(sourceEntry, initializer?.source)
                    register(
                        Entry(
                            declaration.symbol, name, Kind.Owned,
                            sourceEntry.states.toMutableSet(), declaration.source,
                        ),
                    )
                }
                sourceEntry.kind == Kind.Borrowed -> {
                    err(
                        initializer?.source,
                        PREFIX + "borrowed variable '${sourceEntry.name}' cannot become owned variable '$name'",
                    )
                    register(
                        Entry(
                            declaration.symbol, name, Kind.Borrowed, mutableSetOf(State.Borrowed), declaration.source,
                            origin = ultimateOrigin(sourceEntry),
                        ),
                    )
                }
                sourceEntry.states == setOf(State.Owned) -> {
                    reportLiveBorrow(sourceEntry, initializer?.source, "move")
                    sourceEntry.states = mutableSetOf(State.Moved)
                    register(Entry(declaration.symbol, name, Kind.Owned, mutableSetOf(State.Owned), declaration.source))
                }
                else -> {
                    errMayHave(sourceEntry, initializer?.source)
                    sourceEntry.states = mutableSetOf(State.Moved)
                    register(Entry(declaration.symbol, name, Kind.Owned, mutableSetOf(State.Owned), declaration.source))
                }
            }
        }

        private fun analyzeBorrowedDeclaration(declaration: FirVariable, initializer: FirExpression?) {
            val name = declaration.name.asString()
            val sourceEntry = initializer?.let { trackedRefEntry(it) }
            if (sourceEntry == null) {
                err(declaration.source, PREFIX + "borrowed variable '$name' requires a tracked source")
                initializer?.let { analyzeExpr(it) }
                declaration.delegate?.let { analyzeExpr(it) }
                return
            }
            if (isTerminalOnly(sourceEntry.states)) {
                errUseAfter(sourceEntry, initializer?.source)
                register(
                    Entry(
                        declaration.symbol, name, Kind.Borrowed,
                        sourceEntry.states.toMutableSet(), declaration.source,
                        origin = ultimateOrigin(sourceEntry),
                    ),
                )
            } else {
                borrowReadCheck(sourceEntry, initializer?.source)
                register(
                    Entry(
                        declaration.symbol, name, Kind.Borrowed, mutableSetOf(State.Borrowed), declaration.source,
                        origin = ultimateOrigin(sourceEntry),
                    ),
                )
            }
        }

        // ------------------------------------------------------------------ assignments

        private fun analyzeAssignment(statement: FirVariableAssignment) {
            val lhsEntry = trackedRefEntry(statement.lValue)
            val rhs = statement.rValue
            if (lhsEntry != null) {
                when (lhsEntry.kind) {
                    Kind.Borrowed -> {
                        val source = trackedRefEntry(rhs)
                        if (source == null) {
                            err(
                                statement.source,
                                PREFIX + "borrowed variable '${lhsEntry.name}' assigned from untracked value",
                            )
                            analyzeExpr(rhs)
                        } else {
                            borrowReadCheck(source, rhs.source)
                            lhsEntry.origin = ultimateOrigin(source)
                        }
                    }
                    Kind.Owned -> {
                        val liveReported = reportLiveBorrow(lhsEntry, statement.source, "assign")
                        if (State.Owned in lhsEntry.states) {
                            if (!liveReported) {
                                err(
                                    statement.source,
                                    PREFIX + "owned variable '${lhsEntry.name}' overwritten without consumption",
                                )
                            }
                            analyzeExpr(rhs)
                        } else {
                            val source = trackedRefEntry(rhs)
                            when {
                                source == null -> {
                                    analyzeExpr(rhs)
                                    lhsEntry.states = mutableSetOf(State.Owned)
                                }
                                source === lhsEntry && isTerminalOnly(source.states) -> {
                                    errUseAfter(source, rhs.source)
                                    lhsEntry.states = dischargedStates()
                                }
                                source.kind == Kind.Owned && source.states == setOf(State.Owned) -> {
                                    reportLiveBorrow(source, rhs.source, "move")
                                    source.states = mutableSetOf(State.Moved)
                                    lhsEntry.states = mutableSetOf(State.Owned)
                                }
                                source.kind == Kind.Borrowed -> {
                                    err(
                                        rhs.source,
                                        PREFIX + "borrowed variable '${source.name}' cannot become owned variable " +
                                            "'${lhsEntry.name}'",
                                    )
                                    lhsEntry.states = dischargedStates()
                                }
                                isTerminalOnly(source.states) -> {
                                    errUseAfter(source, rhs.source)
                                    lhsEntry.states = dischargedStates()
                                }
                                source.kind == Kind.Owned -> {
                                    errMayHave(source, rhs.source)
                                    source.states = mutableSetOf(State.Moved)
                                    lhsEntry.states = mutableSetOf(State.Owned)
                                }
                                else -> {
                                    errUseAfter(source, rhs.source)
                                    lhsEntry.states = dischargedStates()
                                }
                            }
                        }
                    }
                }
                return
            }
            analyzeExpr(statement.lValue)
            val source = trackedRefEntry(rhs)
            if (source != null) {
                if (isTerminalOnly(source.states)) {
                    errUseAfter(source, rhs.source)
                } else if (source.kind == Kind.Borrowed && checkBorrowOrigin(source, rhs.source)) {
                    // Origin check already reported the diagnostic.
                } else {
                    errEscapeStore(source, rhs.source)
                }
            } else {
                analyzeExpr(rhs)
            }
        }

        private fun analyzeAugmentedAssignment(statement: FirAugmentedAssignment) {
            if (subtreeTouchesTracked(statement)) {
                err(
                    statement.source,
                    PREFIX + "compound assignment involving a tracked variable is unsupported",
                )
                return
            }
            analyzeExpr(statement.leftArgument)
            analyzeExpr(statement.rightArgument)
        }

        // ------------------------------------------------------------------ expressions

        private fun analyzeExpr(expression: FirExpression) {
            when (expression) {
                is FirBlock -> analyzeBlock(expression)
                is FirReturnExpression -> analyzeReturn(expression)
                is FirFunctionCall -> analyzeFunctionCall(expression)
                is FirQualifiedAccessExpression -> analyzeQualifiedAccess(expression)
                is FirWhenExpression -> analyzeWhen(expression)
                is FirTryExpression -> analyzeTry(expression)
                is FirAnonymousFunctionExpression -> analyzeCapturingFunction(expression.anonymousFunction)
                is FirAnonymousObjectExpression -> analyzeCapturingFunction(expression.anonymousObject)
                is FirSafeCallExpression -> {
                    analyzeExpr(expression.receiver)
                    when (val selector = expression.selector) {
                        is FirExpression -> analyzeExpr(selector)
                        is FirStatement -> analyzeStatement(selector)
                        else -> Unit
                    }
                }
                is FirElvisExpression -> {
                    analyzeExpr(expression.lhs)
                    analyzeExpr(expression.rhs)
                }
                is FirBooleanOperatorExpression -> {
                    analyzeExpr(expression.leftOperand)
                    analyzeExpr(expression.rightOperand)
                }
                is FirComparisonExpression -> analyzeExpr(expression.compareToCall)
                is FirEqualityOperatorCall -> analyzeArguments(expression.argumentList.arguments)
                is FirCollectionLiteral -> analyzeArguments(expression.argumentList.arguments)
                is FirVarargArgumentsExpression -> analyzeArguments(expression.arguments)
                is FirSpreadArgumentExpression -> analyzeExpr(expression.expression)
                is FirThrowExpression -> analyzeExpr(expression.exception)
                is FirIncrementDecrementExpression -> {
                    val entry = trackedRefEntry(expression.expression)
                    if (entry != null) {
                        err(
                            expression.source,
                            PREFIX + "increment/decrement on tracked variable '${entry.name}' is unsupported",
                        )
                    } else {
                        analyzeExpr(expression.expression)
                    }
                }
                is FirSmartCastExpression -> analyzeExpr(expression.originalExpression)
                is FirCheckedSafeCallSubject -> analyzeExpr(expression.originalReceiverRef.value)
                is FirWrappedExpression -> analyzeExpr(expression.expression)
                else -> Unit
            }
        }

        private fun analyzeArguments(arguments: List<FirExpression>) {
            for (argument in arguments) analyzeExpr(argument)
        }

        private fun analyzeQualifiedAccess(expression: FirQualifiedAccessExpression) {
            val entry = trackedRefEntry(expression)
            if (entry != null) {
                borrowReadCheck(entry, expression.source)
                return
            }
            analyzeReceiversAsBorrows(expression)
            expression.contextArguments.forEach { analyzeExpr(it) }
        }

        private fun analyzeReceiversAsBorrows(expression: FirQualifiedAccessExpression) {
            val seen = mutableListOf<FirExpression>()
            for (receiver in listOfNotNull(expression.explicitReceiver, expression.dispatchReceiver, expression.extensionReceiver)) {
                if (seen.any { it === receiver }) continue
                seen += receiver
                analyzeExpr(receiver)
            }
        }

        private fun analyzeFunctionCall(call: FirFunctionCall) {
            val resolved = (call.calleeReference as? FirResolvedNamedReference)?.resolvedSymbol
            val calleeFir = resolved?.fir as? FirFunction
            if (calleeFir == null) {
                analyzeReceiversAsBorrows(call)
                call.contextArguments.forEach { analyzeExpr(it) }
                analyzeArguments(call.argumentList.arguments)
                return
            }
            val isOperator = call.origin == FirFunctionCallOrigin.Operator
            val calleeName = calleeDisplayName(resolved, call)

            val extensionReceiver = call.extensionReceiver
            val extensionRole = if (extensionReceiver != null) roleOfNullable(calleeFir.receiverParameter) else Role.None
            val seen = mutableListOf<FirExpression>()

            fun analyzeReceiver(receiver: FirExpression?, role: Role) {
                if (receiver == null || seen.any { it === receiver }) return
                seen += receiver
                val entry = trackedRefEntry(receiver)
                when {
                    entry == null -> analyzeExpr(receiver)
                    role == Role.Owned || role == Role.Consume -> applyRole(entry, receiver.source, role, calleeName, isOperator)
                    else -> borrowReadCheck(entry, receiver.source)
                }
            }

            analyzeReceiver(extensionReceiver, extensionRole)
            analyzeReceiver(call.dispatchReceiver, Role.None)
            analyzeReceiver(call.explicitReceiver, Role.None)
            call.contextArguments.forEach { analyzeExpr(it) }

            val resolvedArgs = call.argumentList as? FirResolvedArgumentList
            if (resolvedArgs == null) {
                analyzeArguments(call.argumentList.arguments)
                return
            }
            for ((argument, parameter) in resolvedArgs.mapping) {
                val entry = trackedRefEntry(argument)
                if (entry != null) {
                    applyRole(entry, argument.source, roleOf(parameter), calleeName, isOperator)
                } else {
                    analyzeExpr(argument)
                }
            }
        }

        private fun analyzeReturn(expression: FirReturnExpression) {
            val result = expression.result
            val entry = trackedRefEntry(result)
            if (entry == null) {
                analyzeExpr(result)
                return
            }
            when {
                isTerminalOnly(entry.states) -> errUseAfter(entry, result.source)
                entry.kind == Kind.Borrowed -> err(
                    result.source, PREFIX + "borrowed variable '${entry.name}' escapes via return",
                )
                entry.states == setOf(State.Owned) && returnsOwned -> {
                    reportLiveBorrow(entry, result.source, "move")
                    entry.states = mutableSetOf(State.Moved)
                }
                returnsOwned -> {
                    errMayHave(entry, result.source)
                    entry.states = mutableSetOf(State.Moved)
                }
                else -> {
                    err(result.source, PREFIX + "owned variable '${entry.name}' escapes via return")
                    entry.states = mutableSetOf(State.Moved)
                }
            }
        }

        // ------------------------------------------------------------------ branching / loops / try / captures

        private fun analyzeWhen(expression: FirWhenExpression) {
            expression.subjectVariable?.initializer?.let { analyzeExpr(it) }
            for (branch in expression.branches) analyzeExpr(branch.condition)
            val base = snapshot()
            val ends = mutableListOf<Map<FirBasedSymbol<*>, Snap>>()
            for (branch in expression.branches) {
                restore(base)
                analyzeBlock(branch.result)
                ends += snapshot()
            }
            val hasElse = expression.branches.any { branch ->
                val condition = branch.condition
                condition is FirElseIfTrueCondition ||
                    (condition is FirLiteralExpression && condition.value == true)
            }
            val mergeInputs = if (hasElse) ends else ends + base
            restore(base)
            if (mergeInputs.isEmpty()) return
            for ((symbol, baseSnap) in base) {
                var merged: Set<State> = mergeInputs.first()[symbol]?.states ?: baseSnap.states
                for (other in mergeInputs.drop(1)) {
                    val otherStates = other[symbol]?.states ?: merged
                    merged = mergeStates(merged, otherStates)
                }
                entries[symbol]?.states = merged.toMutableSet()
            }
        }

        private fun analyzeLoop(loop: FirLoop) {
            if (subtreeTouchesTracked(loop)) {
                err(loop.source, PREFIX + "tracked resource use is unsupported in loop")
            }
            // Spike limitations: loop bodies are never analyzed (see README).
        }

        private fun analyzeTry(expression: FirTryExpression) {
            if (subtreeTouchesTracked(expression)) {
                err(expression.source, PREFIX + "tracked resource use is unsupported in try")
                return
            }
            analyzeBlock(expression.tryBlock)
            for (catchClause in expression.catches) analyzeBlock(catchClause.block)
            expression.finallyBlock?.let { analyzeBlock(it) }
        }

        private fun analyzeCapturingFunction(element: FirElement) {
            if (entries.isEmpty()) return
            val scan = RefScan(entries.keys.toSet())
            element.accept(scan)
            val reported = mutableSetOf<FirBasedSymbol<*>>()
            for ((symbol, source) in scan.hits) {
                if (!reported.add(symbol)) continue
                val entry = entries[symbol] ?: continue
                err(source, PREFIX + "tracked variable '${entry.name}' captured by lambda/function is unsupported")
            }
        }

        private fun subtreeTouchesTracked(element: FirElement): Boolean {
            if (entries.isNotEmpty()) {
                val refScan = RefScan(entries.keys.toSet())
                element.accept(refScan)
                if (refScan.hits.isNotEmpty()) return true
            }
            val declScan = DeclScan(session, stopAtNestedFunctions = false, localsOnly = false)
            element.accept(declScan)
            return declScan.found
        }

        // ------------------------------------------------------------------ snapshots / merge

        private fun snapshot(): Map<FirBasedSymbol<*>, Snap> =
            entries.mapValues { (_, entry) ->
                Snap(
                    entry.kind, entry.states.toSet(), entry.name, entry.source,
                    entry.origin, entry.mayHaveReported, entry.borrowErrorReported,
                )
            }

        private fun restore(snap: Map<FirBasedSymbol<*>, Snap>) {
            entries.clear()
            for ((symbol, value) in snap) {
                entries[symbol] = Entry(
                    symbol, value.name, value.kind, value.states.toMutableSet(), value.source,
                    origin = value.origin,
                    mayHaveReported = value.mayHaveReported,
                    borrowErrorReported = value.borrowErrorReported,
                )
            }
        }

        // Join at if/when: union of the possible-state sets of every incoming path.
        private fun mergeStates(a: Set<State>, b: Set<State>): Set<State> = a + b

        // ------------------------------------------------------------------ role application / errors

        private fun applyRole(entry: Entry, source: KtSourceElement?, role: Role, calleeName: String, isOperator: Boolean) {
            when (role) {
                Role.Owned -> moveFrom(entry, source)
                Role.Consume -> consumeFrom(entry, source)
                Role.Borrowed -> borrowReadCheck(entry, source)
                Role.None -> if (isOperator) {
                    borrowReadCheck(entry, source)
                } else {
                    errEscapeCall(entry, source, calleeName)
                }
            }
        }

        private fun borrowReadCheck(entry: Entry, source: KtSourceElement?) {
            if (entry.kind == Kind.Borrowed) {
                when {
                    isTerminalOnly(entry.states) -> errUseAfter(entry, source)
                    entry.states == setOf(State.Borrowed) -> {
                        if (!entry.borrowErrorReported) checkBorrowOrigin(entry, source)
                    }
                    else -> errMayHave(entry, source)
                }
                return
            }
            when {
                entry.states == setOf(State.Owned) -> Unit
                isTerminalOnly(entry.states) -> errUseAfter(entry, source)
                else -> errMayHave(entry, source)
            }
        }

        /**
         * Defense in depth for a borrowed alias: if the alias's ultimate owner's possible-state set
         * contains a terminal state (or a mixed Owned/Borrowed set), reading the alias is an error
         * naming the alias. Returns true when a diagnostic was reported.
         */
        private fun checkBorrowOrigin(alias: Entry, source: KtSourceElement?): Boolean {
            val originSymbol = ultimateOrigin(alias)
            if (originSymbol == alias.symbol) return false
            val origin = entries[originSymbol] ?: return false
            return when {
                origin.states == setOf(State.Owned) || origin.states == setOf(State.Borrowed) -> false
                isTerminalOnly(origin.states) -> {
                    errUseAfterOrigin(alias, origin, source)
                    true
                }
                else -> {
                    errMayHave(alias, source)
                    true
                }
            }
        }

        private fun moveFrom(entry: Entry, source: KtSourceElement?) {
            when {
                entry.kind == Kind.Borrowed ->
                    err(source, PREFIX + "borrowed value moved: variable '${entry.name}' is borrowed")
                entry.states == setOf(State.Owned) -> {
                    reportLiveBorrow(entry, source, "move")
                    entry.states = mutableSetOf(State.Moved)
                }
                isTerminalOnly(entry.states) -> errUseAfter(entry, source)
                else -> {
                    errMayHave(entry, source)
                    entry.states = mutableSetOf(State.Moved)
                }
            }
        }

        private fun consumeFrom(entry: Entry, source: KtSourceElement?) {
            when {
                entry.kind == Kind.Borrowed ->
                    err(source, PREFIX + "borrowed value consumed: variable '${entry.name}' is borrowed")
                entry.states == setOf(State.Owned) -> {
                    reportLiveBorrow(entry, source, "consume")
                    entry.states = mutableSetOf(State.Consumed)
                }
                isTerminalOnly(entry.states) -> errUseAfter(entry, source)
                else -> {
                    errMayHave(entry, source)
                    entry.states = mutableSetOf(State.Consumed)
                }
            }
        }

        private fun errEscapeCall(entry: Entry, source: KtSourceElement?, calleeName: String) {
            err(source, PREFIX + "variable '${entry.name}' escapes into unchecked call '$calleeName'")
            if (entry.kind == Kind.Owned && entry.states == setOf(State.Owned)) {
                entry.states = mutableSetOf(State.Moved)
                suppressBorrowDefense(entry)
            }
        }

        private fun errEscapeStore(entry: Entry, source: KtSourceElement?) {
            val kindWord = if (entry.kind == Kind.Borrowed) "borrowed" else "owned"
            err(source, PREFIX + "$kindWord variable '${entry.name}' escapes via store")
            if (entry.kind == Kind.Owned && entry.states == setOf(State.Owned)) {
                entry.states = mutableSetOf(State.Moved)
                suppressBorrowDefense(entry)
            }
        }

        private fun errUseAfter(entry: Entry, source: KtSourceElement?) {
            val phrase = if (entry.states == setOf(State.Consumed)) "used after consume" else "used after move"
            err(source, PREFIX + "variable '${entry.name}' $phrase")
        }

        private fun errUseAfterOrigin(alias: Entry, origin: Entry, source: KtSourceElement?) {
            val phrase = if (origin.states == setOf(State.Consumed)) "used after consume" else "used after move"
            err(source, PREFIX + "variable '${alias.name}' $phrase")
        }

        // Possible terminal on another path plus possible outstanding obligation: one diagnostic per
        // symbol; later attempts settle silently (callers still collapse the set as documented).
        private fun errMayHave(entry: Entry, source: KtSourceElement?) {
            if (entry.mayHaveReported) return
            entry.mayHaveReported = true
            err(
                source,
                PREFIX + "variable '${entry.name}' may have been moved or consumed on another branch",
            )
        }

        // ------------------------------------------------------------------ borrow liveness

        private fun ultimateOrigin(entry: Entry): FirBasedSymbol<*> = entry.origin ?: entry.symbol

        private fun liveAliases(owner: Entry, site: KtSourceElement?): List<Entry> {
            val siteOffset = site?.startOffset?.takeIf { it >= 0 }
            return entries.values.filter { alias ->
                alias.kind == Kind.Borrowed &&
                    alias.symbol != owner.symbol &&
                    ultimateOrigin(alias) == owner.symbol &&
                    (siteOffset == null || (lastUseOffsets[alias.symbol] ?: Int.MIN_VALUE) > siteOffset)
            }
        }

        private fun suppressBorrowDefense(owner: Entry) {
            for (alias in entries.values) {
                if (alias.kind == Kind.Borrowed && ultimateOrigin(alias) == owner.symbol) {
                    alias.borrowErrorReported = true
                }
            }
        }

        /**
         * Rejects moving/consuming/reassigning [owner] while a borrowed alias whose ultimate origin is
         * [owner] has a reference after [site]. Reports at most one diagnostic (naming the first live
         * alias) and marks every live alias so later defense-in-depth reads do not cascade.
         */
        private fun reportLiveBorrow(owner: Entry, site: KtSourceElement?, verb: String): Boolean {
            val live = liveAliases(owner, site)
            if (live.isEmpty()) return false
            val first = live.first()
            val what = if (verb == "assign") {
                "cannot assign to '${owner.name}'"
            } else {
                "cannot $verb '${owner.name}'"
            }
            err(site, PREFIX + "$what while borrow '${first.name}' is live")
            live.forEach { it.borrowErrorReported = true }
            return true
        }

        // ------------------------------------------------------------------ small helpers

        private fun err(source: KtSourceElement?, message: String) {
            report(source, message)
        }

        private fun isTerminalOnly(states: Set<State>): Boolean =
            states.isNotEmpty() && states.all { it == State.Moved || it == State.Consumed }

        // Merged terminal-only set (the old single `Discharged` state): discharged on every path.
        private fun dischargedStates(): MutableSet<State> = mutableSetOf(State.Moved, State.Consumed)

        private fun isTypeParameterTyped(symbol: FirVariableSymbol<*>): Boolean =
            symbol.resolvedReturnType is ConeTypeParameterType

        private fun hasBoth(container: FirAnnotationContainer): Boolean =
            container.hasAnnotation(OWNED_ID, session) && container.hasAnnotation(BORROWED_ID, session)

        private fun roleOf(container: FirAnnotationContainer): Role = when {
            container.hasAnnotation(OWNED_ID, session) -> Role.Owned
            container.hasAnnotation(CONSUME_ID, session) -> Role.Consume
            container.hasAnnotation(BORROWED_ID, session) -> Role.Borrowed
            else -> Role.None
        }

        private fun roleOfNullable(container: FirAnnotationContainer?): Role =
            if (container == null) Role.None else roleOf(container)

        private fun calleeDisplayName(symbol: FirBasedSymbol<*>?, call: FirFunctionCall): String {
            if (symbol is FirConstructorSymbol) {
                return symbol.callableId.className?.shortName()?.asString() ?: "constructor"
            }
            if (symbol is FirFunctionSymbol<*>) return symbol.name.asString()
            return call.calleeReference.name.asString()
        }

        private fun unwrap(expression: FirExpression): FirExpression = when (expression) {
            is FirSmartCastExpression -> unwrap(expression.originalExpression)
            is FirWrappedExpression -> unwrap(expression.expression)
            else -> expression
        }

        private fun trackedRefEntry(expression: FirExpression): Entry? {
            val unwrapped = unwrap(expression)
            val access = unwrapped as? org.jetbrains.kotlin.fir.expressions.FirPropertyAccessExpression ?: return null
            if (access.explicitReceiver != null || access.dispatchReceiver != null || access.extensionReceiver != null) {
                return null
            }
            val symbol = (access.calleeReference as? FirResolvedNamedReference)?.resolvedSymbol as? FirVariableSymbol<*>
                ?: return null
            return entries[symbol]
        }
    }
}
