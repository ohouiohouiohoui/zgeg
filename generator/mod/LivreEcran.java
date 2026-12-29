package archipel;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.PageButton;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;

/** Double page : à gauche les plats en icônes, à droite la recette du plat choisi. Texture, flèches et infobulles du jeu. */
public class LivreEcran extends Screen {
    static final ResourceLocation LIVRE = ResourceLocation.withDefaultNamespace("textures/gui/book.png");
    static final int PL = 146, PH = 180, MARGE = 16, COL = 6, PAS = 19, LIGNES = 6, NOIR = 0xFF000000, GRIS = 0xFF7A6E5C, OR = 0xFF9A6A00, VERT = 0xFF2E7D1E;
    /** Liquide → icône, façon de l'obtenir. */
    static final Map<String, String[]> LIQUIDES = Map.of("Eau", new String[]{"minecraft:water_bucket", "Une pompe dans la mer suffit"}, "Lait", new String[]{"minecraft:milk_bucket", "Mélangeur : riz + 1 000 mB d’eau"},
            "Miel", new String[]{"create:honey_bucket", "Mélangeur chauffé : 2 sucres + 500 mB d’eau"}, "Chocolat", new String[]{"create:chocolate_bucket", "Mélangeur chauffé : sucre + cacao + 250 mB de lait"},
            "Thé", new String[]{"create:builders_tea", "Mélangeur chauffé : feuilles + 250 mB d’eau + 250 mB de lait"}, "Huile", new String[]{"createaddition:seed_oil_bucket", "Presse sur bassin : graines de blé"});
    record Zone(int x, int y, int c, Livre.Fiche vers, List<Component> bulle) {}
    record Feuille(String titre, List<Livre.Fiche> fiches) {}

    static Livre.Fiche choix;                                                // le livre se rouvre où on l'a laissé
    static int feuille;
    final Map<String, Integer> ventes = new HashMap<>();
    final Map<String, Integer> gouts = new HashMap<>();                       // millièmes, + Ville.COPIE si la ville le cuisine
    final Map<String, Livre.Fiche> index = new HashMap<>();
    final List<Feuille> feuilles = new ArrayList<>();
    final Deque<Livre.Fiche> retour = new ArrayDeque<>();
    final List<Zone> zones = new ArrayList<>();
    final List<Livre.Fiche> envies;                                          // les cinq envies les plus rentables parmi les plats déjà vendus
    final int plats, vendus;
    int gx, dx, y0;
    PageButton avant, apres;
    Button precedent;

    static void ouvrir(Livre.Ventes n) {
        Minecraft.getInstance().setScreen(Ecran.CONTROLIFY ? Manette.livre(n) : new LivreEcran(n));
        son();
    }

