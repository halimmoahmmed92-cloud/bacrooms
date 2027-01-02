package backrooms.mixin;

import backrooms.Backrooms;
import com.mojang.serialization.Lifecycle;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.WorldDimensions;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Without this, the game warns about "experimental settings" every time a world with the Backrooms is opened. */
@Mixin(WorldDimensions.class)
abstract class WorldDimensionsMixin {
    @Inject(method = "checkStability", at = @At("HEAD"), cancellable = true)
    private static void backrooms$isStable(ResourceKey<LevelStem> key, LevelStem dimension, CallbackInfoReturnable<Lifecycle> info) {
        if (key.identifier().equals(Backrooms.LEVEL0.identifier())) info.setReturnValue(Lifecycle.stable());
    }
}
