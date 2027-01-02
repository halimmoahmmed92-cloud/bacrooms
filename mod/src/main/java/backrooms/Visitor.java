package backrooms;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Optional;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** What the world remembers about a player: whether they got their kit, and where they fell in. */
public record Visitor(boolean kit, Optional<Entrance> entrance) {
    public static final Visitor NEW = new Visitor(false, Optional.empty());

    public record Entrance(ResourceKey<Level> level, Vec3 pos, float yaw) {
        static final Codec<Entrance> CODEC = RecordCodecBuilder.create(i -> i.group(
            Level.RESOURCE_KEY_CODEC.fieldOf("level").forGetter(Entrance::level),
            Vec3.CODEC.fieldOf("pos").forGetter(Entrance::pos),
            Codec.FLOAT.fieldOf("yaw").forGetter(Entrance::yaw)).apply(i, Entrance::new));
    }

    public static final Codec<Visitor> CODEC = RecordCodecBuilder.create(i -> i.group(
        Codec.BOOL.optionalFieldOf("kit", false).forGetter(Visitor::kit),
        Entrance.CODEC.optionalFieldOf("entrance").forGetter(Visitor::entrance)).apply(i, Visitor::new));
}
