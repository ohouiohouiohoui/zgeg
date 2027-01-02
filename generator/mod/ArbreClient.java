package archipel;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ftb.mods.ftbquests.client.ClientQuestFile;
import dev.ftb.mods.ftbquests.client.FTBQuestsKeyMappings;
import dev.ftb.mods.ftbquests.quest.task.CustomTask;
import net.minecraft.client.KeyMapping;
import org.lwjgl.glfw.GLFW;

final class ArbreClient {
    static void maxima(Maxima m) {
        if (ClientQuestFile.INSTANCE == null) return;
        for (int i = 0; i < m.ids().size(); i++) if (ClientQuestFile.INSTANCE.get(m.ids().get(i)) instanceof CustomTask t) t.setMaxProgress(m.max().get(i));
        ClientQuestFile.INSTANCE.refreshGui();
    }

    /** Touche J si le joueur n'en a pas choisi : FTB Quests n'en donne aucune. */
    static void touche() {
        KeyMapping k = FTBQuestsKeyMappings.KEY_QUESTS;
        if (!k.isUnbound()) return;
        k.setKey(InputConstants.Type.KEYSYM.getOrCreate(GLFW.GLFW_KEY_J));
        KeyMapping.resetMapping();
    }
}
