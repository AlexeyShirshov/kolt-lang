using Kolt.Bir;
using Kolt.Bir.Lowering;
using Kolt.Cir;

static partial class ExactMutableViewDispatch
{
    // Step 10: when the caller supplies closed native parameter types, the
    // post-guard capture slots use those concrete types (direct arm reads
    // them unboxed; only the fallback conversion boxes). A slot without a
    // supplied type — or with a mismatched type list — keeps the historical
    // boxed Any capture. Guard-before-arguments order is unchanged.
    internal static void SelfTestTypedCaptureSource()
    {
        static void Require(bool value, string message)
        { if (!value) throw new InvalidOperationException("Exact view typed capture: " + message); }
        using var refs = ReferenceMetadataIndex.Build([typeof(object).Assembly.Location], runtimeStdlibBuild: true);
        var text = new TypeNode.Fqn("kotlin.String");
        var view = new TypeNode.Fqn("System.Collections.Generic.IList`1", new[] { text });
        var int32 = new TypeNode.Fqn("System.Int32");
        var receiver = new BirCallStatic { Owner = new TypeNode.Fqn("probe.Calls"), Method = "receiver", Ret = Any,
            Sig = Array.Empty<TypeNode>(), Args = Array.Empty<IBirExpression>() };
        var first = new BirConstant { Type = int32, Value = new BirLiteral.IntegerLiteral(7) };
        var second = new BirConstant { Type = text, Value = new BirLiteral.TextLiteral("value") };
        BirCallStatic Branch(string name, BirLocal recv, IReadOnlyList<IBirExpression> args) => new() {
            Owner = new TypeNode.Fqn("probe.Calls"), Method = name, Ret = text,
            Args = new[] { (IBirExpression)recv }.Concat(args).ToArray(),
        };
        var block = Wrap(refs, receiver, view, 6, text, new IBirExpression[] { first, second },
            (recv, args) => Branch("direct", recv, args), (recv, args) => Branch("fallback", recv, args),
            argumentTypes: new TypeNode[] { int32, null });
        var statements = block.Stmts.Value;
        Require(statements.Length == 4
            && statements[1] is BirVariable { Type.HasValue: true, Init.Value: BirConditional } guard
            && guard.Type.Value == Bool
            && statements[2] is BirVariable argument0 && ReferenceEquals(argument0.Init.Value, first)
            && argument0.Type.Value == int32
            && statements[3] is BirVariable argument1 && ReferenceEquals(argument1.Init.Value, second)
            && argument1.Type.Value is TypeNode.Nullable { Of: TypeNode.Fqn { Name: "kotlin.Any" } },
            "supplied concrete type not used for its capture slot / unspecified slot not boxed");
        var argumentNames = statements.Skip(2).Take(2).Cast<BirVariable>().Select(v => v.Name.Value).ToArray();
        var conditional = (BirConditional)block.Result.Value;
        var direct = (BirCallStatic)((BirCast)conditional.Then.Value).E.Value;
        var fallback = (BirCallStatic)conditional.Else.Value;
        foreach (var call in new[] { direct, fallback })
            Require(call.Args.Value.Skip(1).Cast<BirLocal>().Select(value => value.Name.Value).SequenceEqual(argumentNames),
                "branches did not read the same ordered typed capture slots");
        // A mismatched type list is never trusted positionally: boxed slots.
        var mismatched = Wrap(refs, receiver, view, 6, text, new IBirExpression[] { first, second },
            (recv, args) => Branch("direct", recv, args), (recv, args) => Branch("fallback", recv, args),
            argumentTypes: new TypeNode[] { int32 });
        Require(mismatched.Stmts.Value[2] is BirVariable typed && typed.Type.Value is TypeNode.Nullable,
            "mismatched argument type list was trusted positionally");
        // A pre-boxing Any cast around a concretely typed operand is not
        // captured through: the typed slot evaluates the inner expression.
        var innerLocal = new BirLocal { Name = "operand", Sty = int32 };
        var boxed = new BirCast { Type = new TypeNode.Fqn("System.Object"),
            E = OptionalField<IBirExpression>.Of(innerLocal) };
        var unwrapped = Wrap(refs, receiver, view, 6, text, new IBirExpression[] { boxed, second },
            (recv, args) => Branch("direct", recv, args), (recv, args) => Branch("fallback", recv, args),
            argumentTypes: new TypeNode[] { int32, text });
        Require(unwrapped.Stmts.Value[2] is BirVariable slot && ReferenceEquals(slot.Init.Value, innerLocal),
            "typed capture boxed through the erased Any cast instead of the inner operand");
        Console.WriteLine("[exact view typed capture] self-test OK (concrete supplied slot, boxed unspecified slot, mismatched list declined, guard-first order)");
    }
}
