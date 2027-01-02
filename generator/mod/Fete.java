package archipel;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import io.netty.buffer.ByteBuf;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.scores.Objective;
import net.minecraft.world.scores.ScoreHolder;
import net.minecraft.world.scores.Scoreboard;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** Fin d'un âge : le serveur dresse le bilan, chaque client montre la ville (FeteClient). Envoie aussi la caisse commune, affichée en bas à gauche. */
public class Fete {
    /** Âge terminé (1 à 8), secondes, plats vendus, couronnes gagnées, plat vedette et son nombre. */
    record Bilan(int age, int temps, int plats, int gains, String vedette, int n) implements CustomPacketPayload {
        static final Type<Bilan> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("archipel", "fete"));
        static final StreamCodec<ByteBuf, Bilan> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Bilan::age, ByteBufCodecs.VAR_INT, Bilan::temps, ByteBufCodecs.VAR_INT, Bilan::plats,
                ByteBufCodecs.VAR_INT, Bilan::gains, ByteBufCodecs.STRING_UTF8, Bilan::vedette, ByteBufCodecs.VAR_INT, Bilan::n, Bilan::new);
        @Override public Type<Bilan> type() { return TYPE; }
    }

    record Caisse(int n) implements CustomPacketPayload {
        static final Type<Caisse> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("archipel", "caisse"));
        static final StreamCodec<ByteBuf, Caisse> CODEC = ByteBufCodecs.VAR_INT.map(Caisse::new, Caisse::n);
        @Override public Type<Caisse> type() { return TYPE; }
    }

    static int caisse = -1;

    static void reseau(RegisterPayloadHandlersEvent e) {
        e.registrar("1").playToClient(Bilan.TYPE, Bilan.CODEC, (b, c) -> c.enqueueWork(() -> FeteClient.lancer(b)))
                .playToClient(Caisse.TYPE, Caisse.CODEC, (b, c) -> c.enqueueWork(() -> FeteClient.caisse = b.n));
    }

    static void commandes(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("archipel").requires(s -> s.hasPermission(2))
                .then(Commands.literal("fete").then(Commands.argument("age", IntegerArgumentType.integer(1, 8)).executes(c -> { bilan(c.getSource().getServer(), IntegerArgumentType.getInteger(c, "age")); return 1; })))
                .then(Commands.literal("gouts").executes(c -> { Ville.minute(c.getSource().getServer()); return 1; }))
                .then(Commands.literal("mine").executes(c -> { Mine.ouvrir(c.getSource().getServer()); return 1; })
                    .then(Commands.literal("phare").executes(c -> { Mine.reveler(c.getSource().getServer(), Mine.PHARE); return 1; })))
                .then(Commands.literal("joueurs").executes(c -> { Joueurs.ajuster(c.getSource().getServer()); return 1; }))
                .then(Commands.literal("envie").executes(c -> { Ville.envie(c.getSource().getServer()); return 1; }))
                .then(Commands.literal("vestige").executes(c -> { Ville.vestige(c.getSource().getServer()); return 1; }))
                .then(Commands.literal("batir").then(Commands.argument("etape", StringArgumentType.word()).then(Commands.argument("tranche", IntegerArgumentType.integer(0)).executes(c -> Cite.batir(c.getSource().getServer().overworld(), StringArgumentType.getString(c, "etape"), IntegerArgumentType.getInteger(c, "tranche"))))))
                .then(Commands.literal("effacer").executes(c -> { Renaissance.effacer(c.getSource().getServer()); return 1; })));
    }

    static int score(Scoreboard b, String nom, String obj) {
        Objective o = b.getObjective(obj);
        var i = o == null ? null : b.getPlayerScoreInfo(ScoreHolder.forNameOnly(nom), o);
        return i == null ? 0 : i.value();
    }

    static void tick(ServerTickEvent.Post e) {
        if (e.getServer().getTickCount() % 5 != 0) return;
        Scoreboard b = e.getServer().getScoreboard();
        int n = score(b, "#pret", "arc") == 0 ? -1 : Math.max(0, score(b, "#coins", "arc"));
        if (n == caisse || n < 0) return;
        caisse = n;
        PacketDistributor.sendToAllPlayers(new Caisse(n));
    }

    static void arrivee(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) PacketDistributor.sendToPlayer(p, new Caisse(Math.max(0, score(p.server.getScoreboard(), "#coins", "arc"))));
    }

    static String duree(int s) { return s >= 3600 ? s / 3600 + " h " + String.format("%02d", s / 60 % 60) : s >= 60 ? s / 60 + " min" : s + " s"; }

    static void bilan(MinecraftServer server, int age) {
        Scoreboard b = server.getScoreboard();
        String vedette = "";
        int n = 0;
        long mieux = 0;
        for (Livre.Fiche f : Livre.fiches()) {                               // plat vedette : celui qui a le plus rapporté
            if (f.seuil() == 0) continue;
            int k = score(b, "#" + f.id(), "arc.v") - score(b, "#" + f.id(), "arc.a");
            if ((long) k * f.prix() > mieux) { mieux = (long) k * f.prix(); vedette = f.id(); n = k; }
        }
        Bilan r = new Bilan(age, score(b, "#tage", "arc"), Math.max(0, score(b, "#vage", "arc")), Math.max(0, score(b, "#gage", "arc")), vedette, n);
        PacketDistributor.sendToAllPlayers(r);
        MutableComponent t = Component.literal("Bilan de l’âge : ").withStyle(ChatFormatting.GOLD).append(Component.literal(duree(r.temps) + ", " + Marche.nombre(r.plats) + " plats vendus, " + Marche.nombre(r.gains) + " couronnes gagnées").withStyle(ChatFormatting.GRAY));
        if (n > 0) t.append(Component.literal(". Plat vedette : ").withStyle(ChatFormatting.GRAY)).append(new ItemStack(Marche.item(vedette)).getHoverName().copy().withStyle(ChatFormatting.YELLOW)).append(Component.literal(" ×" + Marche.nombre(n)).withStyle(ChatFormatting.GRAY));
        server.getPlayerList().broadcastSystemMessage(t, false);
        Ville.imiter(server, age, r.temps);
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), "function archipel:elan/bilan");
    }
}
