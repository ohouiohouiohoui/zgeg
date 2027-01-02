package archipel;

import com.mojang.blaze3d.platform.Window;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.toasts.SystemToast;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.DisconnectedScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.minecraft.network.chat.Component;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import org.lwjgl.glfw.GLFW;

/** Écran partagé : deux à quatre jeux ouverts sur le même PC se rangent côte à côte, se rejoignent seuls et prennent chacun leur manette. */
public class Ecran {
    /** Joueur, puis place dans l'écran en demis : x, y, largeur, hauteur. */
    enum Place {
        ENTIER("Écran entier", 0, 0, 0, 2, 2), GAUCHE("Moitié gauche", 1, 0, 0, 1, 2), DROITE("Moitié droite", 2, 1, 0, 1, 2),
        ECRAN_1("Écran 1", 1, 0, 0, 2, 2), ECRAN_2("Écran 2", 2, 0, 0, 2, 2), HAUT("Moitié haute", 1, 0, 0, 2, 1), BAS("Moitié basse", 2, 0, 1, 2, 1),
        HAUT_GAUCHE("Quart haut gauche", 1, 0, 0, 1, 1), HAUT_DROITE("Quart haut droit", 2, 1, 0, 1, 1), BAS_GAUCHE("Quart bas gauche", 3, 0, 1, 1, 1), BAS_DROITE("Quart bas droit", 4, 1, 1, 1, 1);
        /** Un écran entier par joueur. */
        boolean seul() { return this == ECRAN_1 || this == ECRAN_2; }
        final String nom; final int joueur, x, y, l, h;
        Place(String nom, int joueur, int x, int y, int l, int h) { this.nom = nom; this.joueur = joueur; this.x = x; this.y = y; this.l = l; this.h = h; }
    }

    static final int PORT = 25585;
    static final KeyMapping PLACE = new KeyMapping("key.archipel.ecran", GLFW.GLFW_KEY_F7, "itemGroup.archipel"), MANETTE = new KeyMapping("key.archipel.manette", GLFW.GLFW_KEY_F8, "itemGroup.archipel");
    static final boolean CONTROLIFY = ModList.get().isLoaded("controlify"), DYNAMIC_FPS = ModList.get().isLoaded("dynamic_fps");
    static Place place = Place.ENTIER;
    static boolean pose, rejoint;
    static volatile int hote;                                                // 0 fermé, 1 ouvert, 2 recherche en cours
    static int t, avant[];

    static void init(IEventBus mod, IEventBus bus) {
        try { place = Place.valueOf(Files.readString(fichier()).trim()); } catch (IOException | IllegalArgumentException e) { place = Place.ENTIER; }
        mod.addListener((RegisterKeyMappingsEvent e) -> { e.register(PLACE); if (CONTROLIFY) e.register(MANETTE); });
        bus.addListener(Ecran::touche);
        bus.addListener(Ecran::tick);
        if (ModList.get().isLoaded("ftbquests")) bus.addListener((ScreenEvent.Opening e) -> { if (e.getNewScreen() instanceof net.minecraft.client.gui.screens.TitleScreen) ArbreClient.touche(); });
        bus.addListener((ScreenEvent.Render.Post e) -> {
            if (place.joueur > 1 && !rejoint && attend(e.getScreen()))
                e.getGuiGraphics().drawCenteredString(Minecraft.getInstance().font, "Joueur " + place.joueur + " : en attente du monde du joueur 1", e.getScreen().width / 2, e.getScreen().height / 4 + 6, 0xFFFF55);
        });
    }

    /** Menu principal, ou monde du joueur 1 refermé. */
    static boolean attend(Screen s) { return s instanceof TitleScreen || s instanceof DisconnectedScreen; }

    static Path fichier() { return FMLPaths.CONFIGDIR.get().resolve("archipel-ecran.txt"); }

    /** Vrai si plusieurs jeux partagent ce PC. */
    public static boolean partage() { return place != Place.ENTIER; }

    static void touche(InputEvent.Key e) {
        Minecraft m = Minecraft.getInstance();
        if (e.getAction() != GLFW.GLFW_PRESS || m.screen != null && m.screen.getFocused() instanceof net.minecraft.client.gui.components.EditBox) return;
        if (PLACE.matches(e.getKey(), e.getScanCode())) {
            Place[] l = Place.values();
            if (!partage()) retenir(m);
            place = (e.getModifiers() & GLFW.GLFW_MOD_SHIFT) != 0 ? Place.ENTIER : l[(place.ordinal() + 1) % l.length];
            while (place.seul() && ecrans() < 2) place = l[place.ordinal() + 1];
            try { Files.writeString(fichier(), place.name()); } catch (IOException x) { throw new RuntimeException(x); }
            rejoint = false;
            placer(m);
            message(place.nom, partage() ? "Joueur " + place.joueur + ". F7 : changer, Maj + F7 : écran entier." : "F7 pour partager l'écran.");
        } else if (CONTROLIFY && MANETTE.matches(e.getKey(), e.getScanCode())) message("Manette", Manette.suivante());
    }

