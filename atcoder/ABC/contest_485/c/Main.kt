import java.util.stream.IntStream

fun runLengthEncode(array: List<Int>): List<Pair<Int, Int>> =
    array.fold(mutableListOf<Pair<Int, Int>>()) { acc, x ->
        acc.apply {
            val count = if (lastOrNull()?.first == x) removeAt(lastIndex).second else 0
            add(x to count + 1)
        }
    }

fun main() {
    val N = readln().toInt()
    val array = readln().split(" ").map(String::toInt)
    val encoded = runLengthEncode(array)
    val result = encoded.flatMapIndexed { index, (_, second) ->
        (1 until second + 1).map {
            when (index) {
                encoded.lastIndex -> it
                0 -> second - it + 1
                else -> minOf(it, second - it + 1)
            }
        }
    }
    println(result.joinToString(" "))
}
