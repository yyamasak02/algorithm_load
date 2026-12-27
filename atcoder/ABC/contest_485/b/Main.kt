fun main() {
    val (N, M) = readln().split(" ").mapNotNull(String::toIntOrNull)
    val field = Array(N) { readln() }
    val transformed = Array(M) { j -> String(CharArray(N) { i -> field[i][j] }) }
    // println(field.joinToString("\n"))
    // println(transformed.joinToString("\n"))
    val row = field.indexOfFirst { r -> r.all { it == 'x' } }
    val col = transformed.indexOfFirst { r -> r.all { it == 'x' } }
    println(
        if (row != -1) {
            "Faucet %s".format(row + 1)
        } else {
            "Drain %s".format(col + 1)
        }
    )
}
