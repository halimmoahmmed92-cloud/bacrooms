package backrooms.level;

import backrooms.Content;
import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Free places to stand on the office floor. */
public final class Spots {
    private static final int CEILING = 6;
    /** In blocks of floor. No single room is this large, so there is a way out of it. */
    private static final int ENOUGH_ROOM = 260;

    private Spots() {}

    /** The place to stand in this column, or null. */
    public static Vec3 at(ServerLevel level, int x, int z, boolean onOfficeFloor) {
        for (int y = CEILING; y > level.getMinY(); y--) {
            BlockPos feet = new BlockPos(x, y, z), below = feet.below();
            if (!isFree(level, feet) || !isFree(level, feet.above())) continue;
            BlockState floor = level.getBlockState(below);
            if (onOfficeFloor ? floor.is(Content.FLOOR) : floor.isFaceSturdy(level, below, Direction.UP)) return Vec3.atBottomCenterOf(feet);
        }
        return null;
    }

    /** One random try around a point. Never loads a chunk. */
    public static Vec3 tryNear(ServerLevel level, double x, double z, int radius, RandomSource random) {
        int bx = Mth.floor(x) + random.nextIntBetweenInclusive(-radius, radius), bz = Mth.floor(z) + random.nextIntBetweenInclusive(-radius, radius);
        return level.hasChunk(bx >> 4, bz >> 4) ? at(level, bx, bz, true) : null;
    }

    /** A safe place around a point, whatever it takes. Generates the chunks if needed. */
    public static Vec3 near(ServerLevel level, double x, double z, int radius, RandomSource random) {
        int cx = Mth.floor(x), cz = Mth.floor(z);
        for (int i = 0; i < 200; i++) {
            int reach = radius + i / 20, bx = cx + random.nextIntBetweenInclusive(-reach, reach), bz = cz + random.nextIntBetweenInclusive(-reach, reach);
            level.getChunk(bx >> 4, bz >> 4);
            Vec3 spot = at(level, bx, bz, i < 150);
            if (spot != null) return spot;
        }
        return new Vec3(cx + 0.5, 2, cz + 0.5);
    }

    /** Like {@link #near}, but never in a corner the walls have closed on all sides. */
    public static Vec3 nearWithWayOut(ServerLevel level, double x, double z, int radius, RandomSource random) {
        Vec3 spot = near(level, x, z, radius, random);
        for (int i = 0; i < 20 && !leadsSomewhere(level, BlockPos.containing(spot)); i++) spot = near(level, x, z, radius + i, random);
        return spot;
    }

    private static boolean leadsSomewhere(ServerLevel level, BlockPos from) {
        Set<BlockPos> seen = new HashSet<>(Set.of(from));
        ArrayDeque<BlockPos> next = new ArrayDeque<>(seen);
        while (!next.isEmpty() && seen.size() < ENOUGH_ROOM) {
            BlockPos at = next.poll();
            for (Direction side : Direction.Plane.HORIZONTAL) {
                BlockPos step = at.relative(side);
                if (canPass(level, step) && canPass(level, step.above()) && seen.add(step)) next.add(step);
            }
        }
        return seen.size() >= ENOUGH_ROOM;
    }

    private static boolean canPass(ServerLevel level, BlockPos pos) {
        return isFree(level, pos) || level.getBlockState(pos).getBlock() instanceof DoorBlock;
    }

    /** The floor under a point, for something that must end up on the ground. */
    public static Vec3 below(ServerLevel level, Vec3 from) {
        int x = Mth.floor(from.x), z = Mth.floor(from.z);
        for (int y = Math.min(Mth.floor(from.y + 0.01), CEILING); y > level.getMinY(); y--) {
            BlockPos pos = new BlockPos(x, y, z), under = pos.below();
            VoxelShape shape = level.getBlockState(under).getCollisionShape(level, under);
            if (!shape.isEmpty() && level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()) return new Vec3(from.x, under.getY() + shape.max(Direction.Axis.Y), from.z);
        }
        // inside a wall: the nearest free place, or nobody could reach it
        for (BlockPos column : BlockPos.withinBoxByManhattanDistance(new BlockPos(x, 0, z), 8, 0, 8)) {
            Vec3 spot = at(level, column.getX(), column.getZ(), false);
            if (spot != null) return spot;
        }
        return new Vec3(from.x, Math.max(from.y, level.getMinY() + 2), from.z);
    }

    public static boolean isFree(ServerLevel level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        return state.getCollisionShape(level, pos).isEmpty() && state.getFluidState().isEmpty();
    }
}
