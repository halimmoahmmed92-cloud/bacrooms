package backrooms.level;

import backrooms.Backrooms;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacement;

/** The very large rooms (tools/rooms.py). The Reception and the beacon rooms replace one chunk of offices, and must not cut a hall in two. */
public final class Halls {
    private static final ResourceKey<StructureSet> SET = ResourceKey.create(Registries.STRUCTURE_SET, Backrooms.id("halls"));

    private Halls() {}

    /** Whether a hall may cover this chunk. Known from the world's seed alone, so it works for places nobody has visited. */
    public static boolean mayCover(ServerLevel level, BlockPos corner) {
        StructurePlacement placement = level.registryAccess().lookupOrThrow(Registries.STRUCTURE_SET).getOrThrow(SET).value().placement();
        ChunkGeneratorStructureState state = level.getChunkSource().getGeneratorState();
        ChunkPos chunk = ChunkPos.containing(corner);
        for (int dx = -3; dx <= 2; dx++) for (int dz = -3; dz <= 2; dz++)
            if (reaches(dx, dz) && placement.isStructureChunk(state, chunk.x() - dx, chunk.z() - dz)) return true;
        return false;
    }

    /** In chunks from the middle of a hall: 48 x 48 blocks for the widest one, 80 x 8 for the corridor, in either direction. */
    private static boolean reaches(int dx, int dz) {
        boolean wide = dx >= -2 && dx <= 1 && dz >= -2 && dz <= 1;
        return wide || dx == -1 || dx == 0 || dz == -1 || dz == 0;
    }
}
