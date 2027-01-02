package backrooms.mixin;

import backrooms.Backrooms;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.painting.Painting;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Some rooms replace the wall a painting of the offices was hanging on. Such a painting disappears instead of falling to the floor. */
@Mixin(Painting.class)
abstract class PaintingMixin {
    @Inject(method = "dropItem", at = @At("HEAD"), cancellable = true)
    private void backrooms$vanishWithTheWall(ServerLevel level, Entity breaker, CallbackInfo info) {
        if (breaker == null && level.dimension() == Backrooms.LEVEL0) info.cancel();
    }
}
