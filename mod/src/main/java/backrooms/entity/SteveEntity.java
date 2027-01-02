package backrooms.entity;

import backrooms.Stalker;
import backrooms.level.HuntState;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * The one who watches. He stands still while anybody can see him, and walks closer while nobody does.
 * Without a player to follow (summoned by a command) he just stands there.
 */
public class SteveEntity extends PathfinderMob {
    /** How close he lets you come, for 0 to 4 beacons lit. */
    private static final double[] VANISH = {6, 5, 4.2, 3.4, 2.6};
    private static final int STAYS = 900, WATCHED = 6, FAR = 36;
    private ServerPlayer prey;
    private int age, seen;

    public SteveEntity(EntityType<? extends SteveEntity> type, Level level) {
        super(type, level);
        setSilent(true);
    }

    public static AttributeSupplier.Builder attributes() {
        return createMobAttributes().add(Attributes.MOVEMENT_SPEED, 0.25).add(Attributes.FOLLOW_RANGE, FAR);
    }

    public void follow(ServerPlayer player) {
        prey = player;
    }

    public ServerPlayer prey() {
        return prey;
    }

    @Override
    public void tick() {
        super.tick();
        if (level() instanceof ServerLevel level && !isRemoved()) think(level);
    }

    private void think(ServerLevel level) {
        if (prey == null) {
            Player nearest = level.getNearestPlayer(this, 16);
            if (nearest != null) face(nearest.getEyePosition());
            return;
        }
        if (prey.isRemoved() || !prey.isAlive() || prey.isSpectator() || prey.level() != level) {
            vanish();
            return;
        }
        double closest = VANISH[HuntState.get(level.getServer()).litCount()], distance = distanceTo(prey);
        boolean looked = false, visible = false, tooClose = false;
        for (ServerPlayer player : level.players()) {
            if (player.isSpectator() || distanceTo(player) > 40) continue;
            tooClose |= distanceTo(player) <= closest;
            if (!Stalker.isFacing(player, getEyePosition(), Stalker.IN_VIEW) || !Stalker.canSee(player, getEyePosition())) continue;
            visible = true;
            looked |= Stalker.isFacing(player, getEyePosition(), Stalker.LOOKED_AT);
        }
        if (looked) seen++;
        if (tooClose || seen >= WATCHED || ++age >= STAYS || distance > FAR) {
            vanish();
            return;
        }
        if (visible || distance < closest + 2) getNavigation().stop();
        else if (age % 10 == 0) getNavigation().moveTo(prey, 0.8);
        face(prey.getEyePosition());
    }

    private void vanish() {
        discard();
        if (!prey.hasDisconnected()) Stalker.rest(prey);
    }

    private void face(Vec3 point) {
        float yaw = yawTo(point);
        setYHeadRot(Mth.approachDegrees(getYHeadRot(), yaw, 12));
        setXRot(Mth.approachDegrees(getXRot(), pitchTo(point), 8));
        if (getNavigation().isDone()) {
            setYRot(Mth.approachDegrees(getYRot(), yaw, 6));
            setYBodyRot(getYRot());
        }
    }

    /** For his first tick: he already looks at you. */
    public void faceNow(Vec3 point) {
        float yaw = yawTo(point);
        snapTo(getX(), getY(), getZ(), yaw, pitchTo(point));
        setYHeadRot(yaw);
        setYBodyRot(yaw);
    }

    private float yawTo(Vec3 point) {
        return (float) Math.toDegrees(Mth.atan2(point.z - getZ(), point.x - getX())) - 90;
    }

    private float pitchTo(Vec3 point) {
        return (float) -Math.toDegrees(Mth.atan2(point.y - getEyeY(), Math.hypot(point.x - getX(), point.z - getZ())));
    }

    // ---------- nothing in the world touches him ----------
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    protected void doPush(Entity entity) {}

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public void checkDespawn() {}
}
