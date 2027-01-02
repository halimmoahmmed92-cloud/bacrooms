package backrooms.mixin;

import backrooms.Backrooms;
import backrooms.entity.CorpseEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** When a player dies in the Backrooms, their things stay in the body instead of scattering on the floor. */
@Mixin(Player.class)
abstract class PlayerMixin {
    @Inject(method = "dropEquipment", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Inventory;dropAll()V"))
    private void backrooms$leaveBody(ServerLevel level, CallbackInfo info) {
        if ((Object) this instanceof ServerPlayer player && Backrooms.isInside(player)) CorpseEntity.leaveBehind(player);
    }
}
