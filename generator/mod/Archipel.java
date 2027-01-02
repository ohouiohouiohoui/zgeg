package archipel;

import com.simibubi.create.content.processing.sequenced.SequencedAssemblyItem;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Enregistre les plats décrits dans plats.txt (écrit par generator/cuisine.py). */
@Mod("archipel")
public class Archipel {
    public Archipel(IEventBus bus) {
        DeferredRegister.Items items = DeferredRegister.createItems("archipel");
        List<java.util.function.Supplier<? extends Item>> shown = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(Archipel.class.getResourceAsStream("/plats.txt"), StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                String[] f = line.split(" ");
                int food = Integer.parseInt(f[1]);
                float saturation = Float.parseFloat(f[2]);
                if (f[3].equals("chaine")) { items.register(f[0], () -> new SequencedAssemblyItem(new Item.Properties())); continue; }
                shown.add(items.register(f[0], () -> {
                    Item.Properties p = new Item.Properties();
                    return new Item(food == 0 ? p : p.food(new FoodProperties.Builder().nutrition(food).saturationModifier(saturation).build()));
                }));
            }
        } catch (java.io.IOException e) { throw new RuntimeException(e); }
        items.register(bus);
        DeferredRegister<CreativeModeTab> tabs = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, "archipel");
        tabs.register("plats", () -> CreativeModeTab.builder().title(Component.translatable("itemGroup.archipel"))
                .icon(() -> new ItemStack(shown.get(shown.size() - 1).get()))
                .displayItems((params, out) -> shown.forEach(i -> out.accept(i.get()))).build());
        tabs.register(bus);
        DeferredRegister<Feature<?>> features = DeferredRegister.create(Registries.FEATURE, "archipel");
        features.register("muraille", () -> new Muraille(NoneFeatureConfiguration.CODEC));
        features.register(bus);
        NeoForge.EVENT_BUS.addListener(Marche::clic);
        NeoForge.EVENT_BUS.addListener(Livre::ouvrir);
        bus.addListener(Livre::reseau);
        bus.addListener(Fete::reseau);
        NeoForge.EVENT_BUS.addListener(Fete::commandes);
        NeoForge.EVENT_BUS.addListener(Fete::tick);
        NeoForge.EVENT_BUS.addListener(Fete::arrivee);
        NeoForge.EVENT_BUS.addListener(Mine::tick);
        if (net.neoforged.fml.ModList.get().isLoaded("ftbquests")) NeoForge.EVENT_BUS.addListener(Arbre::tick);
        NeoForge.EVENT_BUS.addListener(Cadence::tick);
        NeoForge.EVENT_BUS.addListener(Renaissance::tick);
        NeoForge.EVENT_BUS.addListener(Renaissance::demarre);
        NeoForge.EVENT_BUS.addListener(Renaissance::arret);
        NeoForge.EVENT_BUS.addListener(Fermeture::arrete);
        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient()) { FeteClient.init(NeoForge.EVENT_BUS); Ecran.init(bus, NeoForge.EVENT_BUS); }
    }
}
