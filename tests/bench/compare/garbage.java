class Main {
    public static void main(String[] a) {
        long total = 0;
        for (int i = 0; i < 10000000; i++) {
            long[] xs = {i, i + 1, i + 2, i + 3};
            String name = "item " + i;
            total += xs[i % 4] + name.length();
        }
        System.out.println(total);
    }
}
