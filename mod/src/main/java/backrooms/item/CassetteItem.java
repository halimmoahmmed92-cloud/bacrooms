package backrooms.item;

import backrooms.Content;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** The tape of a dead explorer's camcorder. Any old computer can play it. */
public class CassetteItem extends Item {
    /** How many different recordings there are, numbered from 1. */
    public static final int RECORDINGS = 3;

    public CassetteItem(Properties properties) {
        super(properties);
    }

    public static ItemStack of(int recording) {
        ItemStack stack = new ItemStack(Content.CASSETTE);
        stack.set(Content.RECORDING, recording);
        return stack;
    }

    public static int recording(ItemStack stack) {
        return stack.getOrDefault(Content.RECORDING, 1);
    }

    @Override
    public Component getName(ItemStack stack) {
        return Component.translatable("item.backrooms.cassette.numbered", recording(stack));
    }
}
