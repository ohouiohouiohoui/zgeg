package archipel;

import dev.isxander.controlify.Controlify;
import dev.isxander.controlify.controller.ControllerEntity;
import java.util.Comparator;
import java.util.List;

/** Chargée seulement avec Controlify : à chaque écran sa manette. */
class Manette {
    static int choix = -1;                                                   // -1 : selon le joueur, 0 : aucune, n : la n-ième

    static boolean premiere;                                                 // premier partage : l'aide des boutons cacherait la quête, on la masque une fois

    static List<ControllerEntity> branchees() {
        return Controlify.instance().getControllerManager().map(g -> g.getConnectedControllers().stream()
                .sorted(Comparator.comparingInt(c -> numero(c))).toList()).orElse(List.of());
    }

    /** Numéro donné par SDL dans l'ordre de branchement, le même dans tous les jeux ouverts. */
    static int numero(ControllerEntity c) { String s = c.info().ucid().toString().replaceAll("\\D", ""); return s.isEmpty() ? 0 : Integer.parseInt(s); }

    static LivreEcran livre(List<Integer> n) { return new LivreManette(n); }

    static void regler(boolean partage) {
        var g = Controlify.instance().config().getSettings().globalSettings();
        g.outOfFocusInput = partage;
        g.seenServers.add("127.0.0.1:" + Ecran.PORT);                        // pas d'avertissement sur son propre PC
        premiere |= partage && g.showSplitscreenAd;
        if (partage) g.showSplitscreenAd = false;
        g.virtualMouseScreens.add(LivreEcran.class);                         // les icônes du livre se visent au curseur
        enregistrer();
    }

    static void enregistrer() { Controlify.instance().config().markDirty(); Controlify.instance().config().saveIfDirty(); }

    /** Une seule manette : elle va au joueur 2, le joueur 1 garde le clavier. */
    static int rang(int joueur, int n) { return choix >= 0 ? choix : n == 1 ? (joueur == 2 ? 1 : 0) : joueur; }

    static void tick(int joueur) {
        List<ControllerEntity> l = branchees();
        int r = rang(joueur, l.size());
        ControllerEntity c = r > 0 && r <= l.size() ? l.get(r - 1) : null;
        if (Controlify.instance().getCurrentController().orElse(null) == c) return;
        if (c != null && premiere) { c.settings().generic.guide.showIngameGuide = false; enregistrer(); }
        Controlify.instance().setCurrentController(c, true);
    }

    static String suivante() {
        List<ControllerEntity> l = branchees();
        if (l.isEmpty()) return "Aucune manette branchée.";
        if (!Ecran.partage()) return "F7 d'abord : l'écran n'est pas partagé.";
        choix = (Math.min(rang(Ecran.place.joueur, l.size()), l.size()) + 1) % (l.size() + 1);
        return choix == 0 ? "Clavier et souris" : "Manette " + choix + " : " + l.get(choix - 1).name();
    }
}
