fun combine(move a: Int, borrow b: Int): Int {
    owned val t = a + b
    borrow var u = t
    return u
}

fun main() {
    println(combine(20, 22))
}
