using Kolt.Bir;
using Kolt.Bir.Lowering;
using Kolt.Cir;

static partial class ExactMutableViewDispatch
{
    // One guard/evaluation plan. The receiver is captured
    // before eligibility and the native test. The owning renderer can then
    // capture ordinary arguments once before the selected branch reads them.
    static T RenderView<T>(ViewRenderer<T> render, ReferenceMetadataIndex refs, T receiver, TypeNode.Fqn view, int? family, TypeNode result,
        Func<T, T> direct, Func<T, T> fallback, TypeNode authoredSlot)
    {
        var name = CallEvalLowering.FreshBindingId();
        T Local() => render.Local(name);
        T Is(TypeNode type) => render.Is(type, Local());
        var native = Is(view);
        if (family == 4)
        {
            var collection = refs.CoreType("System.Collections.Generic.ICollection`1")
                ?? throw new InvalidOperationException("The target framework has no mutable collection contract");
            native = render.Binary("&&", Is(ReferenceMetadataIndex.ClrDefinitionType(collection) with { Args = view.Args }),
                render.Binary("||", native, Is(refs.CompilerRuntimePhysicalDeclaration(KotlinCollectionIdentitySynthesis.MutableSetIdentity))));
        }
        if (authoredSlot != null) native = render.Binary("&&", render.Not(Is(authoredSlot)), native);
        var condition = family is int interfaceFamily ? render.Binary("&&", render.NonNull(Local()),
            render.Binary("&&", render.Eligible(Local(), view, interfaceFamily), native)) : native;
        condition = render.CaptureCondition(condition);
        var isVoid = result is TypeNode.Fqn { Name: "kotlin.Unit" or "void" or "System.Void" };
        return render.Finish(name, receiver, condition, result, isVoid, direct(Local()), fallback(Local()));
    }

    abstract class ViewRenderer<T>
    {
        internal abstract T Local(string name);
        internal abstract T Is(TypeNode type, T value);
        internal abstract T Binary(string op, T left, T right);
        internal abstract T Not(T value);
        internal abstract T NonNull(T value);
        internal abstract T Eligible(T receiver, TypeNode.Fqn view, int family);
        internal virtual T CaptureCondition(T condition) => condition;
        internal abstract T Finish(string name, T receiver, T condition, TypeNode result, bool isVoid, T direct, T fallback);
    }


    internal static BirValueBlock Wrap(ReferenceMetadataIndex refs, IBirExpression receiver, TypeNode.Fqn view, int family, TypeNode resultType,
        Func<BirLocal, IBirExpression> direct, Func<BirLocal, IBirExpression> fallback, TypeNode authoredSlot = null)
        => (BirValueBlock)RenderView(new SourceViewRenderer(), refs, receiver, view, family, resultType,
            value => direct((BirLocal)value), value => fallback((BirLocal)value), authoredSlot);

    // Both dispatch branches use the same actual argument initializers. Cache
    // the already-evaluated guard before capturing these ordinary value-ABI
    // slots; moving them before the guard would change failure/evaluation
    // order. When the caller supplies the closed native parameter types
    // (argumentTypes), each slot is captured at that concrete type instead
    // of the boxed Any slot: the direct branch consumes the typed slot and
    // only the fallback conversion boxes, so the hot direct arm allocates
    // nothing for value-typed operands. Without a supplied type the slot
    // stays the historical boxed Any capture.
    static bool IsAnySlotType(TypeNode type) => type switch {
        TypeNode.Fqn { Name: "System.Object" or "object" or "kotlin.Any" } => true,
        TypeNode.Nullable nullable => IsAnySlotType(nullable.Of),
        TypeNode.Oblivious oblivious => IsAnySlotType(oblivious.Of),
        _ => false,
    };

