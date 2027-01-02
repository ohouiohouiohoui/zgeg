package archipel;

import net.minecraft.server.MinecraftServer;
import net.minecraft.world.scores.Scoreboard;

/** Le nombre de joueurs a changé en pleine commande : on garde la part déjà livrée, et la prime suit le travail fait à chaque taille. */
final class Joueurs {
    static int arc(Scoreboard b, String k) { return Fete.score(b, "#" + k, "arc"); }

    /** #on1..3, #og, #ot, #op : avant ; #n1..3, #gain, #taille, #part : après. #gv : prime déjà acquise, #gf : part faite (millionièmes) au dernier changement, #gplein et #gpart : prime pleine et prime partagée. */
    static void ajuster(MinecraftServer s) {
        Scoreboard b = s.getScoreboard();
        double fait = 0, garde = 0;
        int lignes = 0;
        for (int k = 1; k <= 3; k++) {
            long o = arc(b, "on" + k), n = arc(b, "n" + k), p = arc(b, "p" + k);
            if (o < 1 || n < 1) continue;
            lignes++;
            fait += Math.min(1, (double) p / o);
            long q = p >= o ? n : Math.min(n - 1, Math.round((double) p * n / o));
            garde += (double) q / n;
            Ville.poser(b, "#p" + k, "arc", (int) q);
        }
        fait /= Math.max(1, lignes);
        garde /= Math.max(1, lignes);
        // le travail fait depuis le dernier changement est acquis au tarif d'alors, le reste passe au nouveau tarif
        double acquis = arc(b, "gv"), deja = arc(b, "gf") / 1e6, plein = arc(b, "gain");
        acquis += Math.max(0, fait - deja) * Math.max(0, arc(b, "og") - acquis) / Math.max(1e-6, 1 - deja);
        int prime = (int) Math.min(2e9, Math.round(acquis + plein * (1 - garde)));
        Ville.poser(b, "#gv", "arc", (int) Math.min(2e9, Math.round(acquis)));
        Ville.poser(b, "#gf", "arc", (int) Math.round(garde * 1e6));
        Ville.poser(b, "#gplein", "arc", (int) plein);
        Ville.poser(b, "#gpart", "arc", prime);
        Ville.poser(b, "#gain", "arc", prime);
        if (arc(b, "xt") < 1) return;
        long avant = Math.max(1, arc(b, "ot")), apres = arc(b, "taille");
        Ville.poser(b, "#xg", "arc", (int) Math.min(2e9, (double) arc(b, "xg") * apres / avant));
        Ville.poser(b, "#xq", "arc", (int) Math.max(1, Math.round((double) arc(b, "xq") * apres * arc(b, "part") / avant / Math.max(1, arc(b, "op")))));
    }
}
