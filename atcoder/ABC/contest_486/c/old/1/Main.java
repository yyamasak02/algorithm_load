import java.util.*;
import java.util.stream.IntStream;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        var N = sc.nextInt();
        var K = sc.nextInt();
        var S = sc.next();
        var result = IntStream.range(0, N)
            .filter(i -> (Objects.equals((String.valueOf(S.charAt(i))), "o") &&
                (i < K || !Objects.equals(String.valueOf(S.charAt(i - K)), "o"))))
            .count();
        System.out.println(result);
        // S[j] == "o" and (j < K or S[j - K] != "o"
    }
}
