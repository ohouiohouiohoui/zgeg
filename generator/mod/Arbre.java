package archipel;

import com.mojang.logging.LogUtils;
import dev.ftb.mods.ftbquests.quest.Quest;
import dev.ftb.mods.ftbquests.quest.ServerQuestFile;
import dev.ftb.mods.ftbquests.quest.TeamData;
import dev.ftb.mods.ftbquests.quest.task.CustomTask;
import dev.ftb.mods.ftbquests.util.ProgressChange;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.Stats;
import net.minecraft.world.scores.Scoreboard;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/** L'arbre FTB Quests suit la partie : une fois par seconde, chaque tâche reçoit la valeur du jeu. Chargé seulement si FTB Quests est là ; table écrite par generator/arbre.py. */
final class Arbre {
    /** s : genre (S score, N score qui reste acquis, V lieu, T statistique, Q ligne de commande, R ville terminée) puis ses paramètres. */
    record Suivi(long id, int max, String[] s) {
        int n(int i) { return Integer.parseInt(s[i]); }
    }

    static List<Suivi> table;
    static boolean casse;                                                     // jamais de plantage du jeu pour un arbre de quêtes

    static List<Suivi> table() {
        if (table != null) return table;
        List<Suivi> l = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(Arbre.class.getResourceAsStream("/arbre.txt"), StandardCharsets.UTF_8))) {
            for (String x; (x = in.readLine()) != null; ) {
                String[] f = x.split(" ", 3);
                l.add(new Suivi(Long.parseLong(f[0], 16), Integer.parseInt(f[1]), f[2].split(" ")));
            }
        } catch (java.io.IOException e) { throw new RuntimeException(e); }
        return table = l;
    }

    static void tick(ServerTickEvent.Post e) {
        if (casse || e.getServer().getTickCount() % 20 != 7) return;
        try { suivre(e); } catch (RuntimeException | LinkageError x) { casse = true; LogUtils.getLogger().error("Archipel : l'arbre de quêtes ne suit plus la partie", x); }
    }

    private static void suivre(ServerTickEvent.Post e) {
        ServerQuestFile f = ServerQuestFile.INSTANCE;
        Scoreboard b = e.getServer().getScoreboard();
        if (f == null || f.isLoading() || Fete.score(b, "#pret", "arc") == 0) return;
        Map<TeamData, List<ServerPlayer>> equipes = new LinkedHashMap<>();
        for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) equipes.computeIfAbsent(f.getOrCreateTeamData(p), k -> new ArrayList<>()).add(p);
        if (equipes.isEmpty()) return;
        int etape = Fete.score(b, "#stage", "arc");
        List<Long> ids = new ArrayList<>(), maxima = new ArrayList<>();
        for (Suivi s : table()) {
            if (!(f.get(s.id) instanceof CustomTask t)) continue;
            long max = s.max, v = 0;
            boolean acquis = true;
            switch (s.s[0]) {
                case "N" -> v = Fete.score(b, s.s[1], s.s[2]);
                case "S" -> { v = Fete.score(b, s.s[1], s.s[2]); acquis = false; }
                case "R" -> { int r = Fete.score(b, "#ren", "arc"); v = r > s.n(1) || r == s.n(1) && etape >= s.n(2) ? 1 : 0; }
                case "Q" -> {
                    acquis = false;
                    int q = s.n(1), n = Fete.score(b, "#n" + s.s[2], "arc");
                    if (etape == q && n > 0) { max = n; v = Math.min(n, Fete.score(b, "#p" + s.s[2], "arc")); }
                    else { max = t.getMaxProgress() > 1 ? t.getMaxProgress() : s.max; v = etape > q ? max : 0; }
                }
                default -> { }
            }
            if (t.getMaxProgress() != max) { t.setMaxProgress(max); ids.add(s.id); maxima.add(max); }
            for (var x : equipes.entrySet()) {
                TeamData d = x.getKey();
                long ici = v;
                if (s.s[0].equals("V")) ici = x.getValue().stream().anyMatch(p -> p.level() == e.getServer().overworld() && p.distanceToSqr(s.n(1) + .5, s.n(2), s.n(3) + .5) < s.n(4) * s.n(4)) ? 1 : 0;
                if (s.s[0].equals("T")) ici = x.getValue().stream().mapToInt(p -> p.getStats().getValue(Stats.CUSTOM.get(BuiltInRegistries.CUSTOM_STAT.get(ResourceLocation.withDefaultNamespace(s.s[1]))))).max().orElse(0);
                suivre(d, t, Math.clamp(ici, 0, max), max, acquis, x.getValue().getFirst());
            }
        }
        if (!ids.isEmpty()) PacketDistributor.sendToAllPlayers(new Maxima(ids, maxima));
    }

    static void suivre(TeamData d, CustomTask t, long v, long max, boolean acquis, ServerPlayer p) {
        Quest q = t.getQuest();
        boolean fait = d.isCompleted(t);
        if (fait && acquis) return;
        if (!fait && acquis) v = Math.max(v, d.getProgress(t));                    // vu une fois, c'est vu, même si la quête n'est pas encore ouverte
        // une Renaissance remet les commandes et les boosts à zéro : leurs quêtes aussi
        if (v == 0 && (fait || d.isCompleted(q))) { q.forceProgress(d, new ProgressChange(q, p.getUUID()).setReset(true)); return; }
        if (d.getProgress(t) != v) d.setProgress(t, v);
        if (v >= max && !d.isCompleted(t) && d.areDependenciesComplete(q)) d.markTaskCompleted(t);
    }
}
