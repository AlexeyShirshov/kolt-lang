package kolt.spike

import kotlin.annotation.AnnotationRetention
import kotlin.annotation.AnnotationTarget

@Target(AnnotationTarget.VALUE_PARAMETER, AnnotationTarget.LOCAL_VARIABLE, AnnotationTarget.FUNCTION)
@Retention(AnnotationRetention.BINARY)
annotation class Owned

@Target(AnnotationTarget.VALUE_PARAMETER, AnnotationTarget.LOCAL_VARIABLE)
@Retention(AnnotationRetention.BINARY)
annotation class Borrowed

@Target(AnnotationTarget.VALUE_PARAMETER)
@Retention(AnnotationRetention.BINARY)
annotation class Consume

class Resource(val id: Int) {
    fun label(): String = "res-$id"
}

// Leaf sink: a @Consume parameter discharged by transferring the value out of an @Owned
// function. The caller that passes a tracked reference to a @Consume parameter consumes it.
@Owned
fun consumeLeaf(@Consume r: Resource): Resource = r

// Takes ownership of the parameter and discharges it through the leaf sink.
fun ownAndConsume(@Owned r: Resource): Int {
    val id = r.id
    consumeLeaf(r)
    return id
}

// Borrows the parameter for the duration of the call only.
fun borrowRead(@Borrowed r: Resource): Int = r.id

// Ownership is discharged on both branches of the conditional.
fun consumeConditionally(@Owned r: Resource, flag: Boolean): Int {
    val id = r.id
    if (flag) {
        consumeLeaf(r)
    } else {
        consumeLeaf(r)
    }
    return id
}

// An @Owned-annotated function may return a tracked reference: ownership transfers to the caller.
@Owned
fun acquire(@Owned r: Resource): Resource = r

// Ownership is discharged on both branches (move on one, consume on the other); no access after the join.
fun consumeBothWays(@Owned r: Resource, flag: Boolean): Int {
    val id = r.id
    if (flag) {
        ownAndConsume(r)
    } else {
        consumeLeaf(r)
    }
    return id
}

// A borrow may be read and then the owner consumed after the borrow's last use.
fun borrowThenConsume(@Owned r: Resource): Int {
    @Borrowed val b = r
    val id = b.id
    val borrowedId = borrowRead(b)
    consumeLeaf(r)
    return id + borrowedId
}

@Owned
fun makeResource(id: Int): Resource = Resource(id)

fun main() {
    var total = 0

    // Acquisition, a method-call borrow, and a @Borrowed-parameter borrow.
    @Owned var a = makeResource(1)
    val label = a.label()
    val borrowedId = borrowRead(a)
    total += borrowedId

    // Move into an @Owned parameter that consumes it.
    val ownedId = ownAndConsume(a)
    total += ownedId

    // Re-acquisition: assignment to a terminal-state @Owned variable starts a new obligation.
    a = makeResource(10)
    total += borrowRead(a)

    // Transfer out of an @Owned function into a caller-owned local.
    @Owned val d = acquire(makeResource(20))
    total += borrowRead(d)

    // Conditional consumption discharged on both branches.
    val conditionalId = consumeConditionally(d, true)
    total += conditionalId

    // Both-branches discharge and borrow-then-consume, exercised without affecting the printed total.
    consumeBothWays(makeResource(77), true)
    borrowThenConsume(makeResource(88))

    // Final consumption of the re-acquired variable through the @Consume leaf, plus
    // the final consumption of f the same way.
    consumeLeaf(a)
    @Owned val f = makeResource(100)
    consumeLeaf(f)

    println("ownership-spike total=$total label=$label")
}
