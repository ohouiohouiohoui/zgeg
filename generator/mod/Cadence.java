package archipel;

import com.simibubi.create.content.fluids.spout.SpoutBlockEntity;
import com.simibubi.create.content.kinetics.crafter.MechanicalCrafterBlockEntity;
import com.simibubi.create.content.kinetics.crusher.CrushingWheelControllerBlockEntity;
import com.simibubi.create.content.kinetics.deployer.DeployerBlockEntity;
import com.simibubi.create.content.kinetics.fan.EncasedFanBlockEntity;
import com.simibubi.create.content.kinetics.millstone.MillstoneBlockEntity;
import com.simibubi.create.content.kinetics.press.MechanicalPressBlockEntity;
import com.simibubi.create.content.kinetics.press.PressingBehaviour;
import com.simibubi.create.content.kinetics.mixer.MechanicalMixerBlockEntity;
import com.simibubi.create.content.kinetics.saw.SawBlockEntity;
import com.simibubi.create.foundation.blockEntity.SmartBlockEntity;
import java.lang.reflect.Field;
import java.util.IdentityHashMap;
import java.util.Map;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Main-d'œuvre : les machines Create de l'île reçoivent des tours en plus, PART % par niveau.
 * Un tapis ne regarde une presse, un bec ou un déployeur qu'à un tour précis de leur cycle : ce tour-là n'est jamais sauté, l'avance attend le suivant.
 */
public class Cadence {
    static final int R = 78, PART = 10, AVANCE = 300;                         // PART : voir content.OUVRIERS
    static final Field MINUTEUR = champ("timer"), ETAT = champ("state");
    static Map<SmartBlockEntity, int[]> machines = new IdentityHashMap<>();   // avance de chacune, en centièmes de tour

    static Field champ(String n) {
        try { Field f = DeployerBlockEntity.class.getDeclaredField(n); f.setAccessible(true); return f; } catch (ReflectiveOperationException e) { throw new RuntimeException(e); }
    }

    static boolean machine(BlockEntity b) {
        return b instanceof MechanicalPressBlockEntity || b instanceof MechanicalMixerBlockEntity || b instanceof DeployerBlockEntity || b instanceof SpoutBlockEntity || b instanceof SawBlockEntity || b instanceof MillstoneBlockEntity
                || b instanceof MechanicalCrafterBlockEntity || b instanceof CrushingWheelControllerBlockEntity || b instanceof EncasedFanBlockEntity;
    }

    static void recenser(ServerLevel w) {
        Map<SmartBlockEntity, int[]> l = new IdentityHashMap<>();
        for (int x = -R >> 4; x <= R >> 4; x++) for (int z = -R >> 4; z <= R >> 4; z++) {
            LevelChunk c = w.getChunkSource().getChunkNow(x, z);
            if (c != null) for (BlockEntity b : c.getBlockEntities().values())
                if (machine(b) && Math.abs(b.getBlockPos().getX()) <= R && Math.abs(b.getBlockPos().getZ()) <= R) { int[] a = machines.get(b); l.put((SmartBlockEntity) b, a == null ? new int[1] : a); }
        }
        machines = l;
    }

    /** Faux quand le tour suivant ferait arriver la machine à l'instant que son tapis guette, ou l'en ferait partir. */
    static boolean libre(SmartBlockEntity b) {
        if (b instanceof MechanicalPressBlockEntity p) {
            PressingBehaviour c = p.pressingBehaviour;
            int demi = PressingBehaviour.CYCLE / 2;
            return !c.running || c.runningTicks > demi || c.runningTicks + c.getRunningTickSpeed() < demi;
        }
        if (b instanceof SpoutBlockEntity s) return s.processingTicks > 6 || s.processingTicks >= 0 && s.processingTicks < 5;
        if (b instanceof DeployerBlockEntity) try {
            int t = MINUTEUR.getInt(b);
            return t > 0 && !(t == 1000 && ((Enum<?>) ETAT.get(b)).name().equals("RETRACTING"));
        } catch (IllegalAccessException e) { throw new RuntimeException(e); }
        return true;
    }

    static void tick(ServerTickEvent.Post e) {
        ServerLevel w = e.getServer().overworld();
        int n = Fete.score(e.getServer().getScoreboard(), "#b5", "arc");
        if (n < 1 || !w.tickRateManager().runsNormally()) { if (!machines.isEmpty()) machines = new IdentityHashMap<>(); return; }
        if (e.getServer().getTickCount() % 40 == 0) recenser(w);
        for (var m : machines.entrySet()) {
            SmartBlockEntity b = m.getKey();
            int[] a = m.getValue();
            if (b.isRemoved() || !w.shouldTickBlocksAt(b.getBlockPos())) continue;
            a[0] = Math.min(AVANCE, a[0] + PART * n);
            for (int k = 0; k < 2 && a[0] >= 100 && !b.isRemoved() && libre(b); k++) { a[0] -= 100; b.tick(); }
        }
    }
}
