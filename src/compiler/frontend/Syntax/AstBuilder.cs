using System.Collections.Immutable;
using System.Globalization;
using Antlr4.Runtime;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Text;
using Kolt.Frontend.Syntax;
using PT = Kolt.Frontend.Grammar.KotlinParser;

namespace Kolt.Frontend.Parsing;

/// <summary>
/// Builds the stable syntax AST from the ANTLR parse tree of the supported .kolt subset.
/// Constructs outside the subset produce a source-located <c>KFE0002</c> diagnostic and a
/// recovery node; a successful-looking tree never exists without those diagnostics.
/// </summary>
internal sealed class AstBuilder
{
    private readonly string _sourcePath;
    private readonly SourceText _sourceText;
    private readonly List<Diagnostic> _diagnostics = [];

    public AstBuilder(string sourcePath, SourceText sourceText)
    {
        _sourcePath = sourcePath;
        _sourceText = sourceText;
    }

    public ImmutableArray<Diagnostic> Diagnostics => FrontendDiagnostics.ToImmutableSorted(_diagnostics);

    public SourceFile Build(PT.KotlinFileContext context)
    {
        string? packageName = null;
        TextSpan? packageSpan = null;
        var imports = new List<ImportDecl>();
        var functions = new List<FunctionDecl>();

        if (context.ShebangLine() is not null)
        {
            Unsupported(SpanOf(context.ShebangLine()), "shebang line");
        }

        var preamble = context.preamble();
        var fileAnnotations = preamble?.fileAnnotations();
        if (fileAnnotations is not null)
        {
            Unsupported(SpanOf(fileAnnotations), "file annotation");
        }

        var packageHeader = preamble?.packageHeader();
        if (packageHeader?.identifier() is { } packageIdentifier)
        {
            packageName = IdentifierText(packageIdentifier);
            packageSpan = SpanOf(packageIdentifier);
        }

        foreach (var importHeader in preamble?.importList()?.importHeader()
                     ?? Array.Empty<PT.ImportHeaderContext>())
        {
            BuildImport(importHeader, imports);
        }

        foreach (var top in context.topLevelObject() ?? Array.Empty<PT.TopLevelObjectContext>())
        {
            if (top.functionDeclaration() is { } function)
            {
                if (BuildFunction(function) is { } declaration)
                {
                    functions.Add(declaration);
                }
            }
            else if (top.propertyDeclaration() is not null || top.fullMultiPropertyDeclaration() is not null)
            {
                Unsupported(SpanOf(top), "top-level property declaration");
            }
            else if (top.classDeclaration() is not null)
            {
                Unsupported(SpanOf(top), "class declaration");
            }
            else if (top.objectDeclaration() is not null)
            {
                Unsupported(SpanOf(top), "object declaration");
            }
            else if (top.typeAlias() is not null)
            {
                Unsupported(SpanOf(top), "type alias declaration");
            }
            else
            {
                Unsupported(SpanOf(top), "top-level declaration");
            }
        }

        return new SourceFile(packageName, packageSpan, imports, functions, SpanOf(context));
    }

    private void BuildImport(PT.ImportHeaderContext context, List<ImportDecl> imports)
    {
        var identifier = context.identifier();
        var path = identifier is null ? string.Empty : IdentifierText(identifier);
        var span = SpanOf(context);

        if (context.MULT() is not null)
        {
            Unsupported(span, "star import");
        }
        if (context.importAlias() is not null)
        {
            Unsupported(SpanOf(context.importAlias()), "import alias");
        }

        imports.Add(new ImportDecl(path, span));
    }

    // ---- declarations ------------------------------------------------------

    private FunctionDecl? BuildFunction(PT.FunctionDeclarationContext context)
    {
        if (context.functionModifierList() is { } modifiers)
        {
            Unsupported(SpanOf(modifiers), "function modifier or annotation");
        }
        if (context.typeParameters() is { } typeParameters)
        {
            Unsupported(SpanOf(typeParameters), "generic function type parameters");
        }
        if (context.receiverType() is { } receiverType)
        {
            Unsupported(SpanOf(receiverType), "extension function receiver");
        }
        if (context.typeConstraints() is { } constraints)
        {
            Unsupported(SpanOf(constraints), "type constraints");
        }

        var nameContext = context.simpleIdentifier();
        if (nameContext is null)
        {
            Unsupported(SpanOf(context), "function declaration without a name");
            return null;
        }

        var parameters = new List<Parameter>();
        var parameterList = context.functionValueParameters();
        if (parameterList is null)
        {
            Unsupported(SpanOf(context), "function declaration without a parameter list");
        }
        else
        {
            foreach (var parameter in parameterList.functionValueParameter()
                         ?? Array.Empty<PT.FunctionValueParameterContext>())
            {
                BuildParameter(parameter, parameters);
            }
        }

        var returnType = context.type() is { } returnTypeContext ? ParseType(returnTypeContext) : null;
        var body = new List<Stmt>();
        Expr? expressionBody = null;
        var bodyContext = context.functionBody();

        if (bodyContext is null)
        {
            Unsupported(SpanOf(context), "function declaration without a body");
        }
        else if (bodyContext.block() is { } block)
        {
            body.AddRange(BuildStatements(block.statements()));
        }
        else if (bodyContext.expression() is { } expression)
        {
            expressionBody = BuildExpr(expression);
        }
        else
        {
            Unsupported(SpanOf(bodyContext), "function body");
        }

        return new FunctionDecl(
            nameContext.GetText(),
            SpanOf(nameContext),
            parameters,
            returnType,
            body,
            expressionBody,
            SpanOf(context));
    }