    // A closed generic instantiation as a capture slot type would force a
    // checked castclass at capture time. Kotlin unchecked/erased operand
    // identity does not guarantee that cast (a value viewed through an
    // unchecked cast to Box<String> may physically be Box<Long>), so such
    // operands keep the historical boxed capture; the typed slot remains
    // for non-generic (primitive/value/reference) parameter types.
    static bool IsGenericInstantiation(TypeNode type) => type switch {
        TypeNode.Fqn { Args: { Length: > 0 } } => true,
        TypeNode.Nullable nullable => IsGenericInstantiation(nullable.Of),
        TypeNode.Oblivious oblivious => IsGenericInstantiation(oblivious.Of),
        _ => false,
    };

    // A typed capture slot must evaluate its operand at the slot type, not
    // through a pre-boxing cast to the erased Any slot (which would box and
    // immediately unbox). When the operand is such an Any cast around an
    // expression already typed at a concrete type, capture the inner
    // expression instead: same single evaluation, no intermediate box, and
    // the fallback conversion re-boxes from the typed slot on its cold
    // path. Any other shape keeps the expression verbatim.
    static IBirExpression TypedSlotInit(IBirExpression value, TypeNode slotType)
    {
        if (slotType == null || IsAnySlotType(slotType)) return value;
        var current = value;
        while (current is BirCast cast && IsAnySlotType(cast.Type.OrDefault()))
        {
            var inner = cast.E.OrDefault();
            if (inner == null) return value;
            if (inner is BirLocal local && !IsAnySlotType(local.Sty.OrDefault())) return inner;
            if (inner is BirCast) { current = inner; continue; }
            var innerType = BirNodeType.Of(inner as BirGraphNode);
            return innerType != null && !IsAnySlotType(innerType) ? inner : value;
        }
        return value;
    }

    internal static BirValueBlock Wrap(ReferenceMetadataIndex refs, IBirExpression receiver, TypeNode.Fqn view, int? family, TypeNode resultType,
        IReadOnlyList<IBirExpression> arguments,
        Func<BirLocal, IReadOnlyList<IBirExpression>, IBirExpression> direct,
        Func<BirLocal, IReadOnlyList<IBirExpression>, IBirExpression> fallback, TypeNode authoredSlot = null,
        IReadOnlyList<TypeNode> argumentTypes = null)
    {
        var renderer = new SourceViewRenderer(arguments, argumentTypes);
        return (BirValueBlock)RenderView(renderer, refs, receiver, view, family, resultType,
            value => direct((BirLocal)value, renderer.ArgumentReads()),
            value => fallback((BirLocal)value, renderer.ArgumentReads()), authoredSlot);
    }

