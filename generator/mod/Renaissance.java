package archipel;

import java.io.DataInputStream;
import java.io.IOException;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * La mer reprend la ville, chunk après chunk, de l'ouest vers le quai. Colonnes et blocs concernés : effacement.bin (écrit par generator/pack.py).
 * Près de l'île (PRES), seuls les blocs de la ville sont retirés : ce que le joueur a bâti reste.
 */
public class Renaissance {
    static final int N = 216, C = 2 * N + 1, SOL = 63, PRES = 92, AVANCE = 24, DRAPEAUX = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;
    static byte[] masque;
    static Map<Long, List<BlockPos>> pres;
    static List<ChunkPos> file;                                              // null : rien à effacer
    static int fait, charge, patience;
    static final Deque<ChunkPos> forces = new ArrayDeque<>();

    static void lire() {
        if (masque != null) return;
        try (DataInputStream in = new DataInputStream(new java.io.BufferedInputStream(Renaissance.class.getResourceAsStream("/effacement.bin")))) {
            byte[] m = in.readNBytes(C * C);
            pres = new HashMap<>();
            for (int n = in.readInt(); n > 0; n--) { BlockPos p = new BlockPos(in.readShort(), SOL + in.readShort(), in.readShort()); pres.computeIfAbsent(ChunkPos.asLong(p), k -> new ArrayList<>()).add(p); }
            masque = m;
        } catch (IOException e) { throw new RuntimeException(e); }
    }

    static boolean ville(int x, int z) { return Math.abs(x) <= N && Math.abs(z) <= N && masque[(x + N) * C + z + N] != 0; }

    static void commande(MinecraftServer s, String c) { s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c); }

    static void effacer(MinecraftServer s) {
        lire();
        liberer(s.overworld());
        List<ChunkPos> l = new ArrayList<>();
        for (int cx = -N >> 4; cx <= N >> 4; cx++) for (int cz = -N >> 4; cz <= N >> 4; cz++) {
            boolean oui = false;
            for (int i = 0; i < 256 && !oui; i++) oui = ville(cx * 16 + (i & 15), cz * 16 + (i >> 4));
            if (oui) l.add(new ChunkPos(cx, cz));
        }
        l.sort(Comparator.comparingDouble(c -> -Math.abs(Math.atan2(c.getMiddleBlockZ(), c.getMiddleBlockX()))));
        fait = charge = patience = 0;
        file = l;
    }

    static void liberer(ServerLevel w) { while (!forces.isEmpty()) { ChunkPos c = forces.poll(); w.setChunkForced(c.x, c.z, false); } }

    static void demarre(ServerStartedEvent e) { if (Fete.score(e.getServer().getScoreboard(), "#efface", "arc") == 1) commande(e.getServer(), "function archipel:renaissance/reprendre"); else commande(e.getServer(), "function archipel:renaissance/refonte"); }

    static void arret(ServerStoppedEvent e) { file = null; forces.clear(); Marche.votes.clear(); Fete.caisse = -1; Mine.arret(); Cadence.machines = new java.util.IdentityHashMap<>(); }

    static void tick(ServerTickEvent.Post e) {
        if (file == null) return;
        MinecraftServer s = e.getServer();
        ServerLevel w = s.overworld();
        for (; charge < file.size() && charge < fait + AVANCE; charge++) {
            ChunkPos c = file.get(charge);
            if (w.setChunkForced(c.x, c.z, true)) forces.add(c);
        }
        long debut = System.nanoTime();
        while (fait < file.size() && System.nanoTime() - debut < 20_000_000L) {
            ChunkPos c = file.get(fait);
            LevelChunk k = w.getChunkSource().getChunkNow(c.x, c.z);
            if (k == null || !w.areEntitiesLoaded(c.toLong()) && patience < 100) { patience++; break; }
            patience = 0;
            vider(w, k);
            if (forces.contains(c)) { forces.remove(c); w.setChunkForced(c.x, c.z, false); }
            fait++;
        }
        if (s.getTickCount() % 10 == 0) for (ServerPlayer p : s.getPlayerList().getPlayers()) p.displayClientMessage(Component.literal("La mer reprend la ville : " + 100 * fait / file.size() + " %").withStyle(ChatFormatting.AQUA), true);
        if (fait < file.size()) return;
        file = null;
        commande(s, "function archipel:renaissance/rebatir");
    }

    static void vider(ServerLevel w, LevelChunk k) {
        ChunkPos c = k.getPos();
        BlockState eau = Blocks.WATER.defaultBlockState(), air = Blocks.AIR.defaultBlockState();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (Entity e : w.getEntities((Entity) null, new AABB(c.getMinBlockX(), SOL - 8, c.getMinBlockZ(), c.getMaxBlockX() + 1, SOL + 120, c.getMaxBlockZ() + 1), e -> e.getTags().contains("arc.hab") || e.getTags().contains("arc.drone"))) e.discard();
        for (BlockPos q : pres.getOrDefault(c.toLong(), List.of())) w.setBlock(q, air, DRAPEAUX);
        for (int x = c.getMinBlockX(); x <= c.getMaxBlockX(); x++) for (int z = c.getMinBlockZ(); z <= c.getMaxBlockZ(); z++) {
            if (!ville(x, z)) continue;
            boolean proche = x * x + z * z <= PRES * PRES;
            for (int y = proche ? SOL - 1 : k.getHeight(Heightmap.Types.WORLD_SURFACE, x, z); y >= SOL - 4; y--) {
                BlockState b = k.getBlockState(p.set(x, y, z)), n = y < SOL ? eau : air;
                if (b == n || b.isAir() && y >= SOL || proche && !(b.is(Blocks.DIRT) || b.is(Blocks.STONE) || b.is(Blocks.SAND) || b.is(Blocks.GRASS_BLOCK))) continue;
                w.setBlock(p, n, DRAPEAUX);
            }
            if (k.getBlockState(p.set(x, SOL - 5, z)).is(Blocks.STONE)) w.setBlock(p, Blocks.SAND.defaultBlockState(), DRAPEAUX);
        }
    }
}
