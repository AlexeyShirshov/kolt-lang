/*
 * Kolt-authored bound semantic model for the bounded #61 slice (step 02–step 05).
 * The representation is independent of BIR/CIR and of the legacy JVM frontend.
 */

package Kolt.Semantic

class SourceSpan(val start: Int, val length: Int)

class SemanticDiagnostic(
    val id: String,
    val message: String,
    val span: SourceSpan,
    val sourcePath: String
)

abstract class BoundExpression(
    val span: SourceSpan,
    val type: LogicalType
)

class BoundNameReference(
    span: SourceSpan,
    val name: String,
    val resolved: FirVariableSymbol,
    val ownerFunctionId: String
) : BoundExpression(span, resolved.type)

class BoundIntLiteral(
    span: SourceSpan,
    val value: Long
) : BoundExpression(span, logicalIntType())

class BoundBoolLiteral(
    span: SourceSpan,
    val value: Boolean
) : BoundExpression(span, logicalBooleanType())

class BoundCall(
    span: SourceSpan,
    val calleeName: String,
    val arguments: List<BoundExpression>,
    val resolved: ClrMethodSymbol
) : BoundExpression(span, resolved.returnType)

class BoundKotlinCall(
    span: SourceSpan,
    val calleeName: String,
    val arguments: List<BoundExpression>,
    val resolved: FirNamedFunctionSymbol
) : BoundExpression(span, resolved.returnType)

class BoundBinary(
    span: SourceSpan,
    val operator: String,
    val left: BoundExpression,
    val right: BoundExpression,
    type: LogicalType
) : BoundExpression(span, type)

abstract class BoundStatement(val span: SourceSpan)

class BoundReturn(
    span: SourceSpan,
    val value: BoundExpression?
) : BoundStatement(span)

class BoundIf(
    span: SourceSpan,
    val condition: BoundExpression,
    val thenBody: List<BoundStatement>,
    val elseBody: List<BoundStatement>?
) : BoundStatement(span)

class BoundParameter(
    val symbol: FirVariableSymbol,
    val index: Int
)

class BoundFunction(
    val symbol: FirNamedFunctionSymbol,
    val parameters: List<BoundParameter>,
    val body: List<BoundStatement>,
    val canCompleteNormally: Boolean
)

class BoundFile(
    val sourcePath: String,
    val packageName: String?,
    val functions: List<BoundFunction>
)

class BoundSignature(
    val symbol: FirNamedFunctionSymbol,
    val parameters: List<BoundParameter>
)

class BindResult(
    val model: BoundFile?,
    val diagnostics: List<SemanticDiagnostic>
)

class SourceLineIndex(val source: String) {
    fun lineColumn(offset: Int): String {
        var line = 1
        var column = 1
        var i = 0
        val limit = if (offset < source.length) offset else source.length
        while (i < limit) {
            val ch = source.substring(i, i + 1)[0]
            if (ch == '\n') {
                line = line + 1
                column = 1
            } else {
                column = column + 1
            }
            i = i + 1
        }
        return line.toString() + ":" + column.toString()
    }
}
