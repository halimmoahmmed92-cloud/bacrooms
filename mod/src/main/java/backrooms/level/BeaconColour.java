package backrooms.level;

import com.mojang.serialization.Codec;
import java.util.Locale;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.util.StringRepresentable;

/** The four beacons, in the order of the lamps in the Reception. */
public enum BeaconColour implements StringRepresentable {
    RED(ChatFormatting.RED, 0xFFE03020, 5), YELLOW(ChatFormatting.YELLOW, 0xFFF8D030, 6), GREEN(ChatFormatting.GREEN, 0xFF40C040, 9), BLUE(ChatFormatting.BLUE, 0xFF3060F0, 10);

    public static final Codec<BeaconColour> CODEC = StringRepresentable.fromEnum(BeaconColour::values);
    public final ChatFormatting text;
    public final int beam;
    /** Column of its lamp above the Reception desk. */
    final int lamp;

    BeaconColour(ChatFormatting text, int beam, int lamp) {
        this.text = text;
        this.beam = beam;
        this.lamp = lamp;
    }

    @Override
    public String getSerializedName() {
        return name().toLowerCase(Locale.ROOT);
    }

    public Component title() {
        return Component.translatable("beacon.backrooms." + getSerializedName()).withStyle(text, ChatFormatting.BOLD);
    }
}