    private void BuildParameter(PT.FunctionValueParameterContext context, List<Parameter> parameters)
    {
        if (context.modifierList() is { } modifiers)
        {
            Unsupported(SpanOf(modifiers), "parameter modifier or annotation");
        }
        if (context.expression() is { } defaultValue)
        {
            Unsupported(SpanOf(defaultValue), "parameter default value");
        }

        var parameter = context.parameter();
        if (parameter is null)
        {
            Unsupported(SpanOf(context), "parameter declaration");
            return;
        }

        var nameContext = parameter.simpleIdentifier();
        if (nameContext is null)
        {
            Unsupported(SpanOf(parameter), "parameter without a name");
            return;
        }

        var (ownership, ownershipSpan) = OwnershipOf(parameter.ownershipModifier());
        var type = parameter.type() is { } typeContext
            ? ParseType(typeContext)
            : RawType(parameter);

        parameters.Add(new Parameter(
            nameContext.GetText(),
            SpanOf(nameContext),
            type,
            ownership,
            ownershipSpan,
            SpanOf(parameter)));
    }

    private TypeRef ParseType(PT.TypeContext context)
    {
        if (context.typeModifierList() is { } modifiers)
        {
            Unsupported(SpanOf(modifiers), "type modifier or annotation");
        }
        if (context.functionType() is not null)
        {
            Unsupported(SpanOf(context), "function type");
            return RawType(context);
        }
        if (context.nullableType() is not null)
        {
            Unsupported(SpanOf(context), "nullable type");
            return RawType(context);
        }
        if (context.definitelyNonNullableType() is not null)
        {
            Unsupported(SpanOf(context), "definitely non-null type");
            return RawType(context);
        }
        if (context.parenthesizedType() is { } parenthesized)
        {
            return ParseType(parenthesized.type());
        }
        if (context.typeReference() is { } reference)
        {
            if (reference.DYNAMIC() is not null)
            {
                Unsupported(SpanOf(reference), "dynamic type");
                return new TypeRef("dynamic", SpanOf(reference));
            }
            if (reference.userType() is { } userType)
            {
                return BuildUserType(userType);
            }
        }

        Unsupported(SpanOf(context), "type syntax");
        return RawType(context);
    }

    private TypeRef BuildUserType(PT.UserTypeContext context)
    {
        var names = new List<string>();
        foreach (var part in context.simpleUserType() ?? Array.Empty<PT.SimpleUserTypeContext>())
        {
            if (part.typeArguments() is { } typeArguments)
            {
                Unsupported(SpanOf(typeArguments), "generic type arguments");
            }
            names.Add(part.simpleIdentifier()?.GetText() ?? part.GetText());
        }

        return new TypeRef(string.Join(".", names), SpanOf(context));
    }

    private static TypeRef RawType(ParserRuleContext context) =>
        new(context.GetText(), SpanOf(context));

    // ---- statements --------------------------------------------------------

    private IReadOnlyList<Stmt> BuildStatements(PT.StatementsContext? statements)
    {
        if (statements is null)
        {
            return Array.Empty<Stmt>();
        }

        var result = new List<Stmt>();
        foreach (var statement in statements.statement() ?? Array.Empty<PT.StatementContext>())
        {
            if (BuildStatement(statement) is { } built)
            {
                result.Add(built);
            }
        }
        return result;
    }

    private Stmt? BuildStatement(PT.StatementContext context)
    {
        if (context.declaration() is { } declaration)
        {
            return BuildDeclaration(declaration);
        }
        if (context.assignment() is { } assignment)
        {
            return BuildAssignment(assignment);
        }
        if (context.loopStatement() is { } loop)
        {
            return BuildLoop(loop);
        }
        if (context.blockLevelExpression() is { } expressionStatement)
        {
            return BuildBlockLevelExpression(expressionStatement);
        }

        Unsupported(SpanOf(context), "statement");
        return null;
    }

