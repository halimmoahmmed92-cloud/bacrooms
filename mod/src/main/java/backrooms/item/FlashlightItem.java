package backrooms.item;

import backrooms.Flashlight;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Right-click to switch it on or off. The bar shows what is left in the battery. */
public class FlashlightItem extends Item {
    public FlashlightItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (player instanceof ServerPlayer serverPlayer) Flashlight.press(serverPlayer, player.getItemInHand(hand));
        return InteractionResult.CONSUME;
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return Flashlight.charge(stack) < Flashlight.FULL;
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Math.round(13F * Flashlight.charge(stack) / Flashlight.FULL);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return Flashlight.charge(stack) * 5 < Flashlight.FULL ? 0xE04030 : 0xF0D040;
    }
}
