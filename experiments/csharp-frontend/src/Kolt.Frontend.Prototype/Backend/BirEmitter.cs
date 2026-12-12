using System.Text.Json;
using System.Text.Json.Nodes;

namespace Kolt.Frontend.Prototype;

public sealed record BirEmitOptions(string FileClass, string? StdlibRefPath);

/// <summary>
/// Emits BIR JSON in the exact shapes the real bir2cir backend accepts (empirically
/// validated). Ownership modifiers are NOT emitted: the binder ignores them, so they
/// never reach this stage.
/// </summary>
public static class BirEmitter
{
    public static string Emit(BoundModel model, BirEmitOptions options) =>
        Emit(model, options.FileClass, options.StdlibRefPath);

    public static string Emit(BoundModel model, string fileClass, string? stdlibRefPath)
    {
        var root = new JsonObject
        {
            ["fileClass"] = fileClass,
            ["fields"] = new JsonArray(),
            ["properties"] = new JsonArray(),
            ["types"] = new JsonArray(),
            ["refTypes"] = new JsonArray(),
            ["typeAliases"] = new JsonArray(),
            ["methods"] = new JsonArray(model.Functions.Select(fn => EmitMethod(fn, fileClass, stdlibRefPath)).ToArray()),
        };
        return root.ToJsonString();
    }

    private static JsonObject EmitMethod(BoundFunction fn, string fileClass, string? stdlibRefPath)
    {
        var body = EmitFunctionBody(fn, fileClass, stdlibRefPath);
        var method = new JsonObject
        {
            ["name"] = fn.Name,
            ["static"] = true,
            ["declarationId"] = OwnDeclarationId(fileClass, fn.Name, fn.Params.Count),
            ["params"] = new JsonArray(fn.Params.Select(p =>
                (JsonNode)new JsonObject { ["name"] = p.Name, ["type"] = TypeNode(p.Type) }).ToArray()),
            ["ret"] = TypeNode(fn.ReturnType),
            ["body"] = body,
        };
        if (fn.Name == "main" && fn.Params.Count == 0)
        {
            method["entryPoint"] = true;
        }
        return method;
    }

    private static string OwnDeclarationId(string fileClass, string name, int arity) =>
        $"kolt-spike-v1:{fileClass}.{name}/{arity}";

    private static JsonArray EmitFunctionBody(BoundFunction fn, string fileClass, string? stdlibRefPath)
    {
        var context = new EmitContext(fileClass, stdlibRefPath);
        if (fn.IsExpressionBody)
        {
            var expr = fn.ExpressionBody ?? new BoundIntLiteral(0, fn.Span);
            if (fn.ReturnType == SimpleType.Unit)
            {
                return new JsonArray(new JsonObject
                {
                    ["k"] = "exprStmt",
                    ["expr"] = context.EmitExpr(expr),
                });
            }
            return new JsonArray(new JsonObject
            {
                ["k"] = "return",
                ["value"] = context.EmitExpr(expr),
            });
        }
        var body = new JsonArray();
        foreach (var stmt in fn.Body)
        {
            context.EmitStatement(stmt, body);
        }
        return body;
    }

    private static JsonObject TypeNode(SimpleType type) => type switch
    {
        SimpleType.Int => Fqn("kotlin.Int"),
        SimpleType.Boolean => Fqn("kotlin.Boolean"),
        SimpleType.Unit => Fqn("kotlin.Unit"),
        _ => Fqn("kotlin.Any"),
    };

    private static JsonObject Fqn(string name) => new() { ["t"] = "fqn", ["name"] = name };

    private static JsonObject NullableAny() => new()
    {
        ["t"] = "nullable",
        ["of"] = Fqn("kotlin.Any"),
    };