    private Stmt? BuildDeclaration(PT.DeclarationContext context)
    {
        if ((context.labelDefinition()?.Length ?? 0) > 0)
        {
            Unsupported(SpanOf(context.labelDefinition(0)), "label");
        }
        if (context.propertyDeclaration() is { } property)
        {
            return BuildLocal(property);
        }
        if (context.fullMultiPropertyDeclaration() is not null)
        {
            Unsupported(SpanOf(context), "destructuring declaration");
        }
        else if (context.functionDeclaration() is not null)
        {
            Unsupported(SpanOf(context), "nested function declaration");
        }
        else if (context.classDeclaration() is not null)
        {
            Unsupported(SpanOf(context), "local class declaration");
        }
        else if (context.objectDeclaration() is not null)
        {
            Unsupported(SpanOf(context), "local object declaration");
        }
        else if (context.typeAlias() is not null)
        {
            Unsupported(SpanOf(context), "local type alias");
        }
        else
        {
            Unsupported(SpanOf(context), "declaration");
        }
        return null;
    }

    private LocalDecl? BuildLocal(PT.PropertyDeclarationContext context)
    {
        if (context.propertyModifierList() is { } modifiers)
        {
            Unsupported(SpanOf(modifiers), "property modifier or annotation");
        }
        if (context.typeParameters() is { } typeParameters)
        {
            Unsupported(SpanOf(typeParameters), "generic property type parameters");
        }
        if (context.type() is { } receiverType)
        {
            Unsupported(SpanOf(receiverType), "extension property receiver type");
        }
        if (context.typeConstraints() is { } constraints)
        {
            Unsupported(SpanOf(constraints), "type constraints");
        }
        if (context.multiVariableDeclaration() is not null)
        {
            Unsupported(SpanOf(context), "destructuring declaration");
            return null;
        }
        if (context.getter() is { } getter)
        {
            Unsupported(SpanOf(getter), "property getter");
        }
        if (context.setter() is { } setter)
        {
            Unsupported(SpanOf(setter), "property setter");
        }
        if (context.explicitBackingField() is { } backingField)
        {
            Unsupported(SpanOf(backingField), "explicit backing field");
        }
        if (context.BY() is not null)
        {
            Unsupported(SpanOf(context), "delegated property");
        }

        var variable = context.variableDeclaration();
        if (variable is null)
        {
            Unsupported(SpanOf(context), "property declaration without a variable");
            return null;
        }

        var nameContext = variable.simpleIdentifier();
        if (nameContext is null)
        {
            Unsupported(SpanOf(variable), "variable declaration without a name");
            return null;
        }

        var declaredType = variable.type() is { } typeContext ? ParseType(typeContext) : null;
        var initializer = context.expression() is { } expression ? BuildExpr(expression) : null;
        var (ownership, ownershipSpan) = OwnershipOf(context.ownershipModifier());

        return new LocalDecl(
            nameContext.GetText(),
            SpanOf(nameContext),
            declaredType,
            context.VAR() is not null,
            initializer,
            ownership,
            ownershipSpan,
            SpanOf(context));
    }

    private AssignmentStmt? BuildAssignment(PT.AssignmentContext context)
    {
        var assignmentOperator = context.assignmentOperator();
        if (assignmentOperator?.ASSIGNMENT() is null)
        {
            Unsupported(SpanOf(assignmentOperator ?? (ParserRuleContext)context), "compound assignment");
        }

        var target = context.prefixUnaryExpression() is { } targetContext
            ? BuildPrefixUnary(targetContext)
            : new ErrorExpr(SpanOf(context));
        if (target is not (NameExpr or IndexExpr))
        {
            Unsupported(SpanOf(context), "assignment to a non-name, non-index target");
            target = new ErrorExpr(SpanOf(context));
        }

        var value = context.expression() is { } valueContext
            ? BuildExpr(valueContext)
            : new ErrorExpr(SpanOf(context));

        return new AssignmentStmt(target, value, SpanOf(context));
    }

    private Stmt? BuildLoop(PT.LoopStatementContext context)
    {
        if ((context.labelDefinition()?.Length ?? 0) > 0)
        {
            Unsupported(SpanOf(context.labelDefinition(0)), "loop label");
        }
        if (context.whileExpression() is { } whileExpression)
        {
            var condition = whileExpression.expression() is { } conditionContext
                ? BuildExpr(conditionContext)
                : new ErrorExpr(SpanOf(whileExpression));
            var body = BuildControlBodyStatements(whileExpression.controlStructureBody());
            return new WhileStmt(condition, body, SpanOf(context));
        }
        if (context.forExpression() is not null)
        {
            Unsupported(SpanOf(context.forExpression()), "for loop");
            return null;
        }
        if (context.doWhileExpression() is not null)
        {
            Unsupported(SpanOf(context.doWhileExpression()), "do-while loop");
            return null;
        }

        Unsupported(SpanOf(context), "loop statement");
        return null;
    }

