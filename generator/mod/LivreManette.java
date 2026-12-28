package archipel;

import dev.isxander.controlify.api.vmousesnapping.ISnapBehaviour;
import dev.isxander.controlify.api.vmousesnapping.SnapPoint;
import java.util.List;
import java.util.function.Consumer;
import java.util.stream.Stream;
import net.minecraft.client.gui.components.AbstractWidget;

/** Le livre à la manette : la croix saute d'une icône à l'autre, comme dans un coffre. */
class LivreManette extends LivreEcran implements ISnapBehaviour {
    LivreManette(List<Integer> n) { super(n); }

    @Override
    public void controlify$collectSnapPoints(Consumer<SnapPoint> sortie) {
        Stream.concat(zones.stream().filter(z -> z.vers() != null || !z.bulle().isEmpty()).map(z -> new SnapPoint(z.x() + z.c() / 2, z.y() + z.c() / 2, 9)),
                children().stream().filter(w -> w instanceof AbstractWidget b && b.visible).map(w -> { AbstractWidget b = (AbstractWidget) w; return new SnapPoint(b.getX() + b.getWidth() / 2, b.getY() + b.getHeight() / 2, 10); })).forEach(sortie);
    }
}
