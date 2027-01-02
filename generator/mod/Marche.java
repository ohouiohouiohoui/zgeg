package archipel;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.scores.Objective;
import net.minecraft.world.scores.ScoreAccess;
import net.minecraft.world.scores.ScoreHolder;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/** Marché : un coffre du jeu dont chaque case est une offre, payée directement en couronnes. Offres dans marche.txt (écrit par generator/pack.py). */
public class Marche extends ChestMenu {
    record Offre(Item item, int lot, int age, int[] prix) {}
    record Rayon(String nom, Item icone, List<Offre> offres) {}
    static final int CASES = 54, ONGLETS = 45, RENAITRE = 52, BOURSE = 53, BONUS = 10, AUTEL = 31;
    record Etoile(Item icone, String nom, String effet, int[] prix) {}
    static List<Etoile> etoiles;
    /** Joueurs d'accord pour la Renaissance : il faut l'accord de tous les présents. */
    static final java.util.Set<java.util.UUID> votes = new java.util.HashSet<>();
    static List<Rayon> rayons;

    final SimpleContainer vitrine;
    final MinecraftServer server;
    int rayon, vu = Integer.MIN_VALUE, vuStage = -1, vuEtat = -1;
    boolean arme;

    static Item item(String id) { return BuiltInRegistries.ITEM.get(ResourceLocation.parse(id)); }

