package archipel;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.scores.Scoreboard;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Mine tycoon : on marche sur une dalle, on paie, la foreuse apparaît et remplit son silo. Lieux et prix dans mine.txt (generator/mine.py).
 * Tout est gardé dans le tableau de scores arc.m : #n niveau et #s stock de chaque foreuse, #v dalle visible, #etage, #fond.
 */
public class Mine {
    record Foreuse(String nom, Item brut, Item fin, String bloc, int base, int prix, int etage, BlockPos dalle, BlockPos silo, BlockPos pied, int dx, int dz) {}
    record Palier(String nom, int age, int[][] cout, BlockPos dalle, BlockPos lieu) {}

    static final int SOL = 63, NF = 12, FOND = 12, ETAGE = 13, HAUSSE_MAX = 40;
    static final String[] TIER = {"stripped_oak_log", "waxed_copper_block", "iron_block", "create:brass_block", "diamond_block"}, NOMS = {"bois", "cuivre", "fer", "laiton", "diamant"};
    static final String[] FORGE = {"create:millstone", "create:encased_fan", "blast_furnace"};
    static List<Foreuse> foreuses;
    static final List<Palier> etages = new ArrayList<>(), fonderie = new ArrayList<>();
    static int cx, cz, tour;
    static final long[] reste = new long[NF];                                // millièmes de minerai × 60 pas encore livrés
    static final String[] textes = new String[14];

