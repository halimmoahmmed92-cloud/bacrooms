package backrooms.mixin;

import backrooms.Backrooms;
import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.StructureManager;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/** Second half of {@link ChunkStatusTasksMixin}: the offices that were planned are also built. */
@Mixin(StructureManager.class)
abstract class StructureManagerMixin {
    @Shadow @Final private LevelAccessor level;

    @ModifyReturnValue(method = "shouldGenerateStructures", at = @At("RETURN"))
    private boolean backrooms$alwaysBuildOffices(boolean original) {
        return original || level instanceof ServerLevelAccessor accessor && accessor.getLevel().dimension() == Backrooms.LEVEL0;
    }
}
