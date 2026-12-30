fun sumSquares(n: Int): Int {
    val values = IntArray(n)
    var i = 0
    var total = 0
    while (i < values.size) {
        values[i] = i * i
        total = total + values[i]
        i = i + 1
    }
    return total
}
