using System;
using System.Linq;
using System.Reflection;
using Kolt.Bir;
using Kolt.Bir.Lowering;
using Kolt.Cir;

// Exact-view stable sort dispatch (issue-46 Step 9, route B).
// A sortWith/sort call whose receiver is proved exact at runtime (family-6
// guard shared with the size dispatch) sorts a private copy with a stable
// bottom-up merge over object buffers, reading elements through the direct
// IList<T> getter and writing back through the direct setter only after the
// sort completes. Comparator failures therefore leave the receiver untouched
// (zero writes), matching the incumbent copy-first contract. Every
// non-exact receiver keeps the incumbent call verbatim. The decision lives
// here in bir2cir, which owns the CLR physical representation; ilemit stays
// one-to-one and koltc makes no CLR decision.
static partial class ExactMutableViewDispatch
{
    static readonly TypeNode.Fqn Int32Type = new("System.Int32");
    static readonly TypeNode.Fqn ObjectType = new("System.Object");
    static readonly TypeNode.Fqn UnitType = new("kotlin.Unit");

    internal static bool TryExactSort(BirCallStatic call, ReferenceMetadataIndex refs,
        Func<TypeNode, TypeNode> projectValue, out IBirExpression rewritten)
    {
        rewritten = null;
        var method = call.Method.OrDefault();
        var natural = method == "sort";
        if (!natural && method != "sortWith") return false;
        if (call.Owner.OrDefault() is not TypeNode.Fqn { Name: "kotlin.collections.MutableCollectionsKt" }) return false;
        var arguments = call.Args.OrDefault();
        if (arguments == null || arguments.Length != (natural ? 1 : 2)) return false;
        var typeArgs = call.TypeArgs.OrDefault();
        if (typeArgs is not { Length: >= 1 } || typeArgs[0] == null) return false;
        var element = typeArgs[0];
        var sourceOwner = new TypeNode.Fqn("kotlin.collections.MutableList", new[]{ element });
        if (!TrySourceView(sourceOwner, refs, projectValue, out var view, out var family) || family != 6) return false;
        // Publishing an array-valued element into the native list must keep the
        // incumbent exposure semantics; stay on the incumbent path there
        // (same restriction as the exact list mutations).
        if (TypedPhysicalValueCoercion.MayHoldArray(view.Args[0], refs)) return false;
        var signatureIndex = new[]{ Int32Type };
        if (!refs.TryForeignStarMethod(view, "get_Count", null, 0, Array.Empty<TypeNode>(),
                out var countDeclaring, out _, out _, out var countMethod)) return false;
        if (!refs.TryForeignStarMethod(view, "get_Item", null, 0, signatureIndex,
                out var getDeclaring, out _, out _, out var getMethod)) return false;
        var setSignature = new[]{ Int32Type, view.Args[0] };
        if (!refs.TryForeignStarMethod(view, "set_Item", null, 0, setSignature,
                out var setDeclaring, out _, out _, out var setMethod)) return false;
        var countOwner = CloseDeclaring((TypeNode.Fqn)countDeclaring, view.Args);
        var getOwner = CloseDeclaring((TypeNode.Fqn)getDeclaring, view.Args);
        var setOwner = CloseDeclaring((TypeNode.Fqn)setDeclaring, view.Args);

        MethodInfo compareMethod = null;
        TypeNode.Fqn compareOwner = null;
        var comparableCore = refs.CoreType("System.IComparable");
        var hasComparable = comparableCore != null && comparableCore.GetMethods()
            .Any(m => m.Name == "CompareTo" && m.GetParameters().Length == 1);
        if (natural)
        {
            if (!hasComparable) return false;
        }
        else
        {
            var comparatorType = call.Sig.OrEmpty().FirstOrDefault(t => t is TypeNode.Fqn { Name: "kotlin.Comparator$star" }) as TypeNode.Fqn;
            if (!ResolveComparatorCompare(refs, element, comparatorType, out compareMethod, out compareOwner)) return false;
        }

        IBirExpression Compare(IBirExpression comparatorRead, IBirExpression left, IBirExpression right)
        {
            if (natural)
                return ClrMemberResolution.CompilerCoreInstanceCall(refs, new TypeNode.Fqn("System.IComparable"),
                    "CompareTo", left, new[]{ refs.CoreType("System.Object") }, new[]{ right });
            return ClrMemberResolution.ExactInstanceCall(null, refs, compareMethod, compareOwner,
                comparatorRead, new[]{ left, right });
        }

        IBirExpression SortBlock(BirLocal receiverLocal, IBirExpression comparatorRead)
        {
            string Recv() => receiverLocal.Name.Value;
            IBirExpression Read(string name) => new BirLocal { Name = name };
            IBirExpression GetCount() => ClrMemberResolution.ExactInstanceCall(null, refs, countMethod, countOwner,
                Read(Recv()), Array.Empty<IBirExpression>());
            IBirExpression GetItem(IBirExpression index) => ClrMemberResolution.ExactInstanceCall(null, refs, getMethod, getOwner,
                Read(Recv()), new[]{ index });
            IBirExpression SetItem(IBirExpression index, IBirExpression value) =>
                ClrMemberResolution.ExactInstanceCall(null, refs, setMethod, setOwner, Read(Recv()), new[]{ index, value });
            static OptionalField<IBirExpression> E(IBirExpression value) => OptionalField<IBirExpression>.Of(value);
            static BirConstant Int(int value) => new() { Type = Int32Type, Value = new BirLiteral.IntegerLiteral(value) };
            static BirBinaryOperation Bin(string op, IBirExpression left, IBirExpression right) =>
                new() { Op = op, Lhs = E(left), Rhs = E(right) };
            static BirVariable Var(string name, TypeNode type, IBirExpression init) =>
                new() { Name = name, Type = BirGraphValue.CopyType(type), Init = E(init) };
            static BirSetLocal Set(string name, IBirExpression value) => new() { Name = name, Value = E(value) };
            BirArrayGet ArrGet(string array, IBirExpression index) =>
                new() { Array = E(Read(array)), Index = E(index), Elem = ObjectType };
            BirArraySet ArrSet(string array, IBirExpression index, IBirExpression value) =>
                new() { Array = E(Read(array)), Index = E(index), Elem = ObjectType, Value = E(value) };
            static BirExpressionStatement Expr(IBirExpression expr) => new() { Expr = E(expr) };

            var n = CallEvalLowering.FreshBindingId();
            var buf = CallEvalLowering.FreshBindingId();
            var scr = CallEvalLowering.FreshBindingId();
            var tmp = CallEvalLowering.FreshBindingId();
            var i = CallEvalLowering.FreshBindingId();
            var width = CallEvalLowering.FreshBindingId();
            var lo = CallEvalLowering.FreshBindingId();
            var mid = CallEvalLowering.FreshBindingId();
            var hi = CallEvalLowering.FreshBindingId();
            var ii = CallEvalLowering.FreshBindingId();
            var jj = CallEvalLowering.FreshBindingId();
            var k = CallEvalLowering.FreshBindingId();
            var arrayType = new TypeNode.Array(ObjectType);

            IBirStatement[] MergeRun()
            {
                IBirExpression Left() => ArrGet(buf, Read(ii));
                IBirExpression Right() => ArrGet(buf, Read(jj));
                IBirExpression Cmp() => comparatorRead == null
                    ? Compare(null, Left(), Right())
                    : Compare(CloneLocal(comparatorRead), Left(), Right());
                var takeLeft = new BirIf { Branches = new[] {
                    new BirBranch { Cond = E(Bin("<=", Cmp(), Int(0))),
                        Body = new IBirStatement[] { Expr(ArrSet(scr, Read(k), Left())), Set(ii, Bin("+", Read(ii), Int(1))) } },
                    new BirBranch { Else = true, Body = new IBirStatement[] { Expr(ArrSet(scr, Read(k), Right())), Set(jj, Bin("+", Read(jj), Int(1))) } },
                } };
                var bothLive = new BirIf { Branches = new[] {
                    new BirBranch { Cond = E(Bin("<", Read(jj), Read(hi))), Body = new IBirStatement[] { takeLeft } },
                    new BirBranch { Else = true, Body = new IBirStatement[] { Expr(ArrSet(scr, Read(k), Left())), Set(ii, Bin("+", Read(ii), Int(1))) } },
                } };
                var bodyInner = new IBirStatement[] {
                    new BirIf { Branches = new[] {
                        new BirBranch { Cond = E(Bin("<", Read(ii), Read(mid))), Body = new IBirStatement[] { bothLive } },
                        new BirBranch { Else = true, Body = new IBirStatement[] { Expr(ArrSet(scr, Read(k), Right())), Set(jj, Bin("+", Read(jj), Int(1))) } },
                    } },
                    Set(k, Bin("+", Read(k), Int(1))),
                };
                return new IBirStatement[] {
                    new BirWhile { Cond = E(Bin("<", Read(k), Read(hi))), Body = bodyInner },
                };
            }

            IBirStatement MinIndex(string target, IBirExpression candidate) => new BirIf { Branches = new[] {
                new BirBranch { Cond = E(Bin("<", candidate, Read(n))), Body = new IBirStatement[] { Set(target, (IBirExpression)((BirGraphValue)candidate).DeepClone()) } },
                new BirBranch { Else = true, Body = new IBirStatement[] { Set(target, Read(n)) } },
            } };

            var mergePass = new BirWhile {
                Cond = E(Bin("<", Read(lo), Read(n))),
                Body = new IBirStatement[] {
                    MinIndex(mid, Bin("+", Read(lo), Read(width))),
                    MinIndex(hi, Bin("+", Read(mid), Read(width))),
                    Set(ii, Read(lo)),
                    Set(jj, Read(mid)),
                    Set(k, Read(lo)),
                }.Concat(MergeRun()).Concat(new IBirStatement[] {
                    Set(lo, Read(hi)),
                }).ToArray(),
            };
            var sortPasses = new BirWhile {
                Cond = E(Bin("<", Read(width), Read(n))),
                Body = new IBirStatement[] {
                    Set(lo, Int(0)),
                    mergePass,
                    Set(tmp, Read(buf)),
                    Set(buf, Read(scr)),
                    Set(scr, Read(tmp)),
                    Set(width, Bin("+", Read(width), Read(width))),
                },
            };
            var copyIn = new BirWhile {
                Cond = E(Bin("<", Read(i), Read(n))),
                Body = new IBirStatement[] {
                    Expr(ArrSet(buf, Read(i), new BirCast { Type = ObjectType, E = E(GetItem(Read(i))) })),
                    Set(i, Bin("+", Read(i), Int(1))),
                },
            };
            // Writeback parity with the incumbent iterator loop
            // (MutableCollectionsKt.sortWith + ClrProjectedMutableListIterator):
            // each step reads the live count and, once the cursor reaches it
            // (the comparator structurally shrank the receiver), throws
            // InvalidOperationException instead of publishing through a stale
            // index. Size-preserving replacement and growth publish normally,
            // exactly as the incumbent's cursor writeback does.
            var writeBack = new BirWhile {
                Cond = E(Bin("<", Read(i), Read(n))),
                Body = new IBirStatement[] {
                    new BirIf { Branches = new[] {
                        new BirBranch { Cond = E(Bin(">=", Read(i), GetCount())), Body = new IBirStatement[] {
                            new BirThrow { Value = new BirNew {
                                Type = new TypeNode.Fqn("System.InvalidOperationException"),
                                Args = Array.Empty<IBirExpression>(), ArgTypes = Array.Empty<TypeNode>(),
                            } },
                        } },
                    } },
                    Expr(SetItem(Read(i), ArrGet(buf, Read(i)))),
                    Set(i, Bin("+", Read(i), Int(1))),
                },
            };
            return new BirValueBlock {
                Stmts = new IBirStatement[] {
                    Var(n, Int32Type, GetCount()),
                    Var(buf, arrayType, new BirNewArraySized { Elem = ObjectType, Size = E(Read(n)) }),
                    Var(scr, arrayType, new BirNewArraySized { Elem = ObjectType, Size = E(Read(n)) }),
                    Var(tmp, arrayType, Read(buf)),
                    Var(i, Int32Type, Int(0)),
                    Var(width, Int32Type, Int(1)),
                    Var(lo, Int32Type, Int(0)),
                    Var(mid, Int32Type, Int(0)),
                    Var(hi, Int32Type, Int(0)),
                    Var(ii, Int32Type, Int(0)),
                    Var(jj, Int32Type, Int(0)),
                    Var(k, Int32Type, Int(0)),
                    new BirIf { Branches = new[] {
                        new BirBranch { Cond = E(Bin(">", Read(n), Int(1))), Body = new IBirStatement[] {
                            copyIn,
                            sortPasses,
                            Set(i, Int(0)),
                            writeBack,
                        } },
                    } },
                },
                Result = E(ClrMemberResolution.RequestUnitSingleton()),
            };
        }

        static IBirExpression CloneLocal(IBirExpression value) =>
            (IBirExpression)((BirGraphValue)value).DeepClone();

        if (natural)
        {
            rewritten = Wrap(refs, arguments[0], view, 6, UnitType,
                receiver => SortBlock(receiver, null),
                receiver => { call.Args = new IBirExpression[] { receiver }; return call; });
        }
        else
        {
            rewritten = Wrap(refs, arguments[0], view, 6, UnitType, new[]{ arguments[1] },
                (receiver, reads) => SortBlock(receiver, reads[0]),
                (receiver, reads) => { call.Args = new IBirExpression[] { receiver, reads[0] }; return call; });
        }
        return true;
    }

