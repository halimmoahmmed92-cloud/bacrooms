package backrooms;

import backrooms.entity.SteveEntity;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;

/** What happens around one player while they are online. Nothing here is saved. */
public final class Session {
    private static final Map<UUID, Session> ALL = new HashMap<>();

    /** Ticks before a portal, an exit or the door may act again. */
    int cooldown;
    int lastX = Integer.MIN_VALUE, lastZ = Integer.MIN_VALUE;

    // timers in ticks: when one reaches zero, the thing happens
    int drone, steps, knock, phone, hum = 1, click = 120, blackout;
    public int steveTimer;

    /** Footsteps that follow the player, heard but never seen. */
    Vec3 walker;
    int walkerLife;
    /** A phone ringing somewhere in the offices. */
    Vec3 phoneAt;
    int phoneLife;

    /** Clicks left in the crackle of a lamp, and where that lamp is. */
    int crackles;
    Vec3 crackleAt;

    public SteveEntity steve;

    private Session(RandomSource random) {
        drone = random.nextIntBetweenInclusive(100, 300);
        steps = random.nextIntBetweenInclusive(1200, 2400);
        knock = random.nextIntBetweenInclusive(400, 900);
        phone = random.nextIntBetweenInclusive(2400, 4800);
        steveTimer = random.nextIntBetweenInclusive(600, 1200);
    }

    public static Session of(ServerPlayer player) {
        return ALL.computeIfAbsent(player.getUUID(), id -> new Session(player.getRandom()));
    }

    static void end(ServerPlayer player) {
        Flashlight.putOut(player);
        Session session = ALL.remove(player.getUUID());
        if (session != null && session.steve != null) session.steve.discard();
    }

    static void endAll() {
        ALL.clear();
        Flashlight.forgetAll();
    }
}