    private Stmt BuildBlockLevelExpression(PT.BlockLevelExpressionContext context)
    {
        if ((context.annotations()?.Length ?? 0) > 0)
        {
            Unsupported(SpanOf(context.annotations(0)), "statement annotation");
        }

        var expression = context.expression();
        if (expression is null)
        {
            Unsupported(SpanOf(context), "expression statement");
            return new ExpressionStmt(new ErrorExpr(SpanOf(context)), SpanOf(context));
        }

        var atomic = UnwrapToAtomic(expression);
        if (atomic?.ifExpression() is { } ifExpression)
        {
            return BuildIfStatement(ifExpression, SpanOf(context));
        }
        if (atomic?.jumpExpression() is { } jump)
        {
            if (jump.RETURN() is not null)
            {
                var value = jump.expression() is { } valueContext ? BuildExpr(valueContext) : null;
                return new ReturnStmt(value, SpanOf(context));
            }

            Unsupported(SpanOf(jump), JumpUnsupportedMessage(jump));
            return new ExpressionStmt(new ErrorExpr(SpanOf(context)), SpanOf(context));
        }

        return new ExpressionStmt(BuildExpr(expression), SpanOf(context));
    }

    private static string JumpUnsupportedMessage(PT.JumpExpressionContext jump)
    {
        if (jump.THROW() is not null)
        {
            return "throw expression";
        }
        if (jump.RETURN_AT() is not null)
        {
            return "labeled return";
        }
        if (jump.CONTINUE() is not null || jump.CONTINUE_AT() is not null)
        {
            return "continue";
        }
        return "break";
    }

    private IfStmt BuildIfStatement(PT.IfExpressionContext context, TextSpan statementSpan)
    {
        var condition = context.expression() is { } conditionContext
            ? BuildExpr(conditionContext)
            : new ErrorExpr(SpanOf(context));
        var bodies = context.controlStructureBody() ?? Array.Empty<PT.ControlStructureBodyContext>();

        var thenBody = bodies.Length > 0
            ? BuildControlBodyStatements(bodies[0])
            : Array.Empty<Stmt>();
        IReadOnlyList<Stmt>? elseBody = null;
        if (context.ELSE() is not null)
        {
            elseBody = bodies.Length > 1
                ? BuildControlBodyStatements(bodies[1])
                : Array.Empty<Stmt>();
        }

        return new IfStmt(condition, thenBody, elseBody, statementSpan);
    }

    private IReadOnlyList<Stmt> BuildControlBodyStatements(PT.ControlStructureBodyContext? body)
    {
        if (body is null)
        {
            return Array.Empty<Stmt>();
        }
        if (body.block() is { } block)
        {
            return BuildStatements(block.statements());
        }
        if (body.statement() is { } statement && BuildStatement(statement) is { } built)
        {
            return [built];
        }
        return Array.Empty<Stmt>();
    }

    private Expr BuildControlBodyExpression(PT.ControlStructureBodyContext? body)
    {
        if (body is null)
        {
            Unsupported(new TextSpan(0, 0), "if-expression branch");
            return new ErrorExpr(new TextSpan(0, 0));
        }
        if (body.block() is { } block)
        {
            var statements = BuildStatements(block.statements());
            return StatementListToExpression(statements, SpanOf(block));
        }
        if (body.statement() is { } statement && BuildStatement(statement) is { } built)
        {
            return StatementListToExpression([built], SpanOf(body));
        }
        return new ErrorExpr(SpanOf(body));
    }

    private Expr StatementListToExpression(IReadOnlyList<Stmt> statements, TextSpan span)
    {
        if (statements.Count == 1)
        {
            if (statements[0] is ExpressionStmt expressionStatement)
            {
                return expressionStatement.Expression;
            }
            if (statements[0] is ReturnStmt { Value: { } value })
            {
                return value;
            }
            Unsupported(span, "if-expression branch is not an expression");
            return new ErrorExpr(span);
        }

        if (statements.Count == 0)
        {
            Unsupported(span, "empty if-expression branch");
            return new ErrorExpr(span);
        }

        Unsupported(span, "multi-statement if-expression branch");
        return new ErrorExpr(span);
    }

    // ---- expressions -------------------------------------------------------