    sealed class SourceViewRenderer : ViewRenderer<IBirExpression>
    {
        readonly IReadOnlyList<IBirExpression> _arguments;
        readonly IReadOnlyList<TypeNode> _argumentTypes;
        readonly List<IBirStatement> _postGuard = new();
        string[] _argumentNames;
        internal SourceViewRenderer(IReadOnlyList<IBirExpression> arguments = null, IReadOnlyList<TypeNode> argumentTypes = null)
        {
            _arguments = arguments;
            // A mismatched type list can never be trusted positionally.
            _argumentTypes = argumentTypes != null && arguments != null && argumentTypes.Count == arguments.Count
                ? argumentTypes : null;
        }
        internal IReadOnlyList<IBirExpression> ArgumentReads()
            => _argumentNames.Select(name => (IBirExpression)new BirLocal { Name = name }).ToArray();
        static OptionalField<IBirExpression> E(IBirExpression value) => OptionalField<IBirExpression>.Of(value);
        static TypeNode Copy(TypeNode type) => BirGraphValue.CopyType(type);
        internal override IBirExpression Local(string name) => new BirLocal { Name = name };
        internal override IBirExpression Is(TypeNode type, IBirExpression value) => new BirIsInstance { Type = Copy(type), E = E(value) };
        internal override IBirExpression Binary(string op, IBirExpression left, IBirExpression right)
            // This owner runs after source short-circuit lowering. Its guard
            // therefore authors the explicit conditional directly, like the
            // retained DOM renderer, instead of leaving &&/|| for ilemit.
            => new BirConditional { Type = Copy(Bool), Cond = E(left),
                Then = E(op == "&&" ? right : new BirConstant { Type = Copy(Bool), Value = new BirLiteral.BooleanLiteral(true) }),
                Else = E(op == "||" ? right : new BirConstant { Type = Copy(Bool), Value = new BirLiteral.BooleanLiteral(false) }),
            };
        internal override IBirExpression Not(IBirExpression value) => new BirUnaryOperation { Op = "!", E = E(value) };
        internal override IBirExpression NonNull(IBirExpression value) => new BirBinaryOperation { Op = "!=", Lhs = E(value),
            Rhs = E(new BirConstant { Type = new TypeNode.Nullable(Copy(Any)), Value = new BirLiteral.NullLiteral() }) };
        internal override IBirExpression Eligible(IBirExpression receiver, TypeNode.Fqn view, int family)
            => LocalRuntimeStaticCalls.KotlinCall("Kolt.Runtime.CompilerServices.ExactMutableViewCacheKt",
                "canUseExactMutableView", new TypeNode.Fn(false, Bool, [Any, Any, KotlinInt]),
                new TypeNode.Fqn("System.Boolean"), [Object, Object, new TypeNode.Fqn("System.Int32")],
                receiver, new BirClassReference { Type = Copy(view) },
                new BirConstant { Type = KotlinInt, Value = new BirLiteral.IntegerLiteral(family) });
        static readonly TypeNode KotlinInt = new TypeNode.Fqn("kotlin.Int");
        static readonly TypeNode Object = new TypeNode.Fqn("System.Object");
        internal override IBirExpression CaptureCondition(IBirExpression condition)
        {
            if (_arguments == null) return condition;
            var guard = CallEvalLowering.FreshBindingId();
            _postGuard.Add(new BirVariable { Name = guard, Type = Copy(Bool), Init = E(condition) });
            _argumentNames = new string[_arguments.Count];
            for (var index = 0; index < _arguments.Count; index++)
            {
                var name = _argumentNames[index] = CallEvalLowering.FreshBindingId();
                // The reflection ABI already owns this boxed object slot; no
                // foreign declaration TV is interpreted as a caller variable.
                // When the caller supplied the closed native parameter type
                // for this slot, capture at exactly that type: the direct
                // branch reads the typed slot with no operand boxing, and
                // the fallback branch's own conversion to the reflection ABI
                // boxes from the typed slot on that cold path only. The type
                // is never guessed from the argument node; without a supplied
                // type the historical boxed slot is kept verbatim. Byref
                // slots have no capture-local form and keep the boxed slot.
                var slotType = _argumentTypes?[index] is { } supplied && supplied is not TypeNode.ByRef
                    && !IsGenericInstantiation(supplied)
                    ? Copy(supplied) : new TypeNode.Nullable(Copy(Any));
                _postGuard.Add(new BirVariable { Name = name, Type = slotType,
                    Init = E(TypedSlotInit(_arguments[index], slotType)) });
            }
            return new BirLocal { Name = guard };
        }
        internal override IBirExpression Finish(string name, IBirExpression receiver, IBirExpression condition,
            TypeNode result, bool isVoid, IBirExpression direct, IBirExpression fallback)
        {
            // A nested registered declaration remains the same occurrence; it
            // moves into this sole initializer rather than being cloned.
            var statements = new List<IBirStatement> { new BirVariable { Name = name, Type = Copy(Any), Init = E(receiver) } };
            statements.AddRange(_postGuard);
            IBirExpression expression;
            if (isVoid)
            {
                statements.Add(new BirIf { Branches = new[] {
                    new BirBranch { Cond = E(condition), Body = new IBirStatement[] { new BirExpressionStatement { Expr = E(direct) } } },
                    new BirBranch { Else = true, Body = new IBirStatement[] { new BirExpressionStatement { Expr = E(fallback) } } },
                } });
                expression = ClrMemberResolution.RequestUnitSingleton();
            }
            else expression = new BirConditional { Type = Copy(result), Cond = E(condition),
                Then = E(new BirCast { Type = Copy(result), E = E(direct) }), Else = E(fallback) };
            return new BirValueBlock { Stmts = statements.ToArray(), Result = E(expression) };
        }
    }
}
