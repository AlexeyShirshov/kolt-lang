using System;
using System.Linq;
using System.Reflection;
using Kolt.Bir;
using Kolt.Bir.Lowering;
using Kolt.Cir;

// Exact-view stable sort dispatch (issue-46 Step 9, route B).
// A sortWith/sort call whose receiver is proved exact at runtime (family-7
// guard: exact BCL List<T> runtime storage only, so custom/delegating
// MutableList receivers keep the incumbent iterator path) sorts a private
// copy with a stable
// bottom-up merge over private buffers, reading elements through the direct
// IList<T> getter and writing back through the direct setter only after the
// sort completes (the Step 13 primitive natural arm instead ping-pongs
// between the list's own storage and one sized scratch, below). Comparator
// failures therefore leave the receiver untouched (zero writes), matching
// the incumbent copy-first contract. Every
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
        // The exact natural arms compare with BCL CompareTo (typed
        // CompareTo(T), or erased IComparable.CompareTo on the object arm).
        // BCL floating-point ordering is not Kotlin's total order: NaN sorts
        // below every value and -0.0 equals 0.0, where Kotlin places NaN
        // greatest (payload-stable) and -0.0 below 0.0. A natural sort of a
        // Float/Double element therefore keeps the incumbent iterator path,
        // which applies the Kotlin total order. sortWith is unaffected: its
        // user comparator owns the ordering on either arm.
        if (natural && IsFloatingPointElement(view.Args[0])) return false;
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

        // Step 12: typed buffers + typed compare for the NATURAL arm on
        // primitive element witnesses (the CompareToBclTarget family). The
        // copy-in object cast is the 48,000,000B/rep Long boxing pool; typed
        // sized buffers remove it and the primitive BCL CompareTo(T) consumes
        // typed operands with no per-compare boxing (probe witnesses: long[]
        // buffers, ldelem.i8/stelem.i8, constrained CompareTo(Int64)).
        // sortWith keeps the object-buffer mechanism exactly: the only
        // comparator slot the ABI exposes statically is the erased
        // compare(object,object), so a typed-buffer sortWith would box both
        // operands per compare (probe witness 163MB @200k vs 8MB object path)
        // and an unguarded Comparator<T> cast breaks reverseOrder /
        // contravariant comparators. Non-primitive or maybe-value witnesses
        // decline to the same object-buffer incumbent on both arms.
        var typedBuffers = false;
        TypeNode.Fqn typedElem = null;
        if (natural && TryPrimitiveCompareTarget(view.Args[0], out var primitiveName))
        {
            // Parameter types must come from the same metadata load context as
            // the core type (typeof(long) here would mismatch the MLC types).
            var core = refs.CoreType(primitiveName);
            if (core != null && core.GetMethod("CompareTo", BindingFlags.Public | BindingFlags.Instance | BindingFlags.DeclaredOnly,
                    null, new[]{ core }, null) != null)
            {
                typedBuffers = true;
                typedElem = new TypeNode.Fqn(primitiveName);
            }
        }
        var bufferElem = typedBuffers ? (TypeNode)typedElem : ObjectType;
        // Step 13: the typed natural arm (primitive witness only — the BCL
        // primitive CompareTo(T) runs no user code, so no comparator-time
        // mutation of the receiver is possible on this arm) eliminates one
        // sized buffer: the list's own storage takes one ping-pong role and
        // a single sized scratch the other. Merge passes alternate
        // list->scratch and scratch->list by a generic role toggle (never by
        // size or pass count hardcoded); the result lands in the list on odd
        // pass counts and in scratch on even ones, with a conditional
        // alloc-free copy-back (per-step live-count check, s9) only in the
        // latter case. Copy-in is eliminated: pass 1 reads the list direct.
        // Every other arm keeps the Step 9/11/12 two-buffer mechanism.
        var singleBuffer = typedBuffers;

        IBirExpression Compare(IBirExpression comparatorRead, IBirExpression left, IBirExpression right)
        {
            if (natural)
            {
                if (typedBuffers)
                    // BirNativeInstance primitive CompareTo(T), exactly the
                    // MemberCallSubstitution primitive-substitution shape
                    // (Calls.Source:370-375): a BirCallInstance on the struct
                    // receiver is rejected by ilemit as unverifiable (no
                    // address/unbox/constrained on this emit path).
                    return new BirNativeInstance {
                        Type = BirGraphValue.CopyType(typedElem), Method = "CompareTo",
                        ArgTypes = new TypeNode[] { BirGraphValue.CopyType(typedElem) },
                        Ret = BirGraphValue.CopyType(Int32Type),
                        Recv = OptionalField<IBirExpression>.Of(left),
                        Args = new IBirExpression[] { right },
                    };
                return ClrMemberResolution.CompilerCoreInstanceCall(refs, new TypeNode.Fqn("System.IComparable"),
                    "CompareTo", left, new[]{ refs.CoreType("System.Object") }, new[]{ right });
            }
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
                new() { Array = E(Read(array)), Index = E(index), Elem = BirGraphValue.CopyType(bufferElem) };
            BirArraySet ArrSet(string array, IBirExpression index, IBirExpression value) =>
                new() { Array = E(Read(array)), Index = E(index), Elem = BirGraphValue.CopyType(bufferElem), Value = E(value) };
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
            var role = CallEvalLowering.FreshBindingId();
            var arrayType = new TypeNode.Array(BirGraphValue.CopyType(bufferElem));

            IBirStatement[] MergeRun(bool srcIsList)
            {
                // srcIsList is the Step 13 list-as-buffer role: elements are
                // read direct from the receiver and merge output goes to the
                // single sized scratch. Otherwise (every non-typed arm, and
                // alternate Step 13 passes) source is the scratch/buf array.
                IBirExpression Left() => srcIsList ? GetItem(Read(ii))
                    : ArrGet(singleBuffer ? scr : buf, Read(ii));
                IBirExpression Right() => srcIsList ? GetItem(Read(jj))
                    : ArrGet(singleBuffer ? scr : buf, Read(jj));
                IBirStatement DstSet(IBirExpression index, IBirExpression value) =>
                    Expr(srcIsList || !singleBuffer
                        ? (IBirExpression)ArrSet(scr, index, value)
                        : SetItem(index, value));
                IBirExpression Cmp() => comparatorRead == null
                    ? Compare(null, Left(), Right())
                    : Compare(CloneLocal(comparatorRead), Left(), Right());
                var takeLeft = new BirIf { Branches = new[] {
                    new BirBranch { Cond = E(Bin("<=", Cmp(), Int(0))),
                        Body = new IBirStatement[] { DstSet(Read(k), Left()), Set(ii, Bin("+", Read(ii), Int(1))) } },
                    new BirBranch { Else = true, Body = new IBirStatement[] { DstSet(Read(k), Right()), Set(jj, Bin("+", Read(jj), Int(1))) } },
                } };
                var bothLive = new BirIf { Branches = new[] {
                    new BirBranch { Cond = E(Bin("<", Read(jj), Read(hi))), Body = new IBirStatement[] { takeLeft } },
                    new BirBranch { Else = true, Body = new IBirStatement[] { DstSet(Read(k), Left()), Set(ii, Bin("+", Read(ii), Int(1))) } },
                } };
                var bodyInner = new IBirStatement[] {
                    new BirIf { Branches = new[] {
                        new BirBranch { Cond = E(Bin("<", Read(ii), Read(mid))), Body = new IBirStatement[] { bothLive } },
                        new BirBranch { Else = true, Body = new IBirStatement[] { DstSet(Read(k), Right()), Set(jj, Bin("+", Read(jj), Int(1))) } },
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

            BirWhile MergePass(bool srcIsList) => new BirWhile {
                Cond = E(Bin("<", Read(lo), Read(n))),
                Body = new IBirStatement[] {
                    MinIndex(mid, Bin("+", Read(lo), Read(width))),
                    MinIndex(hi, Bin("+", Read(mid), Read(width))),
                    Set(ii, Read(lo)),
                    Set(jj, Read(mid)),
                    Set(k, Read(lo)),
                }.Concat(MergeRun(srcIsList)).Concat(new IBirStatement[] {
                    Set(lo, Read(hi)),
                }).ToArray(),
            };
            // Step 13 single-buffer passes: role==1 reads the list into
            // scratch, role==0 reads scratch into the list; the toggle after
            // each pass makes the final location parity-generic. Two-buffer
            // arms keep the buf/scr swap verbatim.
            var sortPasses = singleBuffer ? new BirWhile {
                Cond = E(Bin("<", Read(width), Read(n))),
                Body = new IBirStatement[] {
                    Set(lo, Int(0)),
                    new BirIf { Branches = new[] {
                        new BirBranch { Cond = E(Bin(">=", Read(role), Int(1))), Body = new IBirStatement[] { MergePass(true) } },
                        new BirBranch { Else = true, Body = new IBirStatement[] { MergePass(false) } },
                    } },
                    Set(role, Bin("-", Int(1), Read(role))),
                    Set(width, Bin("+", Read(width), Read(width))),
                },
            } : new BirWhile {
                Cond = E(Bin("<", Read(width), Read(n))),
                Body = new IBirStatement[] {
                    Set(lo, Int(0)),
                    MergePass(false),
                    Set(tmp, Read(buf)),
                    Set(buf, Read(scr)),
                    Set(scr, Read(tmp)),
                    Set(width, Bin("+", Read(width), Read(width))),
                },
            };
            var copyIn = new BirWhile {
                Cond = E(Bin("<", Read(i), Read(n))),
                Body = new IBirStatement[] {
                    Expr(ArrSet(buf, Read(i), typedBuffers ? GetItem(Read(i)) : new BirCast { Type = ObjectType, E = E(GetItem(Read(i))) })),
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
            // Step 13 conditional copy-back (result in scratch iff the role
            // toggle reads 0 after the last pass): same per-step live-count
            // check and throw as writeBack (s9), alloc-free element copies.
            var copyBack = new BirWhile {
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
                    Expr(SetItem(Read(i), ArrGet(scr, Read(i)))),
                    Set(i, Bin("+", Read(i), Int(1))),
                },
            };
            var header = new IBirStatement[] { Var(n, Int32Type, GetCount()) }
                .Concat(singleBuffer
                    ? new IBirStatement[] {
                        Var(scr, arrayType, new BirNewArraySized { Elem = BirGraphValue.CopyType(bufferElem), Size = E(Read(n)) }),
                        Var(role, Int32Type, Int(1)),
                    }
                    : new IBirStatement[] {
                        Var(buf, arrayType, new BirNewArraySized { Elem = BirGraphValue.CopyType(bufferElem), Size = E(Read(n)) }),
                        Var(scr, arrayType, new BirNewArraySized { Elem = BirGraphValue.CopyType(bufferElem), Size = E(Read(n)) }),
                        Var(tmp, arrayType, Read(buf)),
                    })
                .Concat(new IBirStatement[] {
                    Var(i, Int32Type, Int(0)),
                    Var(width, Int32Type, Int(1)),
                    Var(lo, Int32Type, Int(0)),
                    Var(mid, Int32Type, Int(0)),
                    Var(hi, Int32Type, Int(0)),
                    Var(ii, Int32Type, Int(0)),
                    Var(jj, Int32Type, Int(0)),
                    Var(k, Int32Type, Int(0)),
                })
                .ToArray();
            var guardedBody = singleBuffer
                ? new IBirStatement[] {
                    sortPasses,
                    Set(i, Int(0)),
                    new BirIf { Branches = new[] {
                        new BirBranch { Cond = E(Bin("<", Read(role), Int(1))), Body = new IBirStatement[] { copyBack } },
                    } },
                }
                : new IBirStatement[] {
                    copyIn,
                    sortPasses,
                    Set(i, Int(0)),
                    writeBack,
                };
            return new BirValueBlock {
                Stmts = header.Concat(new IBirStatement[] {
                    new BirIf { Branches = new[] {
                        new BirBranch { Cond = E(Bin(">", Read(n), Int(1))), Body = guardedBody },
                    } },
                }).ToArray(),
                Result = E(ClrMemberResolution.RequestUnitSingleton()),
            };
        }

        static IBirExpression CloneLocal(IBirExpression value) =>
            (IBirExpression)((BirGraphValue)value).DeepClone();

        if (natural)
        {
            rewritten = Wrap(refs, arguments[0], view, 7, UnitType,
                receiver => SortBlock(receiver, null),
                receiver => { call.Args = new IBirExpression[] { receiver }; return call; });
        }
        else
        {
            rewritten = Wrap(refs, arguments[0], view, 7, UnitType, new[]{ arguments[1] },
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

    static bool IsFloatingPointElement(TypeNode elem) => elem switch {
        TypeNode.Nullable nullable => IsFloatingPointElement(nullable.Of),
        TypeNode.Oblivious oblivious => IsFloatingPointElement(oblivious.Of),
        TypeNode.Fqn fqn => fqn.Name is "kotlin.Float" or "System.Single" or "float"
            or "kotlin.Double" or "System.Double" or "double",
        _ => false,
    };

    // The BCL primitive compare targets (same family as
    // MemberCallSubstitution.CompareToBclTarget): a non-nullable primitive
    // element witness maps to its physical System.* compare owner. Any other
    // witness (nullable/maybe-value, type variable, projection, reference
    // element) declines to the incumbent object-buffer path.
    static bool TryPrimitiveCompareTarget(TypeNode elem, out string primitive)
    {
        primitive = null;
        if (elem is not TypeNode.Fqn fqn) return false;
        switch (fqn.Name)
        {
            case "kotlin.Int" or "System.Int32" or "int": primitive = "System.Int32"; return true;
            case "kotlin.Long" or "System.Int64" or "long": primitive = "System.Int64"; return true;
            case "kotlin.Byte" or "System.SByte" or "sbyte": primitive = "System.SByte"; return true;
            case "kotlin.Short" or "System.Int16" or "short": primitive = "System.Int16"; return true;
            case "kotlin.Float" or "System.Single" or "float": primitive = "System.Single"; return true;
            case "kotlin.Double" or "System.Double" or "double": primitive = "System.Double"; return true;
            case "kotlin.Char" or "System.Char" or "char": primitive = "System.Char"; return true;
            case "kotlin.Boolean" or "System.Boolean" or "bool": primitive = "System.Boolean"; return true;
            default: return false;
        }
    }

}
