fun main() {
    val (a, b) = readln().split(" ").map { it.toInt() }
    val result = a * b
    println(if (a * b >= 0) "Yes" else "No")
}
