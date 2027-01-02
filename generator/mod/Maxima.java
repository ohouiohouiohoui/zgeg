package archipel;

import io.netty.buffer.ByteBuf;
import java.util.List;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Quantités demandées par les tâches de l'arbre, quand elles changent : FTB Quests ne les renvoie pas aux joueurs déjà connectés. */
record Maxima(List<Long> ids, List<Long> max) implements CustomPacketPayload {
    static final Type<Maxima> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("archipel", "maxima"));
    static final StreamCodec<ByteBuf, Maxima> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_LONG.apply(ByteBufCodecs.list()), Maxima::ids, ByteBufCodecs.VAR_LONG.apply(ByteBufCodecs.list()), Maxima::max, Maxima::new);

    @Override public Type<Maxima> type() { return TYPE; }
}