    static void lire() {
        if (foreuses != null) return;
        List<Foreuse> l = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(Mine.class.getResourceAsStream("/mine.txt"), StandardCharsets.UTF_8))) {
            for (String s; (s = in.readLine()) != null; ) {
                String[] f = s.substring(2).split(s.charAt(0) == 'C' ? " " : ";");
                if (s.charAt(0) == 'C') { cx = n(f[0]); cz = n(f[1]); }
                else if (s.charAt(0) == 'F') l.add(new Foreuse(f[0], Marche.item(f[1]), Marche.item(f[2]), f[3], n(f[4]), n(f[5]), n(f[6]), new BlockPos(n(f[7]), SOL + 1, n(f[8])), new BlockPos(n(f[9]), SOL + 1, n(f[10])), new BlockPos(n(f[11]), n(f[12]), n(f[13])), n(f[14]), n(f[15])));
                else (s.charAt(0) == 'E' ? etages : fonderie).add(new Palier(f[0], n(f[1]), java.util.Arrays.stream(f[2].split(",")).map(c -> new int[]{n(c.split(":")[0]), n(c.split(":")[1])}).toArray(int[][]::new), new BlockPos(n(f[3]), SOL + 1, n(f[4])), new BlockPos(n(f[5]), SOL + 1, n(f[6]))));
            }
        } catch (IOException e) { throw new RuntimeException(e); }
        foreuses = l;
    }

    static int n(String s) { return Integer.parseInt(s.trim()); }
    static int val(Scoreboard b, String k) { return Fete.score(b, "#" + k, "arc.m"); }
    static int arc(Scoreboard b, String k) { return Fete.score(b, "#" + k, "arc"); }
    static void set(Scoreboard b, String k, int v) { Ville.poser(b, "#" + k, "arc.m", v); }
    static void com(MinecraftServer s, String c) { Renaissance.commande(s, c); }

    /** L'île vient de surgir : première dalle, et l'ancienne mine automatique devient des foreuses. */
    static void ouvrir(MinecraftServer s) {
        lire();
        Scoreboard b = s.getScoreboard();
        set(b, "etage", Math.max(1, val(b, "etage")));
        int ancien = arc(b, "b4");
        for (int i = 0; i < 3 && ancien > 0 && val(b, "n" + i) == 0; i++) { set(b, "n" + i, 2 * ancien); }
        for (int i = 0; i < 3; i++) if (val(b, "n" + i) > 0) { batir(s, i); reveler(s, i); }
        suite(s);
    }

    /** Montre les dalles que le joueur peut désormais viser : la foreuse suivante, puis la fonderie et la descente. */
    static void suite(MinecraftServer s) {
        Scoreboard b = s.getScoreboard();
        for (int i = 0; i < NF; i++) if (foreuses.get(i).etage <= val(b, "etage") && (i == 0 || val(b, "n" + (i - 1)) > 0)) reveler(s, i);
        if (val(b, "n2") > 0) { reveler(s, FOND); reveler(s, ETAGE); }
    }

    static BlockPos dalle(int k) { return k < NF ? foreuses.get(k).dalle : (k == FOND ? fonderie : etages).get(0).dalle; }
    static BlockPos lieu(int k) { return k < NF ? foreuses.get(k).silo : (k == FOND ? fonderie : etages).get(0).lieu; }

    static void reveler(MinecraftServer s, int k) {
        Scoreboard b = s.getScoreboard();
        if (val(b, "v" + k) > 0) return;
        set(b, "v" + k, 1);
        BlockPos d = dalle(k), l = lieu(k);
        String h = d.getX() + " " + (SOL + 1) + " " + d.getZ();
        for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) {
            String q = (d.getX() + x) + " " + SOL + " " + (d.getZ() + z);
            com(s, "fill " + q + " " + q + (x * z == 0 ? " yellow_concrete" : " black_concrete") + " replace #archipel:roche");
        }
        com(s, "setblock " + h + " light_weighted_pressure_plate keep");
        com(s, "kill @e[tag=arc.ml" + k + "]");
        com(s, String.format(Locale.ROOT, "summon text_display %.1f %.2f %.1f {Tags:[\"arc\",\"arc.ml%d\"],billboard:\"vertical\",line_width:220,default_background:1b,brightness:{sky:15,block:15},text:'\"\"',transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.6f,0.6f,0.6f]}}", (d.getX() + l.getX()) / 2. + .5, SOL + 2.3, (d.getZ() + l.getZ()) / 2. + .5, k));
        com(s, "particle minecraft:happy_villager " + h + " 0.5 0.6 0.5 0 20");
        textes[k] = null;
    }

    static String mc(String b) { return b.contains(":") ? b : "minecraft:" + b; }

    static String bloc(int i, String b, double x, double y, double z, double l, double h) {
        return String.format(Locale.ROOT, "summon block_display %.3f %.3f %.3f {Tags:[\"arc\",\"arc.mf%d\"],block_state:{Name:\"%s\"},brightness:{sky:15,block:9},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[%.3ff,0f,%.3ff],scale:[%.3ff,%.3ff,%.3ff]}}", x, y, z, i, mc(b), -l / 2, -l / 2, l, h, l);
    }

    /** Machine en blocs d'affichage : personne ne peut la casser ni en voler les blocs. Elle change de matière tous les 10 niveaux. */
    static void batir(MinecraftServer s, int i) {
        Foreuse f = foreuses.get(i);
        int t = Math.min(4, val(s.getScoreboard(), "n" + i) / 10);
        double x = f.pied.getX() + .5, y = f.pied.getY() + 1, z = f.pied.getZ() + .5;
        com(s, "kill @e[tag=arc.mf" + i + "]");
        com(s, bloc(i, "create:andesite_casing", x + f.dx * .2, y, z + f.dz * .2, 1.3, .6));
        com(s, bloc(i, TIER[t], x + f.dx * .1, y + 2.75, z + f.dz * .1, 1.3, 1.1));
        com(s, bloc(i, "create:andesite_casing", x + f.dx * .1, y + 3.85, z + f.dz * .1, .5, .4 + .35 * t));
        for (int k = -1; k <= 1; k += 2) com(s, bloc(i, TIER[t], x + f.dx * .2 - k * f.dz * 1.35, y, z + f.dz * .2 - k * f.dx * 1.35, .4, 1.4 + .45 * t));
        com(s, bloc(i, f.bloc, x + f.dx * 2.45, y + .75, z + f.dz * 2.45, 1.9, 1.9));
        com(s, String.format(Locale.ROOT, "summon item_display %.3f %.3f %.3f {Tags:[\"arc\",\"arc.mf%d\",\"arc.mr%d\"],Rotation:[%.1ff,0f],brightness:{sky:15,block:9},item:{id:\"create:mechanical_drill\",count:1},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[2.1f,2.1f,2.1f]}}", x + f.dx * .3, y + 1.7, z + f.dz * .3, i, i, Math.toDegrees(Math.atan2(-f.dx, f.dz)) + 180));
        com(s, "setblock " + pos(f.silo) + " barrel[facing=up]{CustomName:'\"Silo : " + f.nom.toLowerCase(Locale.FRENCH) + "\"'} keep");
    }

    static void forger(MinecraftServer s) {
        int n = val(s.getScoreboard(), "fond");
        BlockPos l = lieu(FOND);
        com(s, "kill @e[tag=arc.mfo]");
        for (int i = 0; i < n; i++) com(s, String.format(Locale.ROOT, "summon item_display %.2f %.2f %.2f {Tags:[\"arc\",\"arc.mfo\"],billboard:\"fixed\",brightness:{sky:15,block:12},item:{id:\"%s\",count:1},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1f,1f,1f]}}", l.getX() + .5, SOL + 1.5 + i, l.getZ() + .5, mc(FORGE[i])));
    }

    static String pos(BlockPos p) { return p.getX() + " " + p.getY() + " " + p.getZ(); }

    /** Production par minute, en millièmes : base × niveau × 2 par palier × 1,25 par étage ouvert plus bas × fonderie × contremaître × joueurs. */
    static long cadence(Scoreboard b, int i) {
        int n = val(b, "n" + i);
        if (n == 0) return 0;
        double k = foreuses.get(i).base * (double) n * (1 << n / 10) * Math.pow(1.25, val(b, "etage") - 1) * (1 + val(b, "fond")) * (100 + 25 * arc(b, "b4")) / 100 * Math.max(100, arc(b, "taille")) / 100;
        return (long) k;
    }

    static int cout(Scoreboard b, int i) {
        return (int) Math.min(2e9, foreuses.get(i).prix * Math.pow(1.25, val(b, "n" + i)) * Math.max(100, arc(b, "taille")) / 100 * (100 - 10 * arc(b, "e4")) / 100);
    }

    static int du(Scoreboard b, int n) { return n * Math.max(100, arc(b, "taille")) / 100; }

    static Container coffre(ServerLevel w, int i) {
        BlockPos p = foreuses.get(i).silo;
        return w.isLoaded(p) && w.getBlockEntity(p) instanceof Container c ? c : null;
    }

    static boolean est(Foreuse f, ItemStack t) { return t.is(f.brut) || t.is(f.fin); }

    static int dedans(ServerLevel w, int i) {
        Container c = coffre(w, i);
        int n = 0;
        if (c != null) for (int k = 0; k < c.getContainerSize(); k++) if (est(foreuses.get(i), c.getItem(k))) n += c.getItem(k).getCount();
        return n;
    }

    static int stock(ServerLevel w, Scoreboard b, int i) { return (int) Math.min(2e9, (long) val(b, "s" + i) + dedans(w, i)); }

    /** Prend dans la réserve, puis dans le silo. */
    static void prendre(ServerLevel w, Scoreboard b, int i, int n) {
        int s = Math.min(n, val(b, "s" + i));
        set(b, "s" + i, val(b, "s" + i) - s);
        n -= s;
        Container c = coffre(w, i);
        if (c == null) return;
        for (int k = 0; k < c.getContainerSize() && n > 0; k++) if (est(foreuses.get(i), c.getItem(k))) n -= c.removeItem(k, n).getCount();
        c.setChanged();
    }

    static void tick(ServerTickEvent.Post e) {
        MinecraftServer s = e.getServer();
        int t = s.getTickCount();
        if (t % 10 != 0) return;
        Scoreboard b = s.getScoreboard();
        if (arc(b, "mine") != 1 || arc(b, "pret") != 1) return;
        lire();
        ServerLevel w = s.overworld();
        if (!w.isLoaded(new BlockPos(cx, SOL, cz))) return;
        for (int k = 0; k < 14; k++) {
            if (val(b, "v" + k) == 0) continue;
            List<ServerPlayer> l = w.getEntitiesOfClass(ServerPlayer.class, new AABB(dalle(k)).inflate(.1, 0, .1), p -> !p.isSpectator() && !p.isShiftKeyDown());
            if (!l.isEmpty()) acheter(s, w, b, k, l.get(0));
        }
        if (t % 20 != 0) return;
        for (int i = 0; i < NF; i++) produire(w, b, i);
        if (w.getNearestPlayer(cx + .5, SOL, cz + .5, 64, false) != null) animer(s, w, b);
    }

    static void produire(ServerLevel w, Scoreboard b, int i) {
        long r = cadence(b, i);
        if (r == 0) return;
        Foreuse f = foreuses.get(i);
        long m = reste[i] + r;
        reste[i] = m % 60000;
        int s = (int) Math.min(2_000_000_000L, val(b, "s" + i) + m / 60000);
        if (w.isLoaded(f.silo) && w.getBlockState(f.silo).isAir()) com(w.getServer(), "setblock " + pos(f.silo) + " barrel[facing=up]{CustomName:'\"Silo : " + f.nom.toLowerCase(Locale.FRENCH) + "\"'}");
        Container c = coffre(w, i);
        if (c != null && s > 0) {
            Item o = val(b, "fond") >= 3 ? f.fin : f.brut;
            int avant = s;
            for (int k = 0; k < c.getContainerSize() && s > 0; k++) {
                ItemStack q = c.getItem(k);
                if (q.isEmpty()) { int n = Math.min(64, s); c.setItem(k, new ItemStack(o, n)); s -= n; }
                else if (q.is(o) && q.getCount() < 64 && q.getComponentsPatch().isEmpty()) { int n = Math.min(64 - q.getCount(), s); q.grow(n); s -= n; }
            }
            if (s != avant) c.setChanged();
        }
        set(b, "s" + i, s);
    }

    static void barre(ServerPlayer p, String t, String c) { com(p.server, "title " + p.getScoreboardName() + " actionbar {\"text\":\"" + t + "\",\"color\":\"" + c + "\"}"); }

    static void son(MinecraftServer s, BlockPos p, String n, float v, float h) { com(s, "playsound minecraft:" + n + " master @a " + pos(p) + " " + v + " " + h); }

    static void acheter(MinecraftServer s, ServerLevel w, Scoreboard b, int k, ServerPlayer p) {
        if (k >= NF) { ameliorer(s, w, b, k, p); return; }
        Foreuse f = foreuses.get(k);
        int n = val(b, "n" + k), c = cout(b, k), or = arc(b, "coins");
        if (n >= HAUSSE_MAX) { barre(p, "Foreuse au niveau maximum", "gold"); return; }
        if (or < c) { barre(p, "Il faut " + Marche.nombre(c) + " couronnes", "red"); return; }
        Ville.poser(b, "#coins", "arc", or - c);
        set(b, "n" + k, ++n);
        BlockPos q = f.dalle;
        if (n == 1 || n % 10 == 0) {
            batir(s, k);
            com(s, "particle minecraft:poof " + pos(f.pied.above(2)) + " 1 1 1 0.05 40 force @a");
            son(s, q, "block.anvil.use", 1, 1.2f);
            com(s, "tellraw @a [\"\",{\"text\":\"Mine : \",\"color\":\"gold\"},{\"text\":\"" + (n == 1 ? "nouvelle foreuse, " + f.nom.toLowerCase(Locale.FRENCH) + "." : f.nom.toLowerCase(Locale.FRENCH) + ", foreuse en " + NOMS[Math.min(4, n / 10)] + ". Production ×2 !") + "\",\"color\":\"gray\"}]");
            suite(s);
        } else son(s, q, "block.note_block.chime", .7f, 1 + n % 10 * .1f);
        com(s, "particle minecraft:happy_villager " + pos(q) + " 0.4 0.5 0.4 0 8");
        barre(p, f.nom + ", niveau " + n + " : +" + debit(cadence(b, k)) + " par minute", "green");
        textes[k] = null;
    }

    static String debit(long r) { return r >= 10_000 ? Marche.nombre((int) Math.min(2e9, r / 1000)) : String.format(Locale.FRANCE, "%.1f", r / 1000.); }

    static void ameliorer(MinecraftServer s, ServerLevel w, Scoreboard b, int k, ServerPlayer p) {
        boolean fo = k == FOND;
        int n = fo ? val(b, "fond") : val(b, "etage") - 1;
        List<Palier> l = fo ? fonderie : etages;
        if (n >= l.size()) return;
        Palier q = l.get(n);
        if (arc(b, "agemax") < q.age) { barre(p, "Disponible à l’âge " + q.age, "red"); return; }
        for (int[] c : q.cout) if (stock(w, b, c[0]) < du(b, c[1])) { barre(p, "Il manque " + Marche.nombre(du(b, c[1]) - stock(w, b, c[0])) + " " + foreuses.get(c[0]).nom.toLowerCase(Locale.FRENCH), "red"); return; }
        for (int[] c : q.cout) prendre(w, b, c[0], du(b, c[1]));
        if (fo) {
            set(b, "fond", n + 1);
            forger(s);
            son(s, q.dalle, "block.anvil.use", 1, .8f);
            com(s, "tellraw @a [\"\",{\"text\":\"Fonderie : \",\"color\":\"gold\"},{\"text\":\"" + q.nom + " en marche. Minerai ×" + (n + 2) + (n == 2 ? ", et les silos se remplissent de lingots" : "") + ".\",\"color\":\"gray\"}]");
        } else {
            set(b, "etage", n + 2);
            com(s, "function archipel:mine/etage" + (n + 2));
            com(s, "title @a times 10 50 20");
            com(s, "title @a subtitle {\"text\":\"Toute la mine produit +25 %\",\"color\":\"gray\"}");
            com(s, "title @a title \"Étage " + (n + 2) + " : " + q.nom + "\"");
            suite(s);
        }
        java.util.Arrays.fill(textes, null);
    }

    static void animer(MinecraftServer s, ServerLevel w, Scoreboard b) {
        tour = (tour + 1) % 3;
        double a = Math.PI / 3 * tour;                                       // un tiers de tour par seconde
        for (int i = 0; i < NF; i++) {
            if (val(b, "n" + i) == 0) continue;
            Foreuse f = foreuses.get(i);
            com(s, String.format(Locale.ROOT, "data merge entity @e[tag=arc.mr%d,limit=1] {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0f,%.4ff,%.4ff],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[2.1f,2.1f,2.1f]}}", i, Math.sin(a), Math.cos(a)));
            com(s, String.format(Locale.ROOT, "particle minecraft:block{block_state:\"%s\"} %.2f %.2f %.2f 0.25 0.25 0.25 0 6", mc(f.bloc), f.pied.getX() + .5 + f.dx * 1.4, f.pied.getY() + 2.5, f.pied.getZ() + .5 + f.dz * 1.4));
        }
        for (int k = 0; k < 14; k++) {
            if (val(b, "v" + k) == 0) continue;
            String t = k < NF ? texte(w, b, k) : texte(w, b, k == FOND ? fonderie : etages, k == FOND ? val(b, "fond") : val(b, "etage") - 1, k == FOND);
            if (t.equals(textes[k])) continue;
            textes[k] = t;
            com(s, "data modify entity @e[tag=arc.ml" + k + ",limit=1] text set value '[\"\"" + t + "]'");
        }
    }

    static String l(String t, String c) { return ",{\"text\":\"" + t + "\",\"color\":\"" + c + "\"}"; }

    static String texte(ServerLevel w, Scoreboard b, int i) {
        int n = val(b, "n" + i), c = cout(b, i);
        String prix = n >= HAUSSE_MAX ? l("Niveau maximum", "gold") : l(Marche.nombre(c) + " couronnes", arc(b, "coins") >= c ? "green" : "red");
        if (n == 0) return l("Foreuse : " + foreuses.get(i).nom.toLowerCase(Locale.FRENCH) + "\\\\n", "gold") + prix;
        return l(foreuses.get(i).nom + ", niveau " + n + "\\\\n", "gold") + l("+" + debit(cadence(b, i)) + " par minute\\\\n", "yellow") + l("Stock : " + Marche.nombre(stock(w, b, i)) + "\\\\n", "white") + (n % 10 >= 5 && n < HAUSSE_MAX ? l("Niveau " + (n / 10 + 1) * 10 + " : ×2\\\\n", "aqua") : "") + prix;
    }

    static String texte(ServerLevel w, Scoreboard b, List<Palier> l, int n, boolean fo) {
        String t = l(fo ? "Fonderie : minerai ×" + (n + 1) + "\\\\n" : "Mine : étage " + (n + 1) + "/4\\\\n", "gold");
        if (n >= l.size()) return t + l(fo ? "Au maximum" : "Tout au fond", "gray");
        Palier q = l.get(n);
        t += l((fo ? q.nom + " : ×" + (n + 2) : "Descendre : " + q.nom + ", tout +25 %") + (arc(b, "agemax") < q.age ? "" : "\\\\n"), "yellow");
        if (arc(b, "agemax") < q.age) return t + l("\\\\nDès l’âge " + q.age, "red");
        for (int j = 0; j < q.cout.length; j++) {
            int[] c = q.cout[j];
            int a = stock(w, b, c[0]), d = du(b, c[1]);
            t += l(Marche.nombre(Math.min(a, d)) + "/" + Marche.nombre(d) + " " + foreuses.get(c[0]).nom.toLowerCase(Locale.FRENCH) + (j + 1 < q.cout.length ? "\\\\n" : ""), a >= d ? "green" : "red");
        }
        return t;
    }

    static void arret() { java.util.Arrays.fill(textes, null); java.util.Arrays.fill(reste, 0); }
}