    private Expr BuildExpr(PT.ExpressionContext context)
    {
        if (context.equalityOperation() is { } equality)
        {
            var op = equality.GetText();
            if (op is not ("==" or "!="))
            {
                Unsupported(SpanOf(equality), $"reference equality operator '{op}'");
            }
            var operands = context.expression() ?? Array.Empty<PT.ExpressionContext>();
            var left = operands.Length > 0 ? BuildExpr(operands[0]) : new ErrorExpr(SpanOf(context));
            var right = operands.Length > 1 ? BuildExpr(operands[1]) : new ErrorExpr(SpanOf(context));
            return new BinaryExpr(op, left, right, SpanOf(context));
        }
        if (context.CONJ() is not null || context.DISJ() is not null)
        {
            var op = context.CONJ() is not null ? "&&" : "||";
            var operands = context.expression() ?? Array.Empty<PT.ExpressionContext>();
            var left = operands.Length > 0 ? BuildExpr(operands[0]) : new ErrorExpr(SpanOf(context));
            var right = operands.Length > 1 ? BuildExpr(operands[1]) : new ErrorExpr(SpanOf(context));
            return new BinaryExpr(op, left, right, SpanOf(context));
        }
        if (context.comparison() is { } comparison)
        {
            var operands = comparison.infixExpression() ?? Array.Empty<PT.InfixExpressionContext>();
            var left = operands.Length > 0 ? BuildInfix(operands[0]) : new ErrorExpr(SpanOf(context));
            var right = operands.Length > 1 ? BuildInfix(operands[1]) : new ErrorExpr(SpanOf(context));
            return new BinaryExpr(comparison.comparisonOperator()?.GetText() ?? "?", left, right, SpanOf(context));
        }
        if (context.infixExpression() is { } infix)
        {
            return BuildInfix(infix);
        }

        Unsupported(SpanOf(context), "expression");
        return new ErrorExpr(SpanOf(context));
    }

    private Expr BuildInfix(PT.InfixExpressionContext context)
    {
        if (context.multiplicativeOperation() is { } multiplicative)
        {
            var (left, right) = BuildInfixOperands(context);
            return new BinaryExpr(multiplicative.GetText(), left, right, SpanOf(context));
        }
        if (context.additiveOperator() is { } additive)
        {
            var (left, right) = BuildInfixOperands(context);
            return new BinaryExpr(additive.GetText(), left, right, SpanOf(context));
        }

        var unsupportedForm = DescribeUnsupportedInfix(context);
        if (unsupportedForm is not null)
        {
            var (left, right) = BuildInfixOperands(context);
            _ = right; // built for nested diagnostics only
            Unsupported(SpanOf(context), unsupportedForm);
            return left;
        }

        if (context.prefixUnaryExpression() is { } prefix)
        {
            return BuildPrefixUnary(prefix);
        }

        Unsupported(SpanOf(context), "expression");
        return new ErrorExpr(SpanOf(context));
    }

    private (Expr Left, Expr Right) BuildInfixOperands(PT.InfixExpressionContext context)
    {
        var operands = context.infixExpression() ?? Array.Empty<PT.InfixExpressionContext>();
        var left = operands.Length > 0 ? BuildInfix(operands[0]) : new ErrorExpr(SpanOf(context));
        var right = operands.Length > 1 ? BuildInfix(operands[1]) : new ErrorExpr(SpanOf(context));
        return (left, right);
    }

    private static string? DescribeUnsupportedInfix(PT.InfixExpressionContext context)
    {
        if (context.RANGE() is not null || context.RANGE_UNTIL() is not null)
        {
            return "range expression";
        }
        if (context.ELVIS() is not null)
        {
            return "elvis expression";
        }
        if (context.inOperator() is not null)
        {
            return "'in' expression";
        }
        if (context.isOperator() is not null)
        {
            return "'is' expression";
        }
        if (context.simpleIdentifier() is not null && (context.infixExpression()?.Length ?? 0) > 1)
        {
            return "infix function call";
        }
        if ((context.typeOperation()?.Length ?? 0) > 0)
        {
            return "type cast or check";
        }
        return null;
    }

    private Expr BuildPrefixUnary(PT.PrefixUnaryExpressionContext context)
    {
        var expression = context.postfixUnaryExpression() is { } postfix
            ? BuildPostfix(postfix)
            : new ErrorExpr(SpanOf(context));

        var operations = context.prefixUnaryOperation() ?? Array.Empty<PT.PrefixUnaryOperationContext>();
        for (var i = operations.Length - 1; i >= 0; i--)
        {
            var operation = operations[i];
            if (operation.ADD() is not null)
            {
                expression = new UnaryExpr("+", expression, SpanOf(context));
            }
            else if (operation.SUB() is not null)
            {
                expression = new UnaryExpr("-", expression, SpanOf(context));
            }
            else if (operation.EXCL() is not null && operation.EXCL_EXCL() is null)
            {
                expression = new UnaryExpr("!", expression, SpanOf(context));
            }
            else if (operation.annotations() is { } annotations)
            {
                Unsupported(SpanOf(annotations), "prefix annotation");
            }
            else if (operation.labelDefinition() is { } label)
            {
                Unsupported(SpanOf(label), "label");
            }
            else
            {
                Unsupported(SpanOf(operation), $"prefix operator '{operation.GetText()}'");
            }
        }

        return expression;
    }

