package archipel;

import com.mojang.blaze3d.platform.InputConstants;
import dev.ftb.mods.ftbquests.client.FTBQuestsKeyMappings;
import net.minecraft.client.KeyMapping;
import org.lwjgl.glfw.GLFW;

final class ArbreClient {
    /** Touche J si le joueur n'en a pas choisi : FTB Quests n'en donne aucune. */
    static void touche() {
        KeyMapping k = FTBQuestsKeyMappings.KEY_QUESTS;
        if (!k.isUnbound()) return;
        k.setKey(InputConstants.Type.KEYSYM.getOrCreate(GLFW.GLFW_KEY_J));
        KeyMapping.resetMapping();
    }
}
