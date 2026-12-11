@file:Suppress("UNCHECKED_CAST")

package kotlin.collections

import Kolt.Runtime.CompilerServices.KotlinMapDefaultSlots
import Kolt.Runtime.CompilerServices.KotlinMutableMapSlots

private fun mutableMapSlots(source: Any): KotlinMutableMapSlots =
    source as? KotlinMutableMapSlots ?: throw UnsupportedOperationException("Read-only map")

public fun clrAuthoredMapSet(source: Any, key: Any?, value: Any?) {
    mutableMapSlots(source).koltMapPut(key, value)
}

public fun clrAuthoredMapAdd(source: Any, key: Any?, value: Any?) {
    val slots = mutableMapSlots(source)
    if ((source as KotlinMapDefaultSlots).koltMapContainsKey(key)) throw IllegalArgumentException("Duplicate map key")
    slots.koltMapPut(key, value)
}

public fun clrAuthoredMapRemove(source: Any, key: Any?): Boolean {
    val slots = mutableMapSlots(source)
    if (!(source as KotlinMapDefaultSlots).koltMapContainsKey(key)) return false
    slots.koltMapRemove(key)
    return true
}

public fun clrAuthoredMapClear(source: Any) { mutableMapSlots(source).koltMapClear() }

public fun clrAuthoredMapCheckMutable(source: Any) { mutableMapSlots(source) }

/** A native dictionary exposes read-only ICollection views, independently of Kotlin's mutable view contract. */
private class ClrAuthoredMapCollection<T>(private val source: Any) : AbstractCollection<T>() {
    override val size: Int get() = Kolt.Runtime.CompilerServices.projectedCollectionCountErased(source)
    override fun contains(element: T): Boolean = clrCollStorageContains(source as Collection<Any?>, element)
    override fun iterator(): Iterator<T> = ClrAuthoredMapCollectionIterator(source)
}

private class ClrAuthoredMapCollectionIterator<T>(source: Any) : Iterator<T> {
    private val iterator = clrProjectedIterator<T>(source)
    override fun hasNext(): Boolean = try { iterator.hasNext() }
        catch (error: ConcurrentModificationException) { throw IllegalStateException(error.message, error) }
    override fun next(): T = try { iterator.next() }
        catch (error: ConcurrentModificationException) { throw IllegalStateException(error.message, error) }
}

/** Only native dictionary boundaries use this checked, live view; Kotlin getters return their original view. */
public fun <T> clrAuthoredMapCollection(source: Any): Any = ClrAuthoredMapCollection<T>(source)

@kotlin.clr.ClrTypeAlias("System.Collections.Generic.KeyValuePair")
internal class ClrAuthoredMapPair<K, V>(key: K, value: V)

private class ClrAuthoredMapIterator<K, V>(source: Any) : Iterator<ClrAuthoredMapPair<K, V>> {
    private val iterator = clrProjectedIterator<Map.Entry<*, *>>(source)
    override fun hasNext(): Boolean = try { iterator.hasNext() }
        catch (error: ConcurrentModificationException) { throw IllegalStateException(error.message, error) }
    override fun next(): ClrAuthoredMapPair<K, V> = try {
        val entry = iterator.next()
        ClrAuthoredMapPair(entry.key as K, entry.value as V)
    } catch (error: ConcurrentModificationException) { throw IllegalStateException(error.message, error) }
}

/** Source entries remain Kotlin entries; native enumeration materializes the CLR's value pair at that boundary. */
public fun <K, V> clrAuthoredMapIterator(source: Any): Any = ClrAuthoredMapIterator<K, V>(source)
