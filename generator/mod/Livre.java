package archipel;

import io.netty.buffer.ByteBuf;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.scores.Objective;
import net.minecraft.world.scores.ReadOnlyScoreInfo;
import net.minecraft.world.scores.ScoreHolder;
import net.minecraft.world.scores.Scoreboard;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** Livre de recettes : au clic droit, le serveur envoie les ventes et le client ouvre la double page (LivreEcran). Fiches dans livre.txt. */
public class Livre {
    record Fiche(String id, int prix, int seuil, int donne, String methode, String[] machines, String[] etapes, int ville) {}

    /** Ventes et goûts de chaque fiche, dans l'ordre de livre.txt. */
    record Ventes(List<Integer> n, List<Integer> g) implements CustomPacketPayload {
        static final Type<Ventes> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("archipel", "livre"));
        static final StreamCodec<ByteBuf, Ventes> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list()), Ventes::n, ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list()), Ventes::g, Ventes::new);
        @Override public Type<Ventes> type() { return TYPE; }
    }

    static List<Fiche> fiches;

    static List<Fiche> fiches() {
        if (fiches != null) return fiches;
        List<Fiche> out = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(Livre.class.getResourceAsStream("/livre.txt"), StandardCharsets.UTF_8))) {
            for (String l; (l = in.readLine()) != null; ) {
                String[] f = l.split(";");
                out.add(new Fiche(f[0], Integer.parseInt(f[1]), Integer.parseInt(f[2]), Integer.parseInt(f[3]), f[4], f[5].split(","), f[6].split(","), Integer.parseInt(f[7])));
            }
        } catch (IOException e) { throw new RuntimeException(e); }
        return fiches = out;
    }

    static void reseau(RegisterPayloadHandlersEvent e) {
        e.registrar("1").playToClient(Maxima.TYPE, Maxima.CODEC, (v, c) -> c.enqueueWork(() -> { if (net.neoforged.fml.ModList.get().isLoaded("ftbquests")) ArbreClient.maxima(v); }));
        e.registrar("1").playToClient(Ventes.TYPE, Ventes.CODEC, (v, c) -> c.enqueueWork(() -> LivreEcran.ouvrir(v)));
    }

    static void ouvrir(PlayerInteractEvent.RightClickItem e) {
        if (!e.getItemStack().getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).contains("archipel_livre")) return;
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        Scoreboard b = p.server.getScoreboard();
        Objective o = b.getObjective("arc.v");
        PacketDistributor.sendToPlayer(p, new Ventes(fiches().stream().map(f -> {
            ReadOnlyScoreInfo i = o == null ? null : b.getPlayerScoreInfo(ScoreHolder.forNameOnly("#" + f.id), o);
            return i == null ? 0 : Math.max(0, i.value());
        }).toList(), Ville.gouts(b)));
    }
}
