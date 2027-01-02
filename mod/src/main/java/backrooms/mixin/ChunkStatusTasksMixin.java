package backrooms.mixin;

import backrooms.Backrooms;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.world.level.chunk.status.ChunkStatusTasks;
import net.minecraft.world.level.chunk.status.WorldGenContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** The offices are structures. Without this, a world made with "Generate Structures" off would have an empty Backrooms. */
@Mixin(ChunkStatusTasks.class)
abstract class ChunkStatusTasksMixin {
    @ModifyExpressionValue(method = "generateStructureStarts", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/levelgen/WorldOptions;generateStructures()Z"))
    private static boolean backrooms$alwaysPlanOffices(boolean original, @Local(argsOnly = true) WorldGenContext context) {
        return original || context.level().dimension() == Backrooms.LEVEL0;
    }
}