    static List<Rayon> rayons() {
        if (rayons != null) return rayons;
        List<Rayon> out = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(Marche.class.getResourceAsStream("/marche.txt"), StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                String[] f = line.split(" ", line.startsWith("#") ? 3 : 0);
                if (f[0].equals("#")) { out.add(new Rayon(f[2], item(f[1]), new ArrayList<>())); continue; }
                int[] prix = new int[8];
                for (int i = 0; i < 8; i++) prix[i] = Integer.parseInt(f[3 + i]);
                out.get(out.size() - 1).offres().add(new Offre(item(f[0]), Integer.parseInt(f[1]), Integer.parseInt(f[2]), prix));
            }
        } catch (IOException e) { throw new RuntimeException(e); }
        return rayons = out;
    }

    /** Clic droit sur le marchand. */
    static void clic(PlayerInteractEvent.EntityInteract e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || !e.getTarget().getTags().contains("arc.marche")) return;
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
        if (e.getHand() == InteractionHand.MAIN_HAND) p.openMenu(new SimpleMenuProvider((id, inv, pl) -> new Marche(id, inv, new SimpleContainer(CASES), p.server), Component.literal("Marché")));
    }

    Marche(int id, Inventory inv, SimpleContainer vitrine, MinecraftServer server) {
        super(MenuType.GENERIC_9x6, id, inv, vitrine, 6);
        this.vitrine = vitrine;
        this.server = server;
        remplir();
    }

    ScoreAccess score(String nom) {
        Objective o = server.getScoreboard().getObjective("arc");
        return server.getScoreboard().getOrCreatePlayerScore(ScoreHolder.forNameOnly(nom), o);
    }

    int val(String nom) { return Fete.score(server.getScoreboard(), nom, "arc"); }
    /** Âge en cours : il fixe les prix. */
    int age() { return Math.min(8, val("#stage") / 5 + 1); }
    /** Âge le plus avancé jamais atteint : il fixe le catalogue, que la Renaissance ne referme pas. */
    int catalogue() { return Math.max(age(), val("#agemax")); }
    int prix(Offre o) { return Math.max(1, (int) Math.round(o.prix[age() - 1] * (1 - .1 * val("#e4")))); }
    int etat() { return val("#etoiles") * 1000 + votes.size() * 10 + (val("#chantier") == 0 && val("#bati") == 160 ? 1 : 0); }

    static MutableComponent texte(String t, ChatFormatting c) { return Component.literal(t).withStyle(s -> s.withItalic(false).withColor(c)); }

    /** 9 999, 12,3k, 100k, 1,5M, 2Md : toujours arrondi en dessous, comme nombre/court (generator/pack.py). */
    static String nombre(int n) {
        for (int[] u : new int[][]{{1_000_000_000, 0}, {1_000_000, 1}, {1000, 2}}) {
            if (n < Math.max(u[0], 10_000)) continue;
            int e = n / u[0], d = e < 100 ? n % u[0] / (u[0] / 10) : 0;
            return e + (d > 0 ? "," + d : "") + new String[]{"Md", "M", "k"}[u[1]];
        }
        return entier(n);
    }

    static String entier(int n) { return String.format(java.util.Locale.FRANCE, "%,d", n).replace('\u202f', ' ').replace('\u00a0', ' '); }

    static ItemStack carte(Item item, int n, Component nom, Component... lignes) {
        ItemStack s = new ItemStack(item, n);
        if (nom != null) s.set(DataComponents.CUSTOM_NAME, nom);
        s.set(DataComponents.LORE, new ItemLore(List.of(lignes)));
        return s;
    }

    /** Lots achetés d'un Maj + clic : une pile. */
    static int lots(Offre o) { return Math.max(1, new ItemStack(o.item).getMaxStackSize() / o.lot); }

    void remplir() {
        int or = score("#coins").get(), age = catalogue();
        vu = or; vuStage = age(); vuEtat = etat();
        vitrine.clearContent();
        onglets(or);
        if (rayon == rayons().size()) { renaissance(); return; }
        List<Offre> l = rayons().get(rayon).offres();
        for (int i = 0; i < l.size(); i++) {
            Offre o = l.get(i);
            if (o.age > age) {
                vitrine.setItem(i, carte(Items.GRAY_STAINED_GLASS_PANE, 1, new ItemStack(o.item).getHoverName().copy().withStyle(s -> s.withItalic(false).withColor(ChatFormatting.GRAY)), texte("En vente à l’âge " + o.age, ChatFormatting.DARK_GRAY)));
                continue;
            }
            int p = prix(o), k = lots(o);
            List<Component> t = new ArrayList<>();
            t.add(texte("Clic : ×" + o.lot + " pour " + nombre(p) + " couronnes", or >= p ? ChatFormatting.GREEN : ChatFormatting.RED));
            if (k > 1) t.add(texte("Maj + clic : ×" + o.lot * k + " pour " + nombre(p * k), or >= p * k ? ChatFormatting.GREEN : ChatFormatting.RED));
            vitrine.setItem(i, carte(o.item, o.lot, null, t.toArray(new Component[0])));
        }
    }

    void onglets(int or) {
        for (int i = 0; i < rayons().size(); i++) {
            ItemStack s = carte(rayons().get(i).icone(), 1, texte(rayons().get(i).nom(), i == rayon ? ChatFormatting.YELLOW : ChatFormatting.WHITE), texte(i == rayon ? "Rayon ouvert" : "Clic pour ouvrir", ChatFormatting.GRAY));
            s.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, i == rayon);
            vitrine.setItem(ONGLETS + i, s);
        }
        ItemStack r = carte(Items.NETHER_STAR, 1, texte("Renaissance", rayon == rayons().size() ? ChatFormatting.YELLOW : ChatFormatting.WHITE), texte(nombre(val("#etoiles")) + " étoiles à dépenser", ChatFormatting.GRAY));
        r.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, rayon == rayons().size());
        vitrine.setItem(RENAITRE, r);
        vitrine.setItem(BOURSE, carte(Items.GOLD_INGOT, 1, texte(nombre(or) + " couronnes", ChatFormatting.GOLD), texte("Caisse commune à tous les joueurs.", ChatFormatting.GRAY), texte("Les prix suivent l’âge de la ville.", ChatFormatting.GRAY)));
    }

    static List<Etoile> etoiles() {
        if (etoiles != null) return etoiles;
        List<Etoile> out = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(Marche.class.getResourceAsStream("/etoiles.txt"), StandardCharsets.UTF_8))) {
            for (String l; (l = in.readLine()) != null; ) { String[] f = l.split(";"); out.add(new Etoile(item(f[0]), f[1], f[2], java.util.Arrays.stream(f[3].split(",")).mapToInt(Integer::parseInt).toArray())); }
        } catch (IOException e) { throw new RuntimeException(e); }
        return etoiles = out;
    }

    void renaissance() {
        int e = val("#etoiles"), ren = val("#ren"), gain = 10 + 2 * Math.min(20, val("#contrats")) + val("#mus");
        vitrine.setItem(4, carte(Items.NETHER_STAR, 1, texte(nombre(e) + (e > 1 ? " étoiles" : " étoile"), ChatFormatting.LIGHT_PURPLE), texte(ren == 0 ? "Gagnées à chaque Renaissance." : "Renaissances accomplies : " + ren, ChatFormatting.GRAY)));
        for (int i = 0; i < etoiles().size(); i++) {
            Etoile b = etoiles().get(i);
            int n = val("#e" + (i + 1));
            boolean max = n >= b.prix.length;
            vitrine.setItem(BONUS + i, carte(b.icone, Math.max(1, n), texte(b.nom, ChatFormatting.WHITE), texte(b.effet, ChatFormatting.GRAY), texte("Niveau " + n + "/" + b.prix.length, ChatFormatting.GRAY),
                    max ? texte("Niveau maximum", ChatFormatting.GRAY) : texte("Clic : " + b.prix[n] + " étoiles", e >= b.prix[n] ? ChatFormatting.GREEN : ChatFormatting.RED)));
        }
        List<Component> t = new ArrayList<>(List.of(texte("La mer reprend la ville, une autre naît.", ChatFormatting.GRAY), texte("Tu gardes : machines, îlots, mine, pouvoirs, livre,", ChatFormatting.GREEN), texte("levain, musée et ateliers de la ville.", ChatFormatting.GREEN), texte("Tu perds : couronnes, boosts, paliers.", ChatFormatting.RED),
                texte("Commandes et primes : +30 %", ChatFormatting.GRAY), texte("Boutique : prix ×" + (4 + 3 * Math.min(15, ren)), ChatFormatting.GRAY), texte("Musée : +" + val("#mus") + (val("#mus") > 1 ? " étoiles" : " étoile") + ", puis +1 de plus", ChatFormatting.LIGHT_PURPLE)));
        if (val("#stage") < 40) t.add(texte("Termine d’abord les 8 âges.", ChatFormatting.RED));
        else if (!pret()) t.add(texte("La ville finit ses travaux…", ChatFormatting.RED));
        else {
            int tous = server.getPlayerCount();
            if (tous > 1) t.add(texte("D’accord : " + votes.size() + "/" + tous + " joueurs", ChatFormatting.YELLOW));
            t.add(texte(arme ? "Clique encore pour confirmer" : "Clic : renaître", arme ? ChatFormatting.GOLD : ChatFormatting.GREEN));
        }
        vitrine.setItem(AUTEL, carte(pret() ? Items.TOTEM_OF_UNDYING : Items.GRAY_STAINED_GLASS_PANE, 1, texte("Renaître : +" + gain + " étoiles", ChatFormatting.LIGHT_PURPLE), t.toArray(new Component[0])));
    }

    boolean pret() { return val("#stage") >= 40 && val("#pret") == 1 && val("#chantier") == 0 && val("#bati") == 160; }

    void clicRenaissance(int slot, Player player) {
        int i = slot - BONUS;
        if (i >= 0 && i < etoiles().size()) {
            int n = val("#e" + (i + 1)), e = val("#etoiles");
            int[] c = etoiles().get(i).prix;
            if (n >= c.length || e < c[n]) { son(player, false); return; }
            score("#etoiles").set(e - c[n]);
            score("#e" + (i + 1)).set(n + 1);
            ((ServerPlayer) player).playNotifySound(SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.MASTER, 1, 1.4f);
            Renaissance.commande(server, "function archipel:quete/reputation");
            remplir();
        } else if (slot == AUTEL) {
            if (!pret()) { son(player, false); return; }
            if (!arme) { arme = true; son(player, true); remplir(); return; }
            arme = false;
            votes.add(player.getUUID());
            votes.removeIf(u -> server.getPlayerList().getPlayer(u) == null);
            if (votes.size() < server.getPlayerCount()) {
                server.getPlayerList().broadcastSystemMessage(texte("", ChatFormatting.LIGHT_PURPLE).append(player.getDisplayName()).append(" veut renaître (" + votes.size() + "/" + server.getPlayerCount() + "). Donne ton accord chez le marchand."), false);
                remplir();
                return;
            }
            votes.clear();
            for (ServerPlayer p : server.getPlayerList().getPlayers()) if (p.containerMenu instanceof Marche) p.closeContainer();
            Renaissance.commande(server, "function archipel:renaissance/lancer");
        }
    }

    @Override
    public void clicked(int slot, int button, ClickType type, Player player) {
        if (type == ClickType.PICKUP_ALL || type == ClickType.QUICK_CRAFT) { sendAllDataToRemote(); return; }
        if (slot >= CASES || slot < 0) { if (type != ClickType.QUICK_MOVE) super.clicked(slot, button, type, player); return; }
        if (type == ClickType.PICKUP || type == ClickType.QUICK_MOVE) {
            if (slot != AUTEL) arme = false;
            if (slot == RENAITRE || slot >= ONGLETS && slot - ONGLETS < rayons().size()) { rayon = slot == RENAITRE ? rayons().size() : slot - ONGLETS; remplir(); son(player, true); }
            else if (rayon == rayons().size()) clicRenaissance(slot, player);
            else if (slot < rayons().get(rayon).offres().size()) acheter(rayons().get(rayon).offres().get(slot), type == ClickType.QUICK_MOVE, player);
        }
        sendAllDataToRemote();
    }

    static void son(Player p, boolean ok) { ((ServerPlayer) p).playNotifySound(ok ? SoundEvents.UI_BUTTON_CLICK.value() : SoundEvents.VILLAGER_NO, SoundSource.MASTER, ok ? .4f : .8f, 1); }

    void acheter(Offre o, boolean pile, Player player) {
        int age = catalogue(), k = pile ? lots(o) : 1;
        ScoreAccess or = score("#coins");
        if (o.age > age) { son(player, false); return; }
        int p = prix(o);
        k = Math.min(k, or.get() / p);                                       // autant de lots que la bourse le permet
        if (k <= 0) { son(player, false); return; }
        or.set(or.get() - p * k);
        score("#achats").set(score("#achats").get() + k);                     // suivi par l'arbre de quêtes
        for (int n = o.lot * k, max = new ItemStack(o.item).getMaxStackSize(); n > 0; n -= max) player.getInventory().placeItemBackInInventory(new ItemStack(o.item, Math.min(n, max)));
        ((ServerPlayer) player).playNotifySound(SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.MASTER, 1, 1.4f);
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), "function archipel:hud/maj");
        remplir();
    }

    @Override
    public void broadcastChanges() {                                         // les ventes du quai ou d'un ami changent la bourse
        if (vitrine != null && (vu != score("#coins").get() || vuStage != age() || vuEtat != etat())) remplir();
        super.broadcastChanges();
    }

    @Override public ItemStack quickMoveStack(Player p, int i) { return ItemStack.EMPTY; }
    @Override public boolean stillValid(Player p) { return true; }
}
