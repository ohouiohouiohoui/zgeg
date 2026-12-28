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
    static final int CASES = 54, ONGLETS = 45, BOURSE = 53;
    static List<Rayon> rayons;

    final SimpleContainer vitrine;
    final MinecraftServer server;
    int rayon, vu = Integer.MIN_VALUE, vuStage = -1;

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

    int age() { return Math.min(8, score("#stage").get() / 5 + 1); }

    static MutableComponent texte(String t, ChatFormatting c) { return Component.literal(t).withStyle(s -> s.withItalic(false).withColor(c)); }

    static String nombre(int n) { return String.format(java.util.Locale.FRANCE, "%,d", n).replace('\u202f', ' ').replace('\u00a0', ' '); }

    static ItemStack carte(Item item, int n, Component nom, Component... lignes) {
        ItemStack s = new ItemStack(item, n);
        if (nom != null) s.set(DataComponents.CUSTOM_NAME, nom);
        s.set(DataComponents.LORE, new ItemLore(List.of(lignes)));
        return s;
    }

    /** Lots achetés d'un Maj + clic : une pile. */
    static int lots(Offre o) { return Math.max(1, new ItemStack(o.item).getMaxStackSize() / o.lot); }

    void remplir() {
        int or = score("#coins").get(), age = age();
        vu = or; vuStage = age;
        vitrine.clearContent();
        List<Offre> l = rayons().get(rayon).offres();
        for (int i = 0; i < l.size(); i++) {
            Offre o = l.get(i);
            if (o.age > age) {
                vitrine.setItem(i, carte(Items.GRAY_STAINED_GLASS_PANE, 1, new ItemStack(o.item).getHoverName().copy().withStyle(s -> s.withItalic(false).withColor(ChatFormatting.GRAY)), texte("En vente à l’âge " + o.age, ChatFormatting.DARK_GRAY)));
                continue;
            }
            int p = o.prix[age - 1], k = lots(o);
            List<Component> t = new ArrayList<>();
            t.add(texte("Clic : ×" + o.lot + " pour " + nombre(p) + " couronnes", or >= p ? ChatFormatting.GREEN : ChatFormatting.RED));
            if (k > 1) t.add(texte("Maj + clic : ×" + o.lot * k + " pour " + nombre(p * k), or >= p * k ? ChatFormatting.GREEN : ChatFormatting.RED));
            vitrine.setItem(i, carte(o.item, o.lot, null, t.toArray(new Component[0])));
        }
        for (int i = 0; i < rayons().size(); i++) {
            ItemStack s = carte(rayons().get(i).icone(), 1, texte(rayons().get(i).nom(), i == rayon ? ChatFormatting.YELLOW : ChatFormatting.WHITE), texte(i == rayon ? "Rayon ouvert" : "Clic pour ouvrir", ChatFormatting.GRAY));
            s.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, i == rayon);
            vitrine.setItem(ONGLETS + i, s);
        }
        vitrine.setItem(BOURSE, carte(Items.GOLD_INGOT, 1, texte(nombre(or) + " couronnes", ChatFormatting.GOLD), texte("Les prix suivent l’âge de la ville.", ChatFormatting.GRAY)));
    }

    @Override
    public void clicked(int slot, int button, ClickType type, Player player) {
        if (type == ClickType.PICKUP_ALL || type == ClickType.QUICK_CRAFT) { sendAllDataToRemote(); return; }
        if (slot >= CASES || slot < 0) { if (type != ClickType.QUICK_MOVE) super.clicked(slot, button, type, player); return; }
        if (type == ClickType.PICKUP || type == ClickType.QUICK_MOVE) {
            if (slot >= ONGLETS && slot - ONGLETS < rayons().size()) { rayon = slot - ONGLETS; remplir(); son(player, true); }
            else if (slot < rayons().get(rayon).offres().size()) acheter(rayons().get(rayon).offres().get(slot), type == ClickType.QUICK_MOVE, player);
        }
        sendAllDataToRemote();
    }

    static void son(Player p, boolean ok) { ((ServerPlayer) p).playNotifySound(ok ? SoundEvents.UI_BUTTON_CLICK.value() : SoundEvents.VILLAGER_NO, SoundSource.MASTER, ok ? .4f : .8f, 1); }

    void acheter(Offre o, boolean pile, Player player) {
        int age = age(), k = pile ? lots(o) : 1;
        ScoreAccess or = score("#coins");
        if (o.age > age) { son(player, false); return; }
        int p = o.prix[age - 1];
        k = Math.min(k, or.get() / p);                                       // autant de lots que la bourse le permet
        if (k <= 0) { son(player, false); return; }
        or.set(or.get() - p * k);
        for (int n = o.lot * k, max = new ItemStack(o.item).getMaxStackSize(); n > 0; n -= max) player.getInventory().placeItemBackInInventory(new ItemStack(o.item, Math.min(n, max)));
        ((ServerPlayer) player).playNotifySound(SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.MASTER, 1, 1.4f);
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), "function archipel:hud/maj");
        remplir();
    }

    @Override
    public void broadcastChanges() {                                         // les ventes du quai ou d'un ami changent la bourse
        if (vitrine != null && (vu != score("#coins").get() || vuStage != age())) remplir();
        super.broadcastChanges();
    }

    @Override public ItemStack quickMoveStack(Player p, int i) { return ItemStack.EMPTY; }
    @Override public boolean stillValid(Player p) { return true; }
}
