package archipel;

import java.lang.reflect.Field;
import java.util.Map;
import net.minecraft.server.level.ChunkHolder;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;

/**
 * En fermant, Minecraft redemande sans fin un tronçon encore en génération, sans rendre la main au fil
 * qui doit le finir : la partie reste bloquée sur « Sauvegarde du monde ». La ville charge beaucoup de
 * tronçons d'un coup, alors on les laisse finir avant la fermeture (30 secondes au plus).
 */
final class Fermeture {
    static void arrete(ServerStoppingEvent e) {
        long fin = System.nanoTime() + 30_000_000_000L;
        try {
            Field actifs = champ("updatingChunkMap"), sortants = champ("pendingUnloads");
            for (ServerLevel w : e.getServer().getAllLevels()) {
                ChunkMap m = w.getChunkSource().chunkMap;
                do while (w.getChunkSource().pollTask() && System.nanoTime() < fin) { }
                while ((attend(actifs, m) || attend(sortants, m)) && System.nanoTime() < fin && pause());
            }
        } catch (ReflectiveOperationException x) {
            com.mojang.logging.LogUtils.getLogger().warn("Archipel : fermeture sans attente des tronçons", x);
        }
    }

    private static Field champ(String nom) throws ReflectiveOperationException {
        Field f = ChunkMap.class.getDeclaredField(nom);
        f.setAccessible(true);
        return f;
    }

    private static boolean attend(Field f, ChunkMap m) throws ReflectiveOperationException {
        for (Object h : ((Map<?, ?>) f.get(m)).values()) if (!((ChunkHolder) h).isReadyForSaving()) return true;
        return false;
    }

    private static boolean pause() {
        java.util.concurrent.locks.LockSupport.parkNanos(1_000_000L);
        return true;
    }
}