    static bool ResolveComparatorCompare(ReferenceMetadataIndex refs, TypeNode element, TypeNode.Fqn comparatorType,
        out MethodInfo method, out TypeNode.Fqn owner)
    {
        method = null; owner = null;
        if (comparatorType != null)
        {
            var selected = refs.FindSelectedType(comparatorType);
            if (selected != null)
            {
                method = selected.GetMethods(BindingFlags.Public | BindingFlags.Instance)
                    .FirstOrDefault(m => m.Name == "compare" && m.GetParameters().Length == 2);
                if (method != null)
                {
                    var reference = ClrMemberReferences.MemberRefOf(refs, null, method, MemberRefNode.Kinds.Method,
                        method.DeclaringType, Array.Empty<TypeNode>());
                    owner = ClrMemberResolution.ExactDeclaringOwner(reference);
                    return true;
                }
            }
        }
        var sourceOwner = new TypeNode.Fqn("kotlin.Comparator", new[]{ element });
        if (refs.TryForeignStarMethod(sourceOwner, "compare", null, 0,
                new[]{ ObjectType, ObjectType }, out var declaring, out _, out _, out method))
        {
            owner = CloseDeclaring((TypeNode.Fqn)declaring, sourceOwner.Args);
            return true;
        }
        return false;
    }
}
