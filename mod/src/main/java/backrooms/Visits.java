package backrooms;

import backrooms.level.Hunt;
import backrooms.level.HuntState;
import backrooms.level.Portals;
import backrooms.level.Spots;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.Vec3;

/** Falling in, getting out, and what every player in the Backrooms goes through each tick. */
public final class Visits {
    private Visits() {}

    static void tick(ServerPlayer player, Session session) {
        if (session.cooldown > 0) session.cooldown--;
        if (player.level().dimension() == Level.OVERWORLD) {
            if (session.cooldown == 0 && player.onGround()) checkPortal(player, session);
        } else if (Backrooms.isInside(player)) {
            if (!player.getAttachedOrCreate(Content.VISITOR).kit()) {
                giveKit(player);
                player.modifyAttached(Content.VISITOR, v -> new Visitor(true, v.entrance()));
            }
            HuntState hunt = HuntState.get(player.level().getServer());
            if (!hunt.started()) Hunt.start(hunt, player);
            Ambience.tick(player, session);
            Stalker.tick(player, session, hunt.litCount());
            if (session.cooldown == 0) checkFloor(player, session);
        }
    }

    private static void checkPortal(ServerPlayer player, Session session) {
        int x = player.getBlockX(), z = player.getBlockZ();
        if (x == session.lastX && z == session.lastZ) return;
        boolean justArrived = session.lastX == Integer.MIN_VALUE;   // joining the game on a portal is not a step onto it
        session.lastX = x;
        session.lastZ = z;
        if (justArrived) return;
        ServerLevel level = player.level();
        if (Portals.isPortal(x, z, HuntState.get(level.getServer()).portalSeed(), level.getGameRules().get(Content.PORTAL_DENSITY))) enter(player);
    }

    private static void checkFloor(ServerPlayer player, Session session) {
        BlockState floor = player.level().getBlockState(BlockPos.containing(player.getX(), player.getY() - 0.5, player.getZ()));
        if (floor.is(Blocks.CRYING_OBSIDIAN)) leave(player);
        else if (floor.is(Blocks.REINFORCED_DEEPSLATE)) nextLevel(player, session);
    }

    public static void giveKit(ServerPlayer player) {
        for (ItemStack stack : List.of(new ItemStack(Content.FLASHLIGHT), new ItemStack(Content.BATTERY), new ItemStack(Content.CHALK, 16)))
            if (!player.addItem(stack)) Block.popResource(player.level(), player.blockPosition(), stack);
    }

    /** Drops a player into the Backrooms, under the place where they stand. */
    public static void enter(ServerPlayer player) {
        ServerLevel level0 = player.level().getServer().getLevel(Backrooms.LEVEL0);
        if (level0 == null || Backrooms.isInside(player)) return;
        Visitor.Entrance entrance = new Visitor.Entrance(player.level().dimension(), player.position(), player.getYRot());
        player.setAttached(Content.VISITOR, new Visitor(player.getAttachedOrCreate(Content.VISITOR).kit(), Optional.of(entrance)));
        Session.of(player).cooldown = 100;
        Vec3 spot = Spots.nearWithWayOut(level0, player.getX(), player.getZ(), 8, player.getRandom());
        travel(player, new TeleportTransition(level0, spot, Vec3.ZERO, player.getYRot(), player.getXRot(), TeleportTransition.DO_NOTHING));
        Sounds.play(player, SoundEvents.PORTAL_TRAVEL, player.position(), 0.4F, 0.5F);
        player.sendOverlayMessage(Component.translatable("message.backrooms.enter").withStyle(ChatFormatting.YELLOW));
    }

    /** Brings a player back to where they fell in, or to the world spawn if they came some other way. */
    public static void leave(ServerPlayer player) {
        if (!Backrooms.isInside(player)) return;
        Session.of(player).cooldown = 200;
        Visitor.Entrance entrance = player.getAttachedOrCreate(Content.VISITOR).entrance().orElse(null);
        ServerLevel home = entrance == null ? null : player.level().getServer().getLevel(entrance.level());
        travel(player, home == null ? TeleportTransition.createDefault(player, TeleportTransition.DO_NOTHING)
            : new TeleportTransition(home, entrance.pos(), Vec3.ZERO, entrance.yaw(), 0, TeleportTransition.DO_NOTHING));
    }

    private static void travel(ServerPlayer player, TeleportTransition transition) {
        player.stopRiding();
        player.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0, false, false));
        player.teleport(transition);
    }

    /**
     * PLACEHOLDER: the next level goes here. Called when a player steps through the door behind the Reception desk, once all four beacons are lit.
     * When the next dimension exists, replace the body with a travel(...) into it.
     */
    private static void nextLevel(ServerPlayer player, Session session) {
        session.cooldown = 60;
        player.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0, false, false));
        player.connection.send(new ClientboundSetTitlesAnimationPacket(10, 50, 20));
        player.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatable("message.backrooms.next_level.subtitle").withStyle(ChatFormatting.GRAY)));
        player.connection.send(new ClientboundSetTitleTextPacket(Component.translatable("message.backrooms.next_level").withStyle(ChatFormatting.YELLOW)));
        Sounds.play(player, Content.DRONE, player.position(), 1.5F, 0.6F);
        player.teleportTo(player.getX(), player.getY(), player.getZ() + 3);
    }
}
