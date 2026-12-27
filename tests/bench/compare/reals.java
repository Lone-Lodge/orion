class Main {
    public static void main(String[] a) {
        int size = 800, inside = 0;
        for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++) {
                double cr = 2.0 * x / size - 1.5, ci = 2.0 * y / size - 1.0, zr = 0, zi = 0;
                int k = 0;
                while (k != 200 && zr * zr + zi * zi <= 4.0) {
                    double t = zr * zr - zi * zi + cr;
                    zi = 2.0 * zr * zi + ci; zr = t; k++;
                }
                if (k == 200) inside++;
            }
        System.out.println(inside);
    }
}
