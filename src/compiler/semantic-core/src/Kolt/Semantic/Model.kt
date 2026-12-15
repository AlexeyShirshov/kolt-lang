/*
 * Kolt-authored bound semantic model for the bounded #61 slice (step 02–step 08).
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

class BoundStdlibCall(
    span: SourceSpan,
    val calleeName: String,
    val arguments: List<BoundExpression>,
    val resolved: StdlibFunctionDeclaration
) : BoundExpression(span, resolved.returnType)

class BoundMetadataCall(
    span: SourceSpan,
    val calleeName: String,
    val arguments: List<BoundExpression>,
    val resolved: MetadataFunctionDeclaration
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

class BoundUnary(
    span: SourceSpan,
    val operator: String,
    val operand: BoundExpression,
    type: LogicalType
) : BoundExpression(span, type)

class BoundIfExpression(
    span: SourceSpan,
    val condition: BoundExpression,
    val thenBranch: BoundExpression,
    val elseBranch: BoundExpression,
    type: LogicalType
) : BoundExpression(span, type)

class BoundArrayGet(
    span: SourceSpan,
    val array: BoundExpression,
    val index: BoundExpression,
    val getDeclaration: StdlibMemberDeclaration
) : BoundExpression(span, logicalIntType())

class BoundArraySize(
    span: SourceSpan,
    val receiver: BoundExpression,
    val receiverSpan: SourceSpan,
    val sizeGetter: StdlibMemberDeclaration
) : BoundExpression(span, logicalIntType())

class BoundIntArrayNew(
    span: SourceSpan,
    val sizeArgument: BoundExpression,
    val declarations: IntArrayDeclarations
) : BoundExpression(span, logicalIntArrayType())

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

class BoundWhile(
    span: SourceSpan,
    val condition: BoundExpression,
    val body: List<BoundStatement>
) : BoundStatement(span)

class BoundLocalDecl(
    span: SourceSpan,
    val symbol: FirVariableSymbol,
    val hasDeclaredType: Boolean,
    val initializer: BoundExpression?,
    val initializerSpan: SourceSpan?
) : BoundStatement(span)

class BoundLocalAssign(
    span: SourceSpan,
    val target: FirVariableSymbol,
    val targetSpan: SourceSpan,
    val value: BoundExpression
) : BoundStatement(span)

class BoundArraySet(
    span: SourceSpan,
    val targetSpan: SourceSpan,
    val array: BoundExpression,
    val index: BoundExpression,
    val value: BoundExpression,
    val setDeclaration: StdlibMemberDeclaration
) : BoundStatement(span)

class BoundExpressionStatement(
    span: SourceSpan,
    val expression: BoundExpression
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

class BoundSourceImport(
    val path: String,
    val span: SourceSpan,
    val simpleName: String,
    val target: FirNamedFunctionSymbol,
    // Step 15: every declaration this import binds. A single explicit import of an
    // overloaded name binds all overloads with distinct parameter signatures;
    // `target` remains the first declaration for existing model consumers.
    val targets: List<FirNamedFunctionSymbol>
)

class BoundStdlibImport(
    val path: String,
    val span: SourceSpan,
    val simpleName: String,
    val declarations: List<StdlibFunctionDeclaration>
)

class BoundMetadataImport(
    val path: String,
    val span: SourceSpan,
    val simpleName: String,
    val declarations: List<MetadataFunctionDeclaration>
)

class BoundFile(
    val sourcePath: String,
    val packageName: String?,
    val functions: List<BoundFunction>,
    val intArrayDeclarations: IntArrayDeclarations?,
    val sourceImports: List<BoundSourceImport> = emptyList(),
    val stdlibImports: List<BoundStdlibImport> = emptyList(),
    val metadataImports: List<BoundMetadataImport> = emptyList()
)

class BoundCompilation(
    val files: List<BoundFile>,
    val stdlibFunctions: List<StdlibFunctionDeclaration>,
    val metadataFunctions: List<MetadataFunctionDeclaration> = emptyList()
)

class BoundSignature(
    val symbol: FirNamedFunctionSymbol,
    val parameters: List<BoundParameter>
)

class BindResult(
    val compilation: BoundCompilation?,
    val diagnostics: List<SemanticDiagnostic>
) {
    val model: BoundFile?
        get() = if (compilation != null && compilation.files.size == 1) compilation.files[0] else null
}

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