    static void son() { Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1)); }

    LivreEcran(Livre.Ventes v) {
        super(Component.literal("Livre de recettes"));
        List<Livre.Fiche> l = Livre.fiches();
        for (int i = 0; i < l.size(); i++) { index.put(l.get(i).id(), l.get(i)); ventes.put(l.get(i).id(), i < v.n().size() ? v.n().get(i) : 0); gouts.put(l.get(i).id(), i < v.g().size() ? v.g().get(i) : 1000); }
        List<Livre.Fiche> p = l.stream().filter(f -> f.seuil() > 0).toList(), q = l.stream().filter(f -> f.seuil() == 0).toList();
        plats = p.size();
        vendus = (int) p.stream().filter(f -> ventes.get(f.id()) > 0).count();
        envies = p.stream().filter(f -> ventes.get(f.id()) > 0 && gout(f) >= 1100).sorted(java.util.Comparator.comparingLong(f -> -(long) f.prix() * palier(f) * gout(f))).limit(5).toList();
        ranger("Les plats", p.stream().filter(f -> f.ville() == 0).toList());
        List<Livre.Fiche> r = p.stream().filter(f -> f.ville() > 0).toList();
        feuilles.add(new Feuille("Les villes d’après", java.util.stream.IntStream.range(0, r.size()).mapToObj(i -> r.get(i % COL * 4 + i / COL)).toList()));   // une colonne par ville
        ranger("Préparations", q);
        feuille = Math.min(feuille, feuilles.size() - 1);
    }

    void ranger(String titre, List<Livre.Fiche> l) {
        int k = COL * LIGNES, n = (l.size() + k - 1) / k;
        for (int i = 0; i < n; i++) feuilles.add(new Feuille(n > 1 ? titre + " " + (i + 1) + "/" + n : titre, l.subList(i * k, Math.min(l.size(), i * k + k))));
    }

    @Override
    protected void init() {
        y0 = Math.max(2, (height - PH - 24) / 2);
        gx = width / 2 - PL;
        dx = width / 2;
        avant = addRenderableWidget(new PageButton(gx + 18, y0 + 156, false, b -> tourner(-1), true));
        apres = addRenderableWidget(new PageButton(gx + PL - 18 - 23, y0 + 156, true, b -> tourner(1), true));
        precedent = addRenderableWidget(new PageButton(dx + 18, y0 + 156, false, b -> { choix = retour.isEmpty() ? null : retour.pop(); boutons(); }, true));
        addRenderableWidget(Button.builder(CommonComponents.GUI_DONE, b -> onClose()).bounds(width / 2 - 100, y0 + PH + 3, 200, 20).build());
        boutons();
    }

    void boutons() {
        avant.visible = feuille > 0;
        apres.visible = feuille < feuilles.size() - 1;
        precedent.visible = choix != null;
    }

    void tourner(int d) { feuille = Math.clamp(feuille + d, 0, feuilles.size() - 1); boutons(); }

    void choisir(Livre.Fiche f) {
        if (f == choix) return;
        if (choix != null) retour.push(choix);
        choix = f;
        son();
        boutons();
    }

    @Override public boolean isPauseScreen() { return false; }

    @Override
    public boolean mouseClicked(double x, double y, int bouton) {
        if (super.mouseClicked(x, y, bouton)) return true;
        for (Zone z : zones) if (bouton == 0 && z.vers != null && dans(z, x, y)) { choisir(z.vers); return true; }
        return false;
    }

    @Override
    public boolean mouseScrolled(double x, double y, double h, double v) { int f = feuille; tourner(v > 0 ? -1 : 1); if (f != feuille) son(); return true; }

    @Override
    public boolean keyPressed(int k, int s, int m) {
        if (k == 266 || k == 267) { mouseScrolled(0, 0, 0, k == 266 ? 1 : -1); return true; }   // Page préc. / suiv.
        if (super.keyPressed(k, s, m)) return true;
        if (minecraft.options.keyInventory.matches(k, s)) { onClose(); return true; }
        return false;
    }

    static boolean dans(Zone z, double x, double y) { return x >= z.x - 1 && x < z.x + z.c + 1 && y >= z.y - 1 && y < z.y + z.c + 1; }

    @Override
    public void renderBackground(GuiGraphics g, int mx, int my, float t) {
        super.renderBackground(g, mx, my, t);
        g.blit(LIVRE, gx, y0, PL, PH, 166, 1, -PL, PH, 256, 256);            // page de gauche : la même, en miroir
        g.blit(LIVRE, dx, y0, PL, PH, 20, 1, PL, PH, 256, 256);
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float t) {
        super.render(g, mx, my, t);
        zones.clear();
        Feuille f = feuilles.get(feuille);
        int x = gx + MARGE, y = y0 + 14;
        g.drawString(font, Component.literal(f.titre).withStyle(ChatFormatting.BOLD), x, y, NOIR, false);
        for (int i = 0; i < f.fiches.size(); i++) {
            Livre.Fiche r = f.fiches.get(i);
            int ix = x + 1 + i % COL * PAS, iy = y + 15 + i / COL * PAS;
            if (r == choix) cadre(g, ix, iy);
            icone(g, r.id(), ix, iy, "", r, bulle(r), mx, my);
            if (r.seuil() > 0 && ventes.get(r.id()) > 0) devant(g, "✔", ix + 10, iy + 9, 0xFF55FF55);
            if (envies.contains(r)) devant(g, "↑", ix - 1, iy - 1, 0xFFFFFF55); else if (r.seuil() > 0 && gout(r) <= 750) devant(g, "↓", ix - 1, iy - 1, 0xFFFF5555);
        }
        if (choix == null) accueil(g); else fiche(g, choix, mx, my);
        for (Zone z : zones) if (dans(z, mx, my)) { g.renderComponentTooltip(font, z.bulle, mx, my); break; }
    }

    static void cadre(GuiGraphics g, int x, int y) { g.fill(x - 2, y - 2, x + 18, y + 18, 0xFF8B6B3E); g.fill(x - 1, y - 1, x + 17, y + 17, 0xFFF3E2B8); }

    void devant(GuiGraphics g, String s, int x, int y, int c) { g.pose().pushPose(); g.pose().translate(0, 0, 200); g.drawString(font, s, x, y, c, true); g.pose().popPose(); }

    void icone(GuiGraphics g, String id, int x, int y, String n, Livre.Fiche vers, List<Component> bulle, int mx, int my) {
        Zone z = new Zone(x, y, 16, vers, bulle);
        zones.add(z);
        if (dans(z, mx, my)) g.fill(x - 1, y - 1, x + 17, y + 17, 0x40000000);
        ItemStack s = new ItemStack(Marche.item(id));
        g.renderItem(s, x, y);
        if (!n.isEmpty()) g.renderItemDecorations(font, s, x, y, n);
    }

    static MutableComponent gris(String s) { return Component.literal(s).withStyle(ChatFormatting.GRAY); }

    int gout(Livre.Fiche f) { return gouts.get(f.id()) % Ville.COPIE; }

    boolean copie(Livre.Fiche f) { return gouts.get(f.id()) >= Ville.COPIE; }

    /** « Envie ×1,6 » ou « Lassée ×0,7 » ; rien autour de ×1. */
    String envie(Livre.Fiche f) { int d = gout(f) / 100; return d == 10 || d == 9 ? null : (d < 10 ? "Lassée ×" : "Envie ×") + d / 10 + "," + d % 10; }

    int palier(Livre.Fiche f) { int v = ventes.get(f.id()), s = f.seuil(); return v >= 64 * s ? 8 : v >= 8 * s ? 4 : v >= s ? 2 : 1; }

    List<Component> bulle(Livre.Fiche f) {
        List<Component> l = new ArrayList<>(List.of(new ItemStack(Marche.item(f.id())).getHoverName()));
        if (f.seuil() > 0) {
            l.add(Component.literal(prix(f)).withStyle(ChatFormatting.GOLD));
            if (envie(f) != null) l.add(Component.literal(envie(f)).withStyle(gout(f) < 1000 ? ChatFormatting.RED : ChatFormatting.YELLOW));
            if (copie(f)) l.add(Component.literal("La ville en cuisine seule").withStyle(ChatFormatting.LIGHT_PURPLE));
            if (ventes.get(f.id()) == 0) l.add(gris("Jamais vendu : +1 % à la première vente"));
        }
        if (f.ville() > 0) l.add(Component.literal(ville(f)).withStyle(ChatFormatting.AQUA));
        if (f.seuil() > 0) for (String q : palierSuivant(f)) l.add(Component.literal(q).withStyle(ChatFormatting.GREEN));
        l.add(gris(f.methode() + ", donne " + f.donne()));
        l.add(Component.literal("Clic : voir la recette").withStyle(ChatFormatting.DARK_GRAY));
        return l;
    }

    static final String[] VILLES = {"Ville Néon", "Ville Canopée", "Ville Cristal", "Ville Orbitale", "Ville Solaire", "Singularité"};

    static String ville(Livre.Fiche f) { return VILLES[f.ville() - 1] + ", Renaissance " + f.ville(); }

    String prix(Livre.Fiche f) { int p = f.prix() * palier(f); return Marche.nombre(p) + (p > 1 ? " couronnes" : " couronne"); }

    /** Reste à vendre avant le prochain palier, en plats puis en recettes à lancer. */
    List<String> palierSuivant(Livre.Fiche f) {
        int p = palier(f);
        if (p == 8) return List.of("Palier maximum : ×8");
        int reste = f.seuil() * (p == 1 ? 1 : p == 2 ? 8 : 64) - ventes.get(f.id()), n = (reste + f.donne() - 1) / f.donne();
        return List.of("Prix ×" + 2 * p + " : encore " + Marche.nombre(reste), "soit " + Marche.nombre(n) + (n > 1 ? " recettes" : " recette"));
    }

    void accueil(GuiGraphics g) {
        int x = dx + MARGE, y = y0 + 14;
        g.drawString(font, title.copy().withStyle(ChatFormatting.BOLD), x, y, NOIR, false);
        y = texte(g, "Plats vendus : " + vendus + "/" + plats, x, y + 18, 114, VERT);
        y = texte(g, "Ventes : +" + vendus + "\u00a0%", x, y, 114, VERT);
        y = texte(g, "Clique sur un plat pour voir sa recette.", x, y + 8, 114, NOIR);
        y = texte(g, "Clique sur un ingrédient pour remonter la chaîne.", x, y + 8, 114, NOIR);
        y = texte(g, "↑ Ses 5 plus grosses envies", x, y + 8, 114, VERT);
        texte(g, "↓ Elle s’en lasse", x, y, 114, 0xFFB02020);
    }

    int texte(GuiGraphics g, String s, int x, int y, int l, int c) { return texte(g, Component.literal(s.replaceAll("(?<=\\d) (?=\\d)", "\u00a0")), x, y, l, c); }

    int texte(GuiGraphics g, Component s, int x, int y, int l, int c) {
        for (FormattedCharSequence q : font.split(s, l)) { g.drawString(font, q, x, y, c, false); y += 9; }
        return y;
    }

    void fiche(GuiGraphics g, Livre.Fiche f, int mx, int my) {
        int x = dx + MARGE, y = y0 + 13;
        ItemStack s = new ItemStack(Marche.item(f.id()));
        g.pose().pushPose();
        g.pose().translate(x - 2, y, 0);
        g.pose().scale(2, 2, 1);
        g.renderItem(s, 0, 0);
        g.pose().popPose();
        int h = texte(g, s.getHoverName().copy().withStyle(ChatFormatting.BOLD), x + 34, y, 94, NOIR);
        if (f.seuil() > 0) {
            h = texte(g, prix(f), x + 34, h, 84, OR);
            h = texte(g, ventes.get(f.id()) == 0 ? "Jamais vendu" : Marche.nombre(ventes.get(f.id())) + (ventes.get(f.id()) > 1 ? " vendus" : " vendu"), x + 34, h, 84, GRIS);
            if (envie(f) != null) h = texte(g, envie(f), x + 34, h, 84, gout(f) < 1000 ? 0xFFB02020 : VERT);
            if (copie(f)) h = texte(g, "La ville aussi", x + 34, h, 84, 0xFF7A3FA0);
        } else h = texte(g, "Préparation", x + 34, h, 84, GRIS);
        y = Math.max(h, y + 32) + 3;
        if (f.ville() > 0) y = texte(g, ville(f), x, y, 116, 0xFF1F6F8F);
        if (f.seuil() > 0) for (String l : palierSuivant(f)) y = texte(g, l, x, y, 116, VERT);
        g.fill(x, y, x + 114, y + 1, 0x60705030);
        y += 4;
        for (int i = 0; i < f.machines().length; i++) {                       // machine, puis brûleur
            String m = f.machines()[i];
            icone(g, m, x + i * 17, y, "", index.get(m), List.of(new ItemStack(Marche.item(m)).getHoverName()), mx, my);
        }
        int tx = x + f.machines().length * 17 + 3, lignes = font.split(Component.literal(f.methode()), x + 114 - tx).size();
        texte(g, f.methode(), tx, y + 8 - lignes * 9 / 2, x + 114 - tx, NOIR);
        y += 22;
        String[] e = Arrays.copyOf(f.etapes(), f.etapes().length + 1);
        e[e.length - 1] = "=" + f.id() + "*" + f.donne();
        int cx = x;
        boolean chaine = f.methode().startsWith("Assemblage");
        for (int i = 0; i < e.length; i++) {
            String[] q = e[i].split("\\*");
            boolean fin = q[0].startsWith("="), fleche = fin && e.length < 7 || chaine && i > 0 && e.length < 7;
            if (cx + (fleche ? 9 : 0) + 17 > x + 116) { cx = x; y += 19; }
            if (fleche) { g.drawString(font, "→", cx + 1, y + 4, fin ? VERT : GRIS, false); cx += 9; }
            String n = q.length > 1 && !q[1].equals("1") ? q[1] : "", id = q[0], nom = null, note = null;
            if (id.startsWith("~")) { String[] k = LIQUIDES.get(id.substring(1)); nom = id.substring(1) + ", " + q[1] + " mB"; note = k[1]; id = k[0]; n = ""; }
            else if (id.equals("!Presser")) { id = "create:mechanical_press"; nom = "Presser"; }
            else if (id.equals("!Scier")) { id = "create:mechanical_saw"; nom = "Scier"; }
            else if (id.startsWith("!")) { nom = id.substring(1) + " au choix"; id = "minecraft:carrot"; }
            else if (fin) id = id.substring(1);
            Livre.Fiche vers = fin || nom != null ? null : index.get(id);
            List<Component> b = new ArrayList<>();
            if (vers != null) b.addAll(bulle(vers)); else b.add(nom != null ? Component.literal(nom) : new ItemStack(Marche.item(id)).getHoverName());
            if (note != null) b.add(gris(note));
            icone(g, id, cx, y, n, vers, b, mx, my);
            cx += 19;
        }
        y = texte(g, "Donne " + f.donne() + " par recette", x, y + 20, 116, NOIR) + 2;
        List<Livre.Fiche> sert = Livre.fiches().stream().filter(r -> Arrays.stream(r.etapes()).anyMatch(k -> k.split("\\*")[0].equals(f.id()))).limit(COL).toList();
        if (sert.isEmpty() || y > y0 + 127) return;
        g.drawString(font, "Sert à faire :", x, y, GRIS, false);
        for (int i = 0; i < sert.size(); i++) icone(g, sert.get(i).id(), x + 1 + i * PAS, y + 10, "", sert.get(i), bulle(sert.get(i)), mx, my);
    }
}
