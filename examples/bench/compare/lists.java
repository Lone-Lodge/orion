import java.util.Arrays;

class Main {
    public static void main(String[] a) {
        int n = 20000000, len = 0, count = 0;
        boolean[] open = new boolean[16];
        for (int i = 0; i <= n; i++) {
            if (len == open.length) open = Arrays.copyOf(open, len * 2);
            open[len++] = true;
        }
        for (int i = 2; i <= n; i++)
            if (open[i]) {
                count++;
                for (long j = (long) i * i; j <= n; j += i) open[(int) j] = false;
            }
        System.out.println(count);
    }
}
