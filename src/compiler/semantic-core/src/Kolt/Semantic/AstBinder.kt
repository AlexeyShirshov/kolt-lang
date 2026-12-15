/*
 * Kolt-authored semantic binder for the bounded #61 step-02/step-03/step-05 slices.
 * Input: the real #59 typed AST obtained through the typed CLR API
 * (KoltFrontend.CheckExecutable -> ExecutableCheckResult.SourceFile).
 * Output: a bound model with logical signatures, exact source declaration links,
 * original AST spans, target CLR call identities, conditional statements, binary
 * operations, same-file recursive/general Kotlin calls and return-reachability flow
 * facts, or source-located semantic diagnostics.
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

class AstBinder(
    val sourcePath: String,
    val sourceText: String,
    val compileReferencePaths: List<String>
) {
    val diagnostics: MutableList<SemanticDiagnostic> = mutableListOf<SemanticDiagnostic>()

    private fun report(id: String, span: SourceSpan, message: String) {
        diagnostics.add(SemanticDiagnostic(id, message, span, sourcePath))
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

    fun bind(): BindResult {
        val check = KoltFrontend.CheckExecutable(sourceText, sourcePath)
        val admissionDiagnostics = mutableListOf<SemanticDiagnostic>()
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
                    sourcePath
                )
            )
            di = di + 1
        }

        val file = check.SourceFile
        if (check.HasErrors || file == null) {
            return BindResult(null, admissionDiagnostics)
        }

        val packageName = file.PackageName
        val importPaths = mutableListOf<String>()
        var importIndex = 0
        while (importIndex < file.Imports.Count) {
            importPaths.add(file.Imports[importIndex].Path)
            importIndex = importIndex + 1
        }
        val importResolutions = resolveClrImports(importPaths, compileReferencePaths)
        var metadataErrorIndex = 0
        while (metadataErrorIndex < importResolutions.metadataErrors.size) {
            report(
                "KSE0010",
                SourceSpan(0, 0),
                importResolutions.metadataErrors[metadataErrorIndex]
            )
            metadataErrorIndex = metadataErrorIndex + 1
        }
        val importBindings = mutableListOf<ClrImportBinding>()
        importIndex = 0
        while (importIndex < file.Imports.Count) {
            val importDecl = file.Imports[importIndex]
            val resolution = importResolutions.resolutions[importIndex]
            if (resolution.error != null) {
                report("KSE0007", spanOf(importDecl.Span), resolution.error)
            } else {
                val memberName = resolution.memberName
                val owner = resolution.owner
                if (memberName != null && owner != null) {
                    importBindings.add(ClrImportBinding(memberName, owner, resolution.candidates))
                } else {
                    report(
                        "KSE0007",
                        spanOf(importDecl.Span),
                        "unresolved or unsupported CLR member import '" + sanitizeMetadataName(importDecl.Path) + "'"
                    )
                }
            }
            importIndex = importIndex + 1
        }
        val importScope = FirImportScope(importBindings)

        // First pass: bind every function signature/symbol so calls (including recursion and
        // forward references) resolve to an exact source declaration identity.
        val signatures = mutableListOf<BoundSignature?>()
        val seenFunctionNames = mutableListOf<String>()
        var fi = 0
        while (fi < file.Functions.Count) {
            val functionDecl = file.Functions[fi]
            signatures.add(bindSignature(functionDecl, packageName, seenFunctionNames))
            fi = fi + 1
        }

        val boundFunctions = mutableListOf<BoundFunction>()
        var bodyIndex = 0
        while (bodyIndex < file.Functions.Count) {
            val functionDecl = file.Functions[bodyIndex]
            val signature = signatures[bodyIndex]
            if (signature != null) {
                val bound = bindFunctionBody(functionDecl, signature, importScope, signatures)
                if (bound != null) {
                    boundFunctions.add(bound)
                }
            }
            bodyIndex = bodyIndex + 1
        }

        if (diagnostics.size > 0) {
            return BindResult(null, diagnostics)
        }
        return BindResult(BoundFile(sourcePath, packageName, boundFunctions), diagnostics)
    }

    private fun bindSignature(
        functionDecl: FunctionDecl,
        packageName: String?,
        seenFunctionNames: MutableList<String>
    ): BoundSignature? {
        val functionSpan = spanOf(functionDecl.Span)
        val nameSpan = spanOf(functionDecl.NameSpan)
        val logicalName = if (packageName != null) packageName + "." + functionDecl.Name else functionDecl.Name
        val functionDeclarationId = "kolt-source-v1:" + sourcePath + "#" + logicalName +
            "@" + functionSpan.start.toString() + ":" + functionSpan.length.toString()

        if (containsName(seenFunctionNames, functionDecl.Name)) {
            report(
                "KSE0005",
                nameSpan,
                "overloads and duplicate functions are not supported in the bounded slice: '" + functionDecl.Name + "'"
            )
        }
        seenFunctionNames.add(functionDecl.Name)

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
                    true
                )
            )
            parameterIndex = parameterIndex + 1
        }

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
            functionSpan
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
        val towerDataContext = newFirTowerDataContext().addLocalScope(parameterScope)

        val boundStatements = mutableListOf<BoundStatement>()
        var statementIndex = 0
        while (statementIndex < functionDecl.Body.Count) {
            val statement = functionDecl.Body[statementIndex]
            val boundStatement = bindStatement(
                statement,
                symbol.returnType,
                towerDataContext,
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
        towerDataContext: FirTowerDataContext,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundStatement? {
        if (statement is ReturnStmt) {
            return bindReturn(
                statement,
                expectedReturnType,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
        }
        if (statement is IfStmt) {
            return bindIf(
                statement,
                expectedReturnType,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
        }
        reportUnsupportedStatement(statement)
        return null
    }

    private fun bindStatementList(
        statements: List<Stmt>,
        expectedReturnType: LogicalType,
        towerDataContext: FirTowerDataContext,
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
                towerDataContext,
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
        towerDataContext: FirTowerDataContext,
        ownerFunctionId: String,
        importScope: FirImportScope,
        signatures: List<BoundSignature?>
    ): BoundIf? {
        val statementSpan = spanOf(statement.Span)
        val condition = bindExpression(
            statement.Condition,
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
        val thenStatements = mutableListOf<Stmt>()
        var thenIndex = 0
        while (thenIndex < statement.ThenBody.Count) {
            thenStatements.add(statement.ThenBody[thenIndex])
            thenIndex = thenIndex + 1
        }
        val thenBody = bindStatementList(
            thenStatements,
            expectedReturnType,
            towerDataContext,
            ownerFunctionId,
            importScope,
            signatures
        )
        val elseDecl = statement.ElseBody
        var elseBody: List<BoundStatement>? = null
        if (elseDecl != null) {
            val elseStatements = mutableListOf<Stmt>()
            var elseIndex = 0
            while (elseIndex < elseDecl.Count) {
                elseStatements.add(elseDecl[elseIndex])
                elseIndex = elseIndex + 1
            }
            elseBody = bindStatementList(
                elseStatements,
                expectedReturnType,
                towerDataContext,
                ownerFunctionId,
                importScope,
                signatures
            )
        }
        return BoundIf(statementSpan, condition, thenBody, elseBody)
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
            return BoundNameReference(span, referenceName, lookup.candidates[0], ownerFunctionId)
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
            report("KSE0002", span, "member access expressions are not supported in the bounded slice")
            return null
        }
        if (expression is IndexExpr) {
            report("KSE0002", span, "index expressions are not supported in the bounded slice")
            return null
        }
        if (expression is UnaryExpr) {
            report("KSE0002", span, "unary expressions are not supported in the bounded slice")
            return null
        }
        if (expression is IfExpr) {
            report("KSE0002", span, "if expressions are not supported in the bounded slice")
            return null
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
        report(
            "KSE0002",
            span,
            "binary expressions are not supported in the step-05 slice for operator '" + op +
                "' with operand types (" + leftType + ", " + rightType + ")"
        )
        return null
    }

    private fun findDeclaredFunction(
        signatures: List<BoundSignature?>,
        name: String
    ): BoundSignature? {
        var i = 0
        while (i < signatures.size) {
            val signature = signatures[i]
            if (signature != null && signature.symbol.name == name) {
                return signature
            }
            i = i + 1
        }
        return null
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
            val argumentSpan = spanOf(argumentExpression.Span)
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

        val declared = findDeclaredFunction(signatures, call.CalleeName)
        if (declared != null) {
            val target = declared.symbol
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
            if (!matches) {
                report(
                    "KSE0011",
                    callSpan,
                    "no applicable Kotlin function declaration for call '" + call.CalleeName +
                        "' with argument types (" + argumentTypesText(boundArguments) + ")"
                )
                return null
            }
            return BoundKotlinCall(callSpan, call.CalleeName, boundArguments, target)
        }

        val lookup = importScope.processFunctionsByName(call.CalleeName)
        if (!lookup.found || lookup.candidates.size == 0) {
            report(
                "KSE0008",
                callSpan,
                "no applicable public static CLR member for call '" + call.CalleeName +
                    "' in target compile references"
            )
            return null
        }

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

fun analyzeSource(sourcePath: String, sourceText: String): BindResult {
    return analyzeSource(sourcePath, sourceText, emptyList())
}

fun analyzeSource(
    sourcePath: String,
    sourceText: String,
    compileReferencePaths: List<String>
): BindResult {
    val binder = AstBinder(sourcePath, sourceText, compileReferencePaths)
    return binder.bind()
}