    private sealed record EmitContext(string FileClass, string? StdlibRefPath)
    {
        public void EmitStatement(BoundStmt stmt, JsonArray into)
        {
            switch (stmt)
            {
                case BoundLocalDecl local:
                    into.Add(new JsonObject
                    {
                        ["k"] = "var",
                        ["name"] = local.Name,
                        ["type"] = TypeNode(local.Type),
                        ["init"] = EmitExpr(local.Init),
                    });
                    break;
                case BoundAssign assign:
                    into.Add(new JsonObject
                    {
                        ["k"] = "setLocal",
                        ["name"] = assign.Name,
                        ["value"] = EmitExpr(assign.Value),
                    });
                    break;
                case BoundReturn ret when ret.Value == null:
                    into.Add(new JsonObject { ["k"] = "return" });
                    break;
                case BoundReturn ret:
                    into.Add(new JsonObject
                    {
                        ["k"] = "return",
                        ["value"] = EmitExpr(ret.Value),
                    });
                    break;
                case BoundIf ifStmt:
                {
                    var branches = new JsonArray();
                    branches.Add(new JsonObject
                    {
                        ["cond"] = EmitExpr(ifStmt.Cond),
                        ["body"] = EmitStatementList(ifStmt.ThenBlock),
                    });
                    if (ifStmt.ElseBlock != null)
                    {
                        branches.Add(new JsonObject
                        {
                            ["else"] = true,
                            ["body"] = EmitStatementList(ifStmt.ElseBlock),
                        });
                    }
                    into.Add(new JsonObject { ["k"] = "if", ["branches"] = branches });
                    break;
                }
                case BoundBlockStmt block:
                    foreach (var inner in block.Statements)
                    {
                        EmitStatement(inner, into);
                    }
                    break;
                case BoundExprStmt exprStmt:
                    into.Add(new JsonObject
                    {
                        ["k"] = "exprStmt",
                        ["expr"] = EmitExpr(exprStmt.Expr),
                    });
                    break;
                default:
                    throw new InvalidOperationException($"unsupported bound statement '{stmt.GetType().Name}'");
            }
        }

        private JsonArray EmitStatementList(IReadOnlyList<BoundStmt> statements)
        {
            var array = new JsonArray();
            foreach (var stmt in statements)
            {
                EmitStatement(stmt, array);
            }
            return array;
        }

        public JsonObject EmitExpr(BoundExpr expr) => expr switch
        {
            BoundIntLiteral lit => new JsonObject
            {
                ["k"] = "const",
                ["type"] = TypeNode(SimpleType.Int),
                ["value"] = JsonValue.Create(lit.Value),
            },
            BoundBoolLiteral lit => new JsonObject
            {
                ["k"] = "const",
                ["type"] = TypeNode(SimpleType.Boolean),
                ["value"] = JsonValue.Create(lit.Value),
            },
            BoundNameRef name => new JsonObject
            {
                ["k"] = "local",
                ["name"] = name.Name,
            },
            BoundBinary binary => new JsonObject
            {
                ["k"] = "binOp",
                ["op"] = binary.Op,
                ["lhs"] = EmitExpr(binary.Lhs),
                ["rhs"] = EmitExpr(binary.Rhs),
            },
            BoundUnary unary => new JsonObject
            {
                ["k"] = "unaryOp",
                ["op"] = unary.Op,
                ["e"] = EmitExpr(unary.Inner),
            },
            BoundIfExpr ifExpr => new JsonObject
            {
                ["k"] = "cond",
                ["cond"] = EmitExpr(ifExpr.Cond),
                ["then"] = EmitExpr(ifExpr.Then),
                ["else"] = EmitExpr(ifExpr.Else),
            },
            BoundCall call => EmitCall(call),
            _ => throw new InvalidOperationException($"unsupported bound expression '{expr.GetType().Name}'"),
        };

        private JsonObject EmitCall(BoundCall call)
        {
            if (call.IsPrintln)
            {
                if (StdlibRefPath == null)
                {
                    throw new InvalidOperationException(
                        "a stdlib reference path is required to emit a 'println' call");
                }
                var declarationId = StdlibIdentity.ResolvePrintlnDeclarationId(StdlibRefPath);
                var sig = call.Args.Count == 1
                    ? new JsonArray(NullableAny())
                    : new JsonArray();
                return new JsonObject
                {
                    ["k"] = "callStatic",
                    ["owner"] = Fqn("kotlin.io.ConsoleKt"),
                    ["method"] = "println",
                    ["declarationId"] = declarationId,
                    ["sig"] = sig,
                    ["args"] = EmitArgs(call),
                };
            }
            return new JsonObject
            {
                ["k"] = "callStatic",
                ["owner"] = Fqn(FileClass),
                ["method"] = call.Name,
                ["declarationId"] = OwnDeclarationId(FileClass, call.Name, call.Args.Count),
                ["sig"] = new JsonArray(call.SigTypes.Select(t => (JsonNode)TypeNode(t)).ToArray()),
                ["args"] = EmitArgs(call),
            };
        }

        private JsonArray EmitArgs(BoundCall call)
        {
            var args = new JsonArray();
            foreach (var arg in call.Args)
            {
                args.Add(EmitExpr(arg));
            }
            return args;
        }
    }
}

