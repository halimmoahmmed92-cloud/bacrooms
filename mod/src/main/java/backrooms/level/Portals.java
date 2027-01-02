package backrooms.level;

/** The invisible portals in the Overworld floor. Same rule as version 8: every 10x10 cell holds exactly [density] of them, shuffled by the seed. */
public final class Portals {
    private Portals() {}

    public static boolean isPortal(int x, int z, int seed, int density) {
        int cellX = Math.floorDiv(x, 10), cellZ = Math.floorDiv(z, 10);
        int b = Math.floorMod(x, 10), a = Math.floorMod(z, 10);
        int h = Math.floorDiv((cellX * 73856093 + cellZ * 19349663 + seed) * 1103515245 + 12345, 65536);
        int k1 = Math.floorMod(h, 10), k2 = Math.floorMod(Math.floorDiv(h, 10), 10), k3 = Math.floorMod(Math.floorDiv(h, 100), 10);
        a = Math.floorMod(a + mix(b, k1), 10);
        b = Math.floorMod(b + mix(a, k2), 10);
        a = Math.floorMod(a + mix(b, k3), 10);
        return a * 10 + b < density;
    }

    private static int mix(int value, int key) {
        return (value + key) * (value + key) + value * key;
    }
}
