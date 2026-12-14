/*
 * Kolt-authored semantic binder for the bounded #61 step-02 slice.
 * Input: the real #59 typed AST obtained through the typed CLR API
 * (Kolt.Frontend.KoltFrontend.CheckExecutable -> ExecutableCheckResult.SourceFile).
 * Output: a bound model with logical signatures, exact source declaration links and
 * original AST spans, or source-located semantic diagnostics.
 *
 * The name-resolution and return-checking algorithms are adapted from FIR sources
 * pinned in PROVENANCE.md; the model has no dependency on BIR/CIR.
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
    val sourceText: String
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
        var importIndex = 0
        while (importIndex < file.Imports.Count) {
            val importDecl = file.Imports[importIndex]
            report(
                "KSE0002",
                spanOf(importDecl.Span),
                "import declarations are not supported in the step-02 slice"
            )
            importIndex = importIndex + 1
        }

        val boundFunctions = mutableListOf<BoundFunction>()
        val seenFunctionNames = mutableListOf<String>()
        var fi = 0
        while (fi < file.Functions.Count) {
            val functionDecl = file.Functions[fi]
            val bound = bindFunction(functionDecl, packageName, seenFunctionNames)
            if (bound != null) {
                boundFunctions.add(bound)
            }
            fi = fi + 1
        }

        if (diagnostics.size > 0) {
            return BindResult(null, diagnostics)
        }
        return BindResult(BoundFile(sourcePath, packageName, boundFunctions), diagnostics)
    }

    private fun bindFunction(
        functionDecl: FunctionDecl,
        packageName: String?,
        seenFunctionNames: MutableList<String>
    ): BoundFunction? {
        val functionSpan = spanOf(functionDecl.Span)
        val nameSpan = spanOf(functionDecl.NameSpan)
        val logicalName = if (packageName != null) packageName + "." + functionDecl.Name else functionDecl.Name
        val functionDeclarationId = "kolt-source-v1:" + sourcePath + "#" + logicalName +
            "@" + functionSpan.start.toString() + ":" + functionSpan.length.toString()

        if (containsName(seenFunctionNames, functionDecl.Name)) {
            report(
                "KSE0005",
                nameSpan,
                "overloads and duplicate functions are not supported in the step-02 slice: '" + functionDecl.Name + "'"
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
                    "unsupported return type '" + returnTypeRef.Name + "' in the step-02 slice (supported: Int, Boolean, Unit)"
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
                    "unsupported parameter type '" + parameter.Type.Name + "' in the step-02 slice (supported: Int, Boolean)"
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
                "expression-body functions are not supported in the step-02 slice"
            )
            return null
        }

        // Adapted FIR forFunctionBody/withParameters: every parameter is stored in a fresh
        // local scope before the body is resolved (BodyResolveContext.kt).
        var parameterScope = newFirLocalScope()
        var scopeIndex = 0
        while (scopeIndex < parameterSymbols.size) {
            parameterScope = parameterScope.storeVariable(parameterSymbols[scopeIndex])
            scopeIndex = scopeIndex + 1
        }
        val towerDataContext = newFirTowerDataContext().addLocalScope(parameterScope)

        val boundReturns = mutableListOf<BoundReturn>()
        var hasReturn = false
        var statementIndex = 0
        while (statementIndex < functionDecl.Body.Count) {
            val statement = functionDecl.Body[statementIndex]
            if (statement is ReturnStmt) {
                hasReturn = true
                bindReturn(statement, returnType, towerDataContext, functionDeclarationId, boundReturns)
            } else {
                reportUnsupportedStatement(statement)
            }
            statementIndex = statementIndex + 1
        }

        if (functionRequiresReturn(returnType) && !hasReturn) {
            report(
                "KSE0004",
                functionSpan,
                "missing return in function '" + functionDecl.Name + "' with return type " + returnType.name
            )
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
        return BoundFunction(functionSymbol, boundParameters, boundReturns)
    }

    private fun bindReturn(
        statement: ReturnStmt,
        expectedReturnType: LogicalType,
        towerDataContext: FirTowerDataContext,
        ownerFunctionId: String,
        boundReturns: MutableList<BoundReturn>
    ) {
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
            boundReturns.add(BoundReturn(returnSpan, null))
            return
        }

        val valueSpan = spanOf(valueExpression.Span)
        var boundValue: BoundExpression? = null
        if (valueExpression is NameExpr) {
            val referenceName = valueExpression.Name
            val lookup = resolveLocalPropertyByTower(referenceName, towerDataContext)
            if (!lookup.found) {
                report("KSE0001", valueSpan, "unresolved reference '" + referenceName + "'")
                return
            }
            if (lookup.candidates.size != 1) {
                report("KSE0006", valueSpan, "ambiguous reference '" + referenceName + "'")
                return
            }
            boundValue = BoundNameReference(valueSpan, referenceName, lookup.candidates[0], ownerFunctionId)
        } else if (valueExpression is IntLiteral) {
            boundValue = BoundIntLiteral(valueSpan, valueExpression.Value)
        } else if (valueExpression is BoolLiteral) {
            boundValue = BoundBoolLiteral(valueSpan, valueExpression.Value)
        } else if (valueExpression is CallExpr) {
            report("KSE0002", valueSpan, "call expressions are not supported in the step-02 slice")
            return
        } else if (valueExpression is MemberAccessExpr) {
            report("KSE0002", valueSpan, "member access expressions are not supported in the step-02 slice")
            return
        } else if (valueExpression is IndexExpr) {
            report("KSE0002", valueSpan, "index expressions are not supported in the step-02 slice")
            return
        } else if (valueExpression is BinaryExpr) {
            report("KSE0002", valueSpan, "binary expressions are not supported in the step-02 slice")
            return
        } else if (valueExpression is UnaryExpr) {
            report("KSE0002", valueSpan, "unary expressions are not supported in the step-02 slice")
            return
        } else if (valueExpression is IfExpr) {
            report("KSE0002", valueSpan, "if expressions are not supported in the step-02 slice")
            return
        } else if (valueExpression is ErrorExpr) {
            report("KSE0002", valueSpan, "error expression is not supported in the step-02 slice")
            return
        } else {
            report("KSE0002", valueSpan, "unsupported return expression in the step-02 slice")
            return
        }

        val bound = boundValue
        val check = checkReturnExpressionType(bound.type, expectedReturnType)
        if (!check.compatible) {
            report(
                "KSE0003",
                valueSpan,
                "return type mismatch: expected " + check.expected.name + " but found " + check.actual.name
            )
        }
        boundReturns.add(BoundReturn(returnSpan, bound))
    }

    private fun reportUnsupportedStatement(statement: Stmt) {
        val statementSpan = spanOf(statement.Span)
        if (statement is LocalDecl) {
            report("KSE0002", statementSpan, "local declarations are not supported in the step-02 slice")
        } else if (statement is AssignmentStmt) {
            report("KSE0002", statementSpan, "assignments are not supported in the step-02 slice")
        } else if (statement is ExpressionStmt) {
            report("KSE0002", statementSpan, "expression statements are not supported in the step-02 slice")
        } else if (statement is IfStmt) {
            report("KSE0002", statementSpan, "if statements are not supported in the step-02 slice")
        } else if (statement is WhileStmt) {
            report("KSE0002", statementSpan, "while statements are not supported in the step-02 slice")
        } else {
            report("KSE0002", statementSpan, "unsupported statement in the step-02 slice")
        }
    }
}

fun analyzeSource(sourcePath: String, sourceText: String): BindResult {
    val binder = AstBinder(sourcePath, sourceText)
    return binder.bind()
}
