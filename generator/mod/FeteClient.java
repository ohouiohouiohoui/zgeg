package archipel;

import it.unimi.dsi.fastutil.ints.IntList;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.client.gui.screens.inventory.tooltip.TooltipRenderUtil;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.FireworkExplosion;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;

/** Côté client seulement : survol de la ville en fin d'âge, feux d'artifice, bilan ; caisse commune en bas à gauche. */
public class FeteClient {
    static final int DUREE = 300, OUVERTURE[] = {20, 43, 67, 91, 115, 139, 163, 180}, TEINTES[] = {0xFF5555, 0x55FFFF, 0xFFFF55, 0xFF55FF, 0x55FF55, 0xFFAA00};
    static final Random R = new Random();
    static int caisse = -1, t = -1, attente;
    static Fete.Bilan bilan;
    static Entity camera;
    static String[] ages;

    static void init(IEventBus bus) {
        bus.addListener(FeteClient::tick);
        bus.addListener(FeteClient::dessiner);
        bus.addListener((RenderHandEvent e) -> { if (camera != null) e.setCanceled(true); });
        bus.addListener((RenderGuiLayerEvent.Pre e) -> { if (camera != null && !e.getName().equals(VanillaGuiLayers.TITLE)) e.setCanceled(true); });   // le tchat revient ensuite
        bus.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> { fin(); caisse = -1; });
    }

    static void lancer(Fete.Bilan b) { fin(); bilan = b; attente = 200; }

    static void fin() {
        Minecraft m = Minecraft.getInstance();
        if (camera != null && m.getCameraEntity() == camera) m.setCameraEntity(m.player);
        camera = null;
        bilan = null;
        t = -1;
    }

    static void tick(ClientTickEvent.Post e) {
        Minecraft m = Minecraft.getInstance();
        LocalPlayer p = m.player;
        if (bilan == null || p == null || m.level == null) return;
        if (t < 0) {                                                         // on attend que le joueur soit posé et n'ait rien d'ouvert
            boolean pose = p.onGround() || p.getAbilities().flying || p.isInWater() || p.isPassenger();
            if (m.screen != null || !pose && --attente > 0) return;
            t = 0;
            if (pose && !p.isDeadOrDying()) { camera = EntityType.ARMOR_STAND.create(m.level); placer(0); placer(0); m.setCameraEntity(camera); }
        }
        if (++t >= DUREE || t > 10 && (m.options.keyShift.isDown() || p.input.shiftKeyDown) || camera != null && (m.getCameraEntity() != camera || p.isDeadOrDying())) { fin(); return; }
        if (camera != null) placer(t);
        if (t % 7 == 0 && t < DUREE - 30) {
            double a = angle(t) + (R.nextDouble() - .5) * 1.1, r = 95 + R.nextInt(45);
            m.level.createFireworks(r * Math.cos(a), 95 + R.nextInt(28), r * Math.sin(a), 0, 0, 0,
                    List.of(new FireworkExplosion(FireworkExplosion.Shape.values()[R.nextInt(3)], IntList.of(TEINTES[R.nextInt(6)]), IntList.of(0xFFFFFF), R.nextBoolean(), true)));
        }
    }

    /** Du bout de la ville jusqu'à son monument, à l'est. */
    static double angle(int t) {
        double k = Math.min(1, t / (DUREE - 70.)), s = k * k * (3 - 2 * k);
        return -Math.toRadians(OUVERTURE[bilan.age() - 1]) * (1 - s);
    }

    static void placer(int t) {
        double a = angle(t), k = Math.min(1, t / (double) DUREE), r = 18 + 26 * k, y = 108 - 16 * k;
        double x = r * Math.cos(a), z = r * Math.sin(a), d = 144 - r;
        float yaw = (float) Math.toDegrees(a) - 90, pitch = (float) Math.toDegrees(Math.atan2(y - 74, d));
        camera.setOldPosAndRot();
        camera.setPos(x, y - camera.getEyeHeight(), z);
        camera.setYRot(yaw);
        camera.setXRot(pitch);
        camera.setYHeadRot(yaw);
        if (camera instanceof net.minecraft.world.entity.LivingEntity l && t == 0) l.yHeadRotO = yaw;
    }

    static String age(int i) {
        if (ages == null) try (var in = FeteClient.class.getResourceAsStream("/ages.txt")) { ages = new String(in.readAllBytes(), StandardCharsets.UTF_8).split("\n"); } catch (IOException x) { throw new RuntimeException(x); }
        return ages[i - 1];
    }

    static void dessiner(RenderGuiEvent.Post e) {
        Minecraft m = Minecraft.getInstance();
        GuiGraphics g = e.getGuiGraphics();
        if (m.options.hideGui || m.player == null) return;
        if (t < 0 || camera == null) {
            if (caisse < 0 || m.screen instanceof ChatScreen || m.getDebugOverlay().showDebugScreen()) return;
            g.renderItem(new ItemStack(Items.GOLD_INGOT), 4, g.guiHeight() - 20);
            m.font.drawInBatch8xOutline(Component.literal(Marche.nombre(caisse)).getVisualOrderText(), 23, g.guiHeight() - 16, 0xFFFFAA00, 0xFF000000, g.pose().last().pose(), g.bufferSource(), 0xF000F0);
            g.flush();
        }
        if (t < 0) return;
        List<String[]> l = new ArrayList<>(List.of(new String[]{"Temps", Fete.duree(bilan.temps())}, new String[]{"Plats vendus", Marche.nombre(bilan.plats())}, new String[]{"Couronnes gagnées", Marche.nombre(bilan.gains())}));
        ItemStack v = bilan.n() > 0 ? new ItemStack(Marche.item(bilan.vedette())) : ItemStack.EMPTY;
        if (!v.isEmpty()) l.add(new String[]{"Plat vedette", v.getHoverName().getString() + " ×" + Marche.nombre(bilan.n())});
        String titre = "Bilan : " + age(bilan.age()), passer = "Accroupis-toi pour passer";
        int w = Math.max(m.font.width(titre), m.font.width(passer));
        for (String[] s : l) w = Math.max(w, m.font.width(s[0]) + 14 + m.font.width(s[1]) + (s[0].equals("Plat vedette") ? 18 : 0));
        int h = 14 + l.size() * 12 + 12, x = (g.guiWidth() - w) / 2, y = g.guiHeight() - h - 14;
        TooltipRenderUtil.renderTooltipBackground(g, x, y, w, h, 0);
        g.drawString(m.font, titre, x, y + 1, 0xFFFF55, true);
        for (int i = 0; i < l.size(); i++) {
            String[] s = l.get(i);
            int yy = y + 15 + i * 12, vx = x + w - m.font.width(s[1]);
            g.drawString(m.font, s[0], x, yy, 0xAAAAAA, true);
            g.drawString(m.font, s[1], vx, yy, 0xFFFFFF, true);
            if (s[0].equals("Plat vedette")) g.renderItem(v, vx - 18, yy - 4);
        }
        g.drawString(m.font, passer, x, y + h - 9, 0x777777, true);
    }
}
