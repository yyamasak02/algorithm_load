import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        var A = sc.nextInt();
        var B = sc.nextInt();
        var isSameSign = ((A > 0 && B > 0) || (A < 0 && B < 0));
        if (Objects.equals(isSameSign, true)) {
            System.out.println("Yes");
        } else {
            System.out.println("No");
        }
    }
}
