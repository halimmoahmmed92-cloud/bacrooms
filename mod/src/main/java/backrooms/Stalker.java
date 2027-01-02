package backrooms;

import backrooms.entity.SteveEntity;
import backrooms.level.HuntState;
import backrooms.level.Spots;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Decides when and where Steve appears. Each player has their own. With every beacon he comes closer and more often. */
public final class Stalker {
    // one value for each number of beacons lit, 0 to 4
    private static final double[] NEAREST = {9, 8, 7, 6, 5}, FARTHEST = {28, 24, 20, 16, 12};
    private static final int[] SEARCH = {22, 20, 17, 14, 11}, REST_MIN = {500, 380, 280, 200, 120}, REST_MAX = {1400, 1050, 780, 560, 380};
    /** Width of a cone of view, as the distance between two arrows of length 1: what a player can see, and what they look straight at. */
    public static final double IN_VIEW = 1.2, LOOKED_AT = 0.8;
    public static final double EYES = 1.62;

    private Stalker() {}

    static void tick(ServerPlayer player, Session session, int lit) {
        if (session.steve != null && !session.steve.isRemoved()) return;
        session.steve = null;
        if (--session.steveTimer > 0) return;
        for (int i = 0; i < 4; i++) {
            Vec3 spot = Spots.tryNear(player.level(), player.getX(), player.getZ(), SEARCH[lit], player.getRandom());
            if (spot != null && isGood(player, spot, lit, session.steveTimer < -100)) {
                appear(player, session, spot);
                return;
            }
        }
    }

    public static boolean isGood(ServerPlayer player, Vec3 spot, int lit, boolean impatient) {
        double distance = player.position().distanceTo(spot);
        if (distance < NEAREST[lit] || distance > FARTHEST[lit]) return false;
        if (!hasWallBeside(player.level(), BlockPos.containing(spot).above()) && !(impatient && lit > 0)) return false;
        Vec3 eyes = spot.add(0, EYES, 0);
        if (isFacing(player, eyes, IN_VIEW) || !canSee(player, eyes)) return false;
        for (ServerPlayer other : player.level().players())
            if (other != player && !other.isSpectator() && isFacing(other, eyes, IN_VIEW) && canSee(other, eyes)) return false;
        return true;
    }

    private static boolean hasWallBeside(ServerLevel level, BlockPos pos) {
        for (Direction side : Direction.Plane.HORIZONTAL) if (level.getBlockState(pos.relative(side)).is(Content.WALLS)) return true;
        return false;
    }

    public static boolean isFacing(Player player, Vec3 point, double cone) {
        return player.getLookAngle().distanceTo(point.subtract(player.getEyePosition()).normalize()) <= cone;
    }

    /** True if no block stands between the eyes of the player and this point. */
    public static boolean canSee(Player player, Vec3 point) {
        return player.level().clip(new ClipContext(player.getEyePosition(), point, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() == HitResult.Type.MISS;
    }

    static void appear(ServerPlayer player, Session session, Vec3 spot) {
        SteveEntity steve = new SteveEntity(Content.STEVE, player.level());
        steve.follow(player);
        steve.snapTo(spot.x, spot.y, spot.z);
        steve.faceNow(player.getEyePosition());
        if (!player.level().addFreshEntity(steve)) return;
        session.steve = steve;
        Sounds.play(player, Content.STEVE_APPEARS, spot.add(0, 1, 0), 2, 1);
    }

    /** Called when he vanishes: how long the player is left alone. */
    public static void rest(ServerPlayer player) {
        int lit = HuntState.get(player.level().getServer()).litCount();
        Session.of(player).steveTimer = player.getRandom().nextIntBetweenInclusive(REST_MIN[lit], REST_MAX[lit]);
    }
}
