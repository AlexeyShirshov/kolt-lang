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

@Owned
fun consumeLeaf(@Consume r: Resource): Resource = r

fun ownIt(@Owned r: Resource): Int {
    val id = r.id
    consumeLeaf(r)
    return id
}

fun borrowIt(@Borrowed r: Resource): Int = r.id

fun plain(r: Resource): Int = r.id

@Owned
fun makeResource(id: Int): Resource = Resource(id)



fun caseOwnerReassignWhileBorrowed() {
    @Owned var r = makeResource(1)
    @Borrowed val b = r
    r = makeResource(2)
    println(b.id)
    consumeLeaf(r)
}
