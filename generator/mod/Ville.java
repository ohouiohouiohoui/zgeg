package archipel;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.scores.Objective;
import net.minecraft.world.scores.ScoreHolder;
import net.minecraft.world.scores.Scoreboard;

/** La ville vivante : ses envies (arc.g, en millièmes), les plats qu'elle a copiés (arc.c, âge de la copie) et les archives du musée. Voir generator/vivant.py. */
public class Ville {
    static final int COPIE = 10000;                                          // ajouté au goût envoyé au client quand la ville cuisine le plat
    static int[] reglage;

    /** Plafond de l'envie, envie qui revient chaque minute. */
    static int[] reglage() {
        if (reglage != null) return reglage;
        try (var in = Ville.class.getResourceAsStream("/gouts.txt")) {
            return reglage = java.util.Arrays.stream(new String(in.readAllBytes(), StandardCharsets.UTF_8).trim().split(" ")).mapToInt(Integer::parseInt).toArray();
        } catch (IOException e) { throw new RuntimeException(e); }
    }

    static void poser(Scoreboard b, String nom, String obj, int v) {
        Objective o = b.getObjective(obj);
        if (o != null) b.getOrCreatePlayerScore(ScoreHolder.forNameOnly(nom), o).set(v);
    }

    static boolean copie(Scoreboard b, String id) { return Fete.score(b, "#" + id, "arc.c") > 0; }

    static int gout(Scoreboard b, String id) { int g = Fete.score(b, "#" + id, "arc.g"); return g < 1 ? 1000 : g; }

    static int palier(int ventes, int seuil) { return ventes >= 64 * seuil ? 8 : ventes >= 8 * seuil ? 4 : ventes >= seuil ? 2 : 1; }

    /** Une minute passe : tout ce que la ville ne mange pas lui manque un peu plus. */
    static void minute(MinecraftServer s) {
        Scoreboard b = s.getScoreboard();
        for (Livre.Fiche f : Livre.fiches()) if (f.seuil() > 0) poser(b, "#" + f.id(), "arc.g", Math.min(gout(b, f.id()) + reglage()[1], copie(b, f.id()) ? 1000 : reglage()[0]));
        envie(s);
    }

    /** L'envie du moment : parmi les plats déjà vendus, celui qui rapporte le plus à son prix d'envie. */
    static void envie(MinecraftServer s) {
        Scoreboard b = s.getScoreboard();
        Livre.Fiche mieux = null;
        long top = 0;
        for (Livre.Fiche f : Livre.fiches()) {
            int v = Fete.score(b, "#" + f.id(), "arc.v"), g = gout(b, f.id());
            if (f.seuil() == 0 || v < 1 || g < 1100) continue;
            long n = (long) f.prix() * palier(v, f.seuil()) * g;
            if (n > top) { top = n; mieux = f; }
        }
        poser(b, "#envie", "arc", mieux == null ? 0 : gout(b, mieux.id()));
        poser(b, "#gs", "arc", 0);
        if (mieux != null) ranger(s, "hud", "envie", Marche.item(mieux.id()).getDescriptionId());
    }

    static void ranger(MinecraftServer s, String nom, String cle, String v) {
        ResourceLocation r = ResourceLocation.fromNamespaceAndPath("archipel", nom);
        CompoundTag t = s.getCommandStorage().get(r).copy();
        t.putString(cle, v);
        s.getCommandStorage().set(r, t);
    }

    /** Fin d'âge : la ville copie le plat qui a le plus rapporté et qu'elle ne fait pas encore. Son atelier produit une part de la cadence de l'âge (content.ATELIER). */
    static void imiter(MinecraftServer s, int age, int secondes) {
        Scoreboard b = s.getScoreboard();
        String plat = null;
        long mieux = 0;
        for (Livre.Fiche f : Livre.fiches()) {
            if (f.seuil() == 0 || copie(b, f.id())) continue;
            long n = (long) f.prix() * (Fete.score(b, "#" + f.id(), "arc.v") - Fete.score(b, "#" + f.id(), "arc.a"));
            if (n > mieux) { mieux = n; plat = f.id(); }
        }
        if (plat == null) return;
        // ramené à un joueur : #jage additionne la taille du groupe à chaque seconde de l'âge
        int taille = secondes > 0 ? Math.max(100, Fete.score(b, "#jage", "arc") / secondes) : Math.max(100, Fete.score(b, "#taille", "arc"));
        int gain = (int) Math.clamp(mieux * 100 / taille / Math.max(10, secondes / 60) / reglage()[2], 1L, 20000L);
        poser(b, "#" + plat, "arc.c", age);
        poser(b, "#" + plat, "arc.g", Math.min(1000, gout(b, plat)));
        poser(b, "#im" + age, "arc", Math.min(100000, Fete.score(b, "#im" + age, "arc") + gain));
        MutableComponent t = Component.literal("La ville t’imite : ").withStyle(ChatFormatting.LIGHT_PURPLE).append(new ItemStack(Marche.item(plat)).getHoverName().copy().withStyle(ChatFormatting.YELLOW))
                .append(Component.literal(". Elle en cuisine maintenant seule, pour toujours.").withStyle(ChatFormatting.GRAY));
        s.getPlayerList().broadcastSystemMessage(t, false);
        envie(s);
    }

    /** Avant l'effacement : les records de la ville qui part, pour la plaque de son vestige. */
    static void vestige(MinecraftServer s) {
        Scoreboard b = s.getScoreboard();
        int n = Fete.score(b, "#ren", "arc");
        String plat = null;
        long mieux = 0;
        for (Livre.Fiche f : Livre.fiches()) {
            long k = (long) f.prix() * Fete.score(b, "#" + f.id(), "arc.v");
            if (f.seuil() > 0 && k > mieux) { mieux = k; plat = f.id(); }
        }
        MutableComponent t = Component.literal("Renaissance " + n + "\n").withStyle(ChatFormatting.LIGHT_PURPLE)
                .append(Component.literal(Fete.duree(Fete.score(b, "#tren", "arc")) + ", " + Marche.nombre(Fete.score(b, "#vren", "arc")) + " plats\n").withStyle(ChatFormatting.WHITE))
                .append(Component.literal(Marche.nombre(Fete.score(b, "#gren", "arc")) + " couronnes").withStyle(ChatFormatting.GOLD));
        if (plat != null) t.append(Component.literal("\nPlat vedette : ").withStyle(ChatFormatting.GRAY)).append(Component.translatable(Marche.item(plat).getDescriptionId()).withStyle(ChatFormatting.YELLOW));
        ranger(s, "musee", "r" + n, Component.Serializer.toJson(t, s.registryAccess()).replace("'", "’").replace("\\", "\\\\"));
    }

    static List<Integer> gouts(Scoreboard b) { return Livre.fiches().stream().map(f -> f.seuil() == 0 ? 1000 : gout(b, f.id()) + (copie(b, f.id()) ? COPIE : 0)).toList(); }
}