    private Expr BuildPostfix(PT.PostfixUnaryExpressionContext context)
    {
        var expression = context.atomicExpression() is { } atomic
            ? BuildAtomic(atomic)
            : new ErrorExpr(SpanOf(context));

        var operations = new List<(int Start, Func<Expr, Expr> Apply)>();
        foreach (var operation in context.postfixUnaryOperation()
                     ?? Array.Empty<PT.PostfixUnaryOperationContext>())
        {
            var captured = operation;
            operations.Add((captured.Start.StartIndex, current => ApplyPostfixOperation(current, captured)));
        }
        foreach (var chain in context.postfixCallChain() ?? Array.Empty<PT.PostfixCallChainContext>())
        {
            var captured = chain;
            operations.Add((captured.Start.StartIndex, current => ApplyPostfixCallChain(current, captured)));
        }
        operations.Sort((left, right) => left.Start.CompareTo(right.Start));

        foreach (var (_, apply) in operations)
        {
            expression = apply(expression);
        }

        return expression;
    }

    private Expr ApplyPostfixOperation(Expr expression, PT.PostfixUnaryOperationContext context)
    {
        if (context.arrayAccess() is { } arrayAccess)
        {
            return BuildArrayAccess(expression, arrayAccess);
        }
        if (context.memberAccessOperator() is { } memberAccess)
        {
            return BuildMemberAccess(expression, context, memberAccess);
        }
        if (context.COLONCOLON() is not null)
        {
            Unsupported(SpanOf(context), "callable reference");
        }
        else if (context.INCR() is not null || context.DECR() is not null)
        {
            Unsupported(SpanOf(context), "increment/decrement");
        }
        else if (context.EXCL_EXCL() is not null)
        {
            Unsupported(SpanOf(context), "not-null assertion '!!'");
        }
        else
        {
            Unsupported(SpanOf(context), "postfix operation");
        }

        return expression;
    }

    private Expr BuildArrayAccess(Expr receiver, PT.ArrayAccessContext context)
    {
        var indices = context.expression() ?? Array.Empty<PT.ExpressionContext>();
        if (indices.Length != 1)
        {
            Unsupported(SpanOf(context), "multi-dimensional array access");
        }

        var index = indices.Length > 0 ? BuildExpr(indices[0]) : new ErrorExpr(SpanOf(context));
        return new IndexExpr(receiver, index, SpanThrough(receiver.Span, context));
    }

    private Expr BuildMemberAccess(
        Expr receiver,
        PT.PostfixUnaryOperationContext context,
        PT.MemberAccessOperatorContext memberAccess)
    {
        if (memberAccess.QUEST() is not null)
        {
            Unsupported(SpanOf(memberAccess), "safe call '?.'");
        }

        if (context.simpleIdentifier() is { } member)
        {
            return new MemberAccessExpr(
                receiver,
                member.GetText(),
                SpanOf(member),
                SpanThrough(receiver.Span, context));
        }

        if (context.parenthesizedExpression() is { } parenthesized)
        {
            Unsupported(SpanOf(parenthesized), "member access with a parenthesized target");
        }
        else if (context.CLASS() is not null)
        {
            Unsupported(SpanOf(context), "class literal");
        }
        else
        {
            Unsupported(SpanOf(context), "member access");
        }

        return receiver;
    }

    private Expr ApplyPostfixCallChain(Expr expression, PT.PostfixCallChainContext context)
    {
        if (context.annotatedLambda() is { } lambda)
        {
            Unsupported(SpanOf(lambda), "trailing lambda argument");
        }

        foreach (var suffix in context.callSuffixWithoutLambda()
                     ?? Array.Empty<PT.CallSuffixWithoutLambdaContext>())
        {
            if (suffix.typeArguments() is { } typeArguments)
            {
                Unsupported(SpanOf(typeArguments), "type arguments in call");
            }

            var valueArguments = suffix.valueArguments();
            if (valueArguments is null)
            {
                continue;
            }

            var arguments = new List<Expr>();
            foreach (var argument in valueArguments.valueArgument()
                         ?? Array.Empty<PT.ValueArgumentContext>())
            {
                if (argument.simpleIdentifier() is not null && argument.ASSIGNMENT() is not null)
                {
                    Unsupported(SpanOf(argument), "named argument");
                }
                if (argument.MULT() is not null)
                {
                    Unsupported(SpanOf(argument), "spread argument");
                }
                arguments.Add(argument.expression() is { } argumentExpression
                    ? BuildExpr(argumentExpression)
                    : new ErrorExpr(SpanOf(argument)));
            }

            if (expression is NameExpr name)
            {
                expression = new CallExpr(
                    name.Name,
                    name.Span,
                    arguments,
                    SpanThrough(expression.Span, suffix));
            }
            else
            {
                Unsupported(SpanOf(context), "call on a non-name expression");
            }
        }

        return expression;
    }

