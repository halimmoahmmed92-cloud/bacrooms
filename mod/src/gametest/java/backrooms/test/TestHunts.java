package backrooms.test;

import backrooms.level.HuntState;
import com.mojang.serialization.Codec;
import java.lang.reflect.Field;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;

/** A hunt of its own for each test, away from the one of the world. */
final class TestHunts {
    private TestHunts() {}

    @SuppressWarnings("unchecked")
    static Codec<HuntState> codec() {
        try {
            Field field = HuntState.class.getDeclaredField("CODEC");
            field.setAccessible(true);
            return (Codec<HuntState>) field.get(null);
        } catch (ReflectiveOperationException e) {
            throw new AssertionError(e);
        }
    }

    static HuntState fresh() {
        CompoundTag tag = new CompoundTag();
        tag.putInt("portal_seed", 7);
        return codec().parse(NbtOps.INSTANCE, tag).getOrThrow();
    }
}