    static void message(String titre, String texte) { SystemToast.addOrUpdate(Minecraft.getInstance().getToasts(), SystemToast.SystemToastId.PERIODIC_NOTIFICATION, Component.literal(titre), Component.literal(texte)); }

    static int ecrans() { var b = GLFW.glfwGetMonitors(); return b == null ? 0 : b.limit(); }

    /** La fenêtre d'origine, pour y revenir. */
    static void retenir(Minecraft m) {
        if (m.getWindow().isFullscreen()) return;
        int[] x = {0}, y = {0}, l = {0}, h = {0};
        GLFW.glfwGetWindowPos(m.getWindow().getWindow(), x, y);
        GLFW.glfwGetWindowSize(m.getWindow().getWindow(), l, h);
        avant = new int[]{x[0], y[0], l[0], h[0]};
    }

    static void placer(Minecraft m) {
        Window f = m.getWindow();
        long w = f.getWindow();
        if (f.isFullscreen()) { if (!partage()) return; f.toggleFullScreen(); }
        int[] x = {0}, y = {0}, l = {0}, h = {0};
        if (!partage()) {
            if (avant == null) avant = new int[]{60, 60, 1280, 720};
            GLFW.glfwSetWindowAttrib(w, GLFW.GLFW_DECORATED, GLFW.GLFW_TRUE);
            GLFW.glfwSetWindowPos(w, avant[0], avant[1]);
            GLFW.glfwSetWindowSize(w, avant[2], avant[3]);
            avant = null;
        } else {
            Place p = place.seul() && ecrans() < 2 ? (place == Place.ECRAN_1 ? Place.GAUCHE : Place.DROITE) : place;   // second écran débranché
            if (p.seul()) {
                long e = GLFW.glfwGetMonitors().get(p.joueur - 1);           // l'écran principal d'abord
                GLFW.glfwGetMonitorPos(e, x, y);
                l[0] = GLFW.glfwGetVideoMode(e).width();
                h[0] = GLFW.glfwGetVideoMode(e).height();
            } else GLFW.glfwGetMonitorWorkarea(f.findBestMonitor().getMonitor(), x, y, l, h);
            GLFW.glfwRestoreWindow(w);
            GLFW.glfwSetWindowAttrib(w, GLFW.GLFW_DECORATED, GLFW.GLFW_FALSE);
            GLFW.glfwSetWindowPos(w, x[0] + p.x * l[0] / 2, y[0] + p.y * h[0] / 2);
            GLFW.glfwSetWindowSize(w, p.l * l[0] / 2, p.h * h[0] / 2);
        }
        if (DYNAMIC_FPS) Fluide.regler(!partage());
        if (CONTROLIFY) Manette.regler(partage());
    }

    static void tick(ClientTickEvent.Post e) {
        Minecraft m = Minecraft.getInstance();
        if (m.getOverlay() != null) return;
        if (!pose) { if (partage()) placer(m); else if (CONTROLIFY) Manette.regler(false); pose = true; }
        if (!partage()) return;
        m.options.pauseOnLostFocus = false;                                  // l'autre fenêtre a le clavier
        if (CONTROLIFY) Manette.tick(place.joueur);
        if (++t % 20 != 0) return;
        var s = m.getSingleplayerServer();
        if (place.joueur == 1) {
            if (s != null && m.player != null && !s.isPublished()) message("Écran partagé", s.publishServer(null, false, PORT) ? "Le joueur 2 peut arriver." : "Le port " + PORT + " est déjà pris.");
            return;
        }
        if (hote == 1 && attend(m.screen) && !rejoint) {
            rejoint = true;
            String a = "127.0.0.1:" + PORT;
            ConnectScreen.startConnecting(new TitleScreen(), m, ServerAddress.parseString(a), new ServerData("Archipel", a, ServerData.Type.OTHER), false, null);
        } else if (m.level == null && hote != 2 && t % 60 == 0) {
            hote = 2;
            Thread.ofVirtual().start(() -> {
                boolean ok = false;
                try (Socket c = new Socket()) { c.connect(new InetSocketAddress("127.0.0.1", PORT), 500); ok = true; } catch (IOException x) { /* pas encore ouvert */ }
                if (!ok) rejoint = false;                                    // le monde s'est fermé : on rejoindra le suivant
                hote = ok ? 1 : 0;
            });
        }
    }

    /** Dynamic FPS ralentit les fenêtres sans clavier : à couper quand elles servent toutes. */
    static class Fluide {
        static void regler(boolean actif) { dynamic_fps.impl.config.DynamicFPSConfig.INSTANCE.setEnabled(actif); }
    }
}
