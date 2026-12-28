package archipel.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** En écran partagé, la manette d'un joueur ne doit pas prendre la main dans le jeu de l'autre. */
@Pseudo
@Mixin(targets = "dev.isxander.controlify.Controlify", remap = false)
public class ControlifyMixin {
    @Inject(method = "tickInactiveController", at = @At("HEAD"), cancellable = true, remap = false)
    private void archipel$chacunLaSienne(CallbackInfo ci) { if (archipel.Ecran.partage()) ci.cancel(); }
}
