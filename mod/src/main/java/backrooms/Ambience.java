package backrooms;

import backrooms.block.CeilingLightBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.util.Util;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** The sounds and small events around each player. Same timings as version 8, except the hum and the crackling of the lamps: players wanted more of them. */
final class Ambience {
    private static final int CEILING = 6;
    private static final Vec3[] DRONES = {new Vec3(9, 2, 3), new Vec3(-8, 2, -5), new Vec3(4, 1, -10), new Vec3(-3, 1, 9)};
    private static final Vec3[] PHONES = {new Vec3(22, 1, 6), new Vec3(-20, 1, -9), new Vec3(7, 1, -23), new Vec3(-8, 1, 21)};

    private Ambience() {}

    static void tick(ServerPlayer player, Session s) {
        RandomSource random = player.getRandom();
        Vec3 here = player.position();
        if (--s.drone <= 0) {
            s.drone = random.nextIntBetweenInclusive(160, 600);
            Sounds.play(player, Content.DRONE, here.add(Util.getRandom(DRONES, random)), 1.5F, 1);
        }
        if (--s.hum <= 0 && s.blackout <= 0) {
            s.hum = random.nextIntBetweenInclusive(165, 270);   // one hum lasts 160 ticks
            Sounds.play(player, Content.HUM, here, 0.56F, 1);
        }
        if (--s.click <= -40) startCrackle(s, here.add(0, 2, 0), random);   // no faulty lamp around: the ceiling above
        if (s.crackles > 0 && random.nextInt(3) == 0) {
            s.crackles--;
            Sounds.play(player, Content.SOFT_CLICK, s.crackleAt, 0.5F + 0.15F * random.nextFloat(), 0.85F + 0.35F * random.nextFloat());
        }
        if (--s.knock <= 0) s.knock = knock(player) ? random.nextIntBetweenInclusive(900, 2000) : 100;
        if (--s.blackout <= -3600 && random.nextFloat() < 0.0003F) startBlackout(player, s);
        steps(player, s);
        phone(player, s);
        if (random.nextInt(4) == 0) flicker(player, s);
    }

    /** Two to five clicks in a row, now, and then nothing for a few seconds. */
    private static void startCrackle(Session s, Vec3 at, RandomSource random) {
        s.click = random.nextIntBetweenInclusive(90, 240);
        s.crackles = random.nextIntBetweenInclusive(2, 5);
        s.crackleAt = at;
    }

    static void startBlackout(ServerPlayer player, Session s) {
        s.blackout = 160;
        s.hum = 1;
        Sounds.stop(player, Content.HUM);
        player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 160, 0, false, false));
        Sounds.play(player, Content.DRONE, player.position(), 1, 0.8F);
    }

    /** Knocking inside the nearest wall, in a random direction. */
    static boolean knock(ServerPlayer player) {
        ServerLevel level = player.level();
        Vec3 eyes = player.getEyePosition();
        int first = player.getRandom().nextInt(4);
        for (int i = 0; i < 4; i++) {
            Direction side = Direction.from2DDataValue(first + i);
            for (double d = 2; d <= 14; d += 0.5) {
                BlockPos pos = BlockPos.containing(eyes.relative(side, d));
                if (!level.getBlockState(pos).is(Content.WALLS)) continue;
                Sounds.play(player, Content.KNOCK, Vec3.atCenterOf(pos), 2, 1);
                return true;
            }
        }
        return false;
    }

    static void startSteps(ServerPlayer player, Session s) {
        s.steps = player.getRandom().nextIntBetweenInclusive(2400, 6000);
        s.walker = player.position().subtract(Vec3.directionFromRotation(0, player.getYRot()).scale(17));
        s.walkerLife = 120;
    }

    /** Footsteps that come closer from behind, and stop when you turn around. */
    private static void steps(ServerPlayer player, Session s) {
        if (--s.steps <= 0) startSteps(player, s);
        if (s.walker == null) return;
        Vec3 here = player.position(), ahead = here.add(Vec3.directionFromRotation(0, player.getYRot()).scale(20));
        if (--s.walkerLife <= 0 || s.walker.distanceTo(ahead) <= 20 || s.walker.distanceTo(here) <= 7) {
            s.walker = null;
        } else if (s.walkerLife % 8 == 0) {
            s.walker = s.walker.add(here.subtract(s.walker).multiply(1, 0, 1).normalize().scale(1.6));
            Sounds.play(player, Content.STEP, s.walker, 1.2F, 1);
        }
    }

    static void startPhone(ServerPlayer player, Session s) {
        s.phone = player.getRandom().nextIntBetweenInclusive(3600, 8400);
        s.phoneAt = player.position().add(Util.getRandom(PHONES, player.getRandom()));
        s.phoneLife = 900;
    }

    /** A phone rings in an office nearby, and hangs up when you get there. */
    private static void phone(ServerPlayer player, Session s) {
        if (--s.phone <= 0) startPhone(player, s);
        if (s.phoneAt == null) return;
        if (--s.phoneLife % 60 == 0) Sounds.play(player, Content.PHONE, s.phoneAt, 2, 1);
        boolean reached = player.position().distanceTo(s.phoneAt) <= 6;
        if (reached) Sounds.stop(player, Content.PHONE);
        if (reached || s.phoneLife <= 0) s.phoneAt = null;
    }

    /** The ceiling lights stand in pairs on a grid of 8 blocks. Now and then, some of them fail or come back, and the near ones crackle. */
    private static void flicker(ServerPlayer player, Session s) {
        ServerLevel level = player.level();
        RandomSource random = player.getRandom();
        int x = Math.floorDiv(player.getBlockX(), 8) * 8, z = Math.floorDiv(player.getBlockZ(), 8) * 8;
        for (int i = -3; i <= 3; i++) for (int j = -3; j <= 3; j++) for (int lamp = 3; lamp <= 4; lamp++) {
            if (random.nextFloat() >= 0.12F) continue;
            BlockPos pos = new BlockPos(x + i * 8 + lamp, CEILING, z + j * 8 + 3);
            BlockState state = level.isLoaded(pos) ? level.getBlockState(pos) : null;
            if (state == null || !state.is(Content.FAULTY_LIGHT)) continue;
            level.setBlockAndUpdate(pos, state.cycle(CeilingLightBlock.LIT));
            if (s.click <= 0 && pos.closerToCenterThan(player.position(), 9)) startCrackle(s, Vec3.atCenterOf(pos), random);
        }
    }
}
