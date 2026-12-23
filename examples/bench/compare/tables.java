import java.util.HashMap;

class Main {
    public static void main(String[] a) {
        HashMap<String, Long> seen = new HashMap<>();
        for (long i = 0; i < 3000000; i++) seen.merge("word" + i * 7919 % 50000, 1L, Long::sum);
        long total = 0;
        for (var e : seen.entrySet()) total += e.getValue() * e.getKey().length();
        System.out.println(seen.size() + " " + total);
    }
}
