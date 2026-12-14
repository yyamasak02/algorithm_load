import java.util.*;
import java.util.stream.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        var N = sc.nextInt();
        var M = sc.nextInt();
        sc.nextLine();
        var fields = Stream.generate(sc::nextLine).limit(N).toList();
        var transposeFields = IntStream.range(0, M)
            .mapToObj(j -> fields.stream()
                .map(field -> String.valueOf(field.charAt(j)))
                .collect(Collectors.joining()))
            .toList();
        var row = IntStream.range(0, fields.size())
            .filter(i -> fields.get(i).chars().allMatch(c -> c == 'x'))
            .findFirst()
            .orElse(-1);
        var col = IntStream.range(0, transposeFields.size())
            .filter(j -> transposeFields.get(j).chars().allMatch(c -> c == 'x'))
            .findFirst()
            .orElse(-1);
        if (!Objects.equals(row, -1)) {
            System.out.printf("Faucet %d\n", row + 1);
        } else if (!Objects.equals(col, -1)) {
            System.out.printf("Drain %d\n", col + 1);
        }
        // fields.forEach(System.out::println);

    }
}