    private Expr BuildAtomic(PT.AtomicExpressionContext context)
    {
        if (context.parenthesizedExpression() is { } parenthesized)
        {
            return parenthesized.expression() is { } inner
                ? BuildExpr(inner)
                : new ErrorExpr(SpanOf(context));
        }
        if (context.literalConstant() is { } literal)
        {
            return BuildLiteral(literal);
        }
        if (context.simpleIdentifier() is { } identifier)
        {
            return new NameExpr(identifier.GetText(), SpanOf(identifier));
        }
        if (context.ifExpression() is { } ifExpression)
        {
            return BuildIfExpression(ifExpression);
        }
        if (context.jumpExpression() is { } jump)
        {
            Unsupported(SpanOf(jump), "jump expression used as a value");
            return new ErrorExpr(SpanOf(context));
        }
        if (context.anonymousFunction() is not null || context.functionLiteral() is not null)
        {
            Unsupported(SpanOf(context), "lambda or function literal");
        }
        else if (context.thisExpression() is not null)
        {
            Unsupported(SpanOf(context), "'this' expression");
        }
        else if (context.superExpression() is not null)
        {
            Unsupported(SpanOf(context), "'super' expression");
        }
        else if (context.whenExpression() is not null)
        {
            Unsupported(SpanOf(context), "when expression");
        }
        else if (context.tryExpression() is not null)
        {
            Unsupported(SpanOf(context), "try expression");
        }
        else if (context.objectLiteral() is not null)
        {
            Unsupported(SpanOf(context), "object literal");
        }
        else if (context.collectionLiteral() is not null)
        {
            Unsupported(SpanOf(context), "collection literal");
        }
        else if (context.callableReference() is not null)
        {
            Unsupported(SpanOf(context), "callable reference");
        }
        else
        {
            Unsupported(SpanOf(context), "expression");
        }

        return new ErrorExpr(SpanOf(context));
    }

    private Expr BuildIfExpression(PT.IfExpressionContext context)
    {
        var condition = context.expression() is { } conditionContext
            ? BuildExpr(conditionContext)
            : new ErrorExpr(SpanOf(context));
        var bodies = context.controlStructureBody() ?? Array.Empty<PT.ControlStructureBodyContext>();

        var thenBranch = bodies.Length > 0
            ? BuildControlBodyExpression(bodies[0])
            : new ErrorExpr(SpanOf(context));
        Expr elseBranch;
        if (context.ELSE() is null)
        {
            Unsupported(SpanOf(context), "if-expression without an else branch");
            elseBranch = new ErrorExpr(SpanOf(context));
        }
        else
        {
            elseBranch = bodies.Length > 1
                ? BuildControlBodyExpression(bodies[1])
                : new ErrorExpr(SpanOf(context));
        }

        return new IfExpr(condition, thenBranch, elseBranch, SpanOf(context));
    }

    private Expr BuildLiteral(PT.LiteralConstantContext context)
    {
        var span = SpanOf(context);
        if (context.BooleanLiteral() is { } boolean)
        {
            return new BoolLiteral(boolean.GetText() == "true", span);
        }
        if (context.IntegerLiteral() is { } integer)
        {
            return new IntLiteral(ParseInteger(integer.GetText(), 10, span), span);
        }
        if (context.HexLiteral() is { } hex)
        {
            return new IntLiteral(ParseInteger(hex.GetText(), 16, span), span);
        }
        if (context.BinLiteral() is { } binary)
        {
            return new IntLiteral(ParseInteger(binary.GetText(), 2, span), span);
        }
        if (context.LongLiteral() is not null)
        {
            Unsupported(span, "long literal");
        }
        else if (context.UnsignedLiteral() is not null)
        {
            Unsupported(span, "unsigned literal");
        }
        else if (context.RealLiteral() is not null)
        {
            Unsupported(span, "floating-point literal");
        }
        else if (context.CharacterLiteral() is not null)
        {
            Unsupported(span, "character literal");
        }
        else if (context.stringLiteral() is not null)
        {
            Unsupported(span, "string literal");
        }
        else if (context.NullLiteral() is not null)
        {
            Unsupported(span, "null literal");
        }
        else
        {
            Unsupported(span, "literal");
        }

        return new ErrorExpr(span);
    }

    private long ParseInteger(string text, int radix, TextSpan span)
    {
        var clean = text.Replace("_", string.Empty, StringComparison.Ordinal);
        if (radix != 10)
        {
            clean = clean[2..];
        }
        try
        {
            return Convert.ToInt64(clean, radix);
        }
        catch (Exception exception) when (exception is FormatException or OverflowException or ArgumentException)
        {
            Unsupported(span, $"integer literal '{text}'");
            return 0;
        }
    }

