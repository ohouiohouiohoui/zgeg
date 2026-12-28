package archipel;

import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/**
 * Grande muraille circulaire qui ferme l'horizon derrière la ville.
 * Bâtie par la génération du monde, chunk par chunk : visible à toute distance d'affichage, sans chunk forcé.
 */
public class Muraille extends Feature<NoneFeatureConfiguration> {
    static final double R = 252, TOUR = 65.973, BAIE = TOUR / 6;             // 24 tours, 6 baies entre deux tours
    static final int FOND = 24, HAUT = 112;
    /** Dégradé du pied sombre au sommet clair. */
    static final Block[] PIERRE = {Blocks.DEEPSLATE_TILES, Blocks.DEEPSLATE_BRICKS, Blocks.COBBLED_DEEPSLATE, Blocks.TUFF_BRICKS, Blocks.POLISHED_TUFF, Blocks.STONE_BRICKS, Blocks.ANDESITE, Blocks.POLISHED_ANDESITE};

    public Muraille(Codec<NoneFeatureConfiguration> codec) { super(codec); }

    static int bruit(int x, int y, int z) { int h = x * 734287 + y * 912271 + z * 438289; h = (h ^ h >>> 13) * 1274126177; return (h ^ h >>> 16) & 255; }

    static Block pierre(int x, int y, int z, int haut) {
        int b = bruit(x, y, z);
        if (y < 72 && y > 58 && b < 60) return y < 66 ? Blocks.MOSSY_COBBLESTONE : Blocks.MOSSY_STONE_BRICKS;
        double v = (y - 58.0) / (haut - 58) * PIERRE.length + (b - 128) / 210.0;
        Block p = PIERRE[Math.max(0, Math.min(PIERRE.length - 1, (int) Math.floor(v)))];
        return p == Blocks.STONE_BRICKS && b % 11 == 0 ? Blocks.CRACKED_STONE_BRICKS : p;
    }

    /** Bloc de la courtine ; e = écart au milieu du mur (négatif côté ville), s = abscisse le long du mur. */
    static Block courtine(int x, int y, int z, double e, double s) {
        double b = s - Math.floor(s / BAIE) * BAIE - BAIE / 2, a = Math.abs(b);   // distance à l'axe de la baie
        double face = Math.abs(e);
        if (y > HAUT) {                                                      // chemin de ronde crénelé
            if (face > 5.5 || face < 4.5) return null;
            if (y == HAUT + 1) return Blocks.POLISHED_ANDESITE;
            return y <= HAUT + 3 && Math.floorMod((int) Math.floor(s), 4) < 2 ? Blocks.STONE_BRICKS : null;
        }
        if (face > 5.5 + Math.max(0, (72 - y) / 4.0)) return null;
        if (y == HAUT || y == HAUT - 1) return y == HAUT ? Blocks.POLISHED_ANDESITE : Blocks.CHISELED_STONE_BRICKS;
        if (y <= 72) return pierre(x, y, z, HAUT);                             // talus au ras de l'eau
        if (face > 3.5) {                                                    // contreforts reliés par des arcs
            boolean arc = y >= HAUT - 10 + 5 * Math.sqrt(Math.max(0, 1 - Math.pow(a / (BAIE / 2 - 1.2), 2)));
            boolean pile = a > BAIE / 2 - 1.5;
            if (!arc && !pile) return null;
            if (pile && (y == 90 || y == HAUT - 11)) return Blocks.POLISHED_DEEPSLATE;
            return pierre(x, y, z, HAUT);
        }
        if (e < 0 && a < .75 && face > 2.4) {                                 // meurtrières éclairées côté ville
            if (y >= 78 && y <= 82 || y >= 92 && y <= 97) return y == 78 || y == 92 ? Blocks.OCHRE_FROGLIGHT : Blocks.ORANGE_STAINED_GLASS;
        }
        if (y == 86 || y == 87) return y == 86 ? Blocks.POLISHED_DEEPSLATE : Blocks.POLISHED_ANDESITE;
        return pierre(x, y, z, HAUT);
    }

    /** Tour ronde coiffée d'un toit conique ; d = distance à son axe, q = son rayon, w = angle autour de l'axe. */
    static Block tour(int x, int y, int z, double d, double q, double w, int haut) {
        double pied = q + Math.max(0, (74 - y) / 4.0);
        int k = Math.floorMod((int) Math.floor(w / (2 * Math.PI) * 24), 24);
        if (y <= haut) {
            boolean couronne = y > haut - 6;
            double r = couronne ? q + Math.min(2, (y - haut + 7) / 2.0) : pied;
            if (d > r) return null;
            if (d < r - 2.2 && y > 74 && y % 8 != 0) return y % 8 == 4 && d < 1 ? Blocks.SEA_LANTERN : Blocks.AIR;
            if (y == haut || y == haut - 6) return Blocks.POLISHED_DEEPSLATE;
            if (!couronne && y > 78 && y % 12 >= 4 && y % 12 <= 8 && k % 4 == 0) return y % 12 == 4 ? Blocks.OCHRE_FROGLIGHT : Blocks.ORANGE_STAINED_GLASS;
            if (!couronne && k % 4 == 2 && d > r - 1) return Blocks.POLISHED_TUFF;
            return pierre(x, y, z, haut);
        }
        if (y <= haut + 3 && d > q + 1 && d <= q + 2) return y == haut + 1 || k % 2 == 0 ? Blocks.STONE_BRICKS : null;
        double toit = q * 1.02 * Math.pow(Math.max(0, 1 - (y - haut - 5) / (q * 2.3)), 1.15);
        if (y <= haut + 4) return d <= q - 1 && d > q - 2.2 ? (k % 4 == 0 && y > haut + 1 ? Blocks.OCHRE_FROGLIGHT : Blocks.POLISHED_ANDESITE) : null;
        if (d <= Math.max(toit, .6) && y <= haut + 5 + q * 2.3 + 4) {
            if (toit < .6) return Blocks.WAXED_COPPER_BLOCK;
            int b = bruit(x, y, z);
            return y == haut + 5 ? Blocks.WAXED_CUT_COPPER : b < 70 ? Blocks.WAXED_WEATHERED_CUT_COPPER : b < 110 ? Blocks.PRISMARINE_BRICKS : Blocks.WAXED_OXIDIZED_CUT_COPPER;
        }
        return null;
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> ctx) {
        WorldGenLevel level = ctx.level();
        int x0 = ctx.origin().getX() & ~15, z0 = ctx.origin().getZ() & ~15;
        double m = Math.hypot(x0 + 8, z0 + 8);
        if (m < R - 34 || m > R + 34) return false;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int x = x0; x < x0 + 16; x++) for (int z = z0; z < z0 + 16; z++) {
            double r = Math.hypot(x, z), e = r - R, s = Math.atan2(z, x) * R;
            if (Math.abs(e) > 32) continue;
            int n = (int) Math.round(s / TOUR);
            double t = n * TOUR / R, tx = x - R * Math.cos(t), tz = z - R * Math.sin(t), d = Math.hypot(tx, tz), w = Math.atan2(tz, tx) - t;
            boolean grande = Math.floorMod(n, 6) == 0;                       // quatre grandes tours aux points cardinaux
            double q = grande ? 12 : 8;
            int haut = grande ? HAUT + 24 : HAUT + 12;
            for (int y = FOND; y <= haut + 40; y++) {
                Block b = tour(x, y, z, d, q, w, haut);
                if (b == null) b = courtine(x, y, z, e, s);
                if (b == null) continue;
                level.setBlock(p.set(x, y, z), b.defaultBlockState(), 2);
            }
        }
        return true;
    }
}