    // ---- ownership and spans ----------------------------------------------

    private static (OwnershipModifier Ownership, TextSpan? Span) OwnershipOf(
        PT.OwnershipModifierContext? context)
    {
        if (context is null)
        {
            return (OwnershipModifier.None, null);
        }

        var modifier = context.GetText() switch
        {
            "owned" => OwnershipModifier.Owned,
            "borrow" => OwnershipModifier.Borrow,
            "move" => OwnershipModifier.Move,
            _ => OwnershipModifier.None,
        };
        return (modifier, SpanOf(context));
    }

    internal static string OwnershipWord(OwnershipModifier modifier) => modifier switch
    {
        OwnershipModifier.Owned => "owned",
        OwnershipModifier.Borrow => "borrow",
        OwnershipModifier.Move => "move",
        _ => string.Empty,
    };

    private static string IdentifierText(PT.IdentifierContext context) =>
        string.Join(".", (context.simpleIdentifier() ?? Array.Empty<PT.SimpleIdentifierContext>())
            .Select(part => part.GetText()));

    internal static TextSpan SpanOf(ParserRuleContext? context)
    {
        if (context?.Start is null || context.Stop is null)
        {
            return new TextSpan(0, 0);
        }

        var start = context.Start.StartIndex;
        var stop = context.Stop.StopIndex;
        if (start < 0)
        {
            return new TextSpan(0, 0);
        }
        if (stop < start)
        {
            stop = start;
        }
        return new TextSpan(start, stop - start + 1);
    }

    private static TextSpan SpanOf(PT.SimpleIdentifierContext? context) =>
        SpanOf((ParserRuleContext?)context);

    private static TextSpan SpanOf(PT.LabelDefinitionContext? context) =>
        SpanOf((ParserRuleContext?)context);

    private static TextSpan SpanOf(Antlr4.Runtime.Tree.ITerminalNode? token) =>
        token?.Symbol is { StartIndex: >= 0 } symbol
            ? new TextSpan(symbol.StartIndex, Math.Max(0, symbol.StopIndex - symbol.StartIndex + 1))
            : new TextSpan(0, 0);

    private static TextSpan SpanThrough(TextSpan start, ParserRuleContext context)
    {
        var end = SpanOf(context);
        if (end.Length == 0 && end.Start < start.Start)
        {
            return start;
        }
        var stop = end.Start + end.Length;
        return stop > start.Start
            ? new TextSpan(start.Start, stop - start.Start)
            : start;
    }

    // ---- unsupported-expression recovery ----------------------------------

    private static PT.AtomicExpressionContext? UnwrapToAtomic(PT.ExpressionContext? context)
    {
        if (context is null
            || context.equalityOperation() is not null
            || context.CONJ() is not null
            || context.DISJ() is not null
            || context.comparison() is not null)
        {
            return null;
        }
        return context.infixExpression() is { } infix ? UnwrapInfixToAtomic(infix) : null;
    }

    private static PT.AtomicExpressionContext? UnwrapInfixToAtomic(PT.InfixExpressionContext? context)
    {
        if (context is null
            || context.multiplicativeOperation() is not null
            || context.additiveOperator() is not null
            || (context.infixExpression()?.Length ?? 0) > 0
            || (context.typeOperation()?.Length ?? 0) > 0
            || context.simpleIdentifier() is not null
            || context.ELVIS() is not null
            || context.inOperator() is not null
            || context.isOperator() is not null
            || context.RANGE() is not null
            || context.RANGE_UNTIL() is not null)
        {
            return null;
        }
        return context.prefixUnaryExpression() is { } prefix ? UnwrapPrefixToAtomic(prefix) : null;
    }

    private static PT.AtomicExpressionContext? UnwrapPrefixToAtomic(PT.PrefixUnaryExpressionContext? context)
    {
        if (context is null || (context.prefixUnaryOperation()?.Length ?? 0) > 0)
        {
            return null;
        }
        return context.postfixUnaryExpression() is { } postfix ? UnwrapPostfixToAtomic(postfix) : null;
    }

    private static PT.AtomicExpressionContext? UnwrapPostfixToAtomic(PT.PostfixUnaryExpressionContext? context)
    {
        if (context is null
            || (context.postfixCallChain()?.Length ?? 0) > 0
            || (context.postfixUnaryOperation()?.Length ?? 0) > 0)
        {
            return null;
        }
        return context.atomicExpression();
    }

    // ---- diagnostics -------------------------------------------------------

    private void Unsupported(TextSpan span, string what) =>
        _diagnostics.Add(FrontendDiagnostics.Create(
            FrontendDiagnostics.UnsupportedSyntax,
            _sourcePath,
            _sourceText,
            span,
            $"{what} is not supported by the .NET frontend syntax subset"));
}
