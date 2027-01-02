package backrooms;

import backrooms.block.FlashlightGlowBlock;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Unit;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** The light of every flashlight that is on: one invisible glowing block per player, at the end of the beam. */
public final class Flashlight {
    /** One battery lasts two minutes. */
    public static final int FULL = 2400;
    private static final int STEP = 20, REACH = 16;
    private static final Map<UUID, GlobalPos> GLOWS = new HashMap<>();
    /** When each player last pressed the button, so that holding it down counts as one press. */
    private static final Map<UUID, Long> PRESSED = new HashMap<>();

    private Flashlight() {}

    public static void press(ServerPlayer player, ItemStack flashlight) {
        long now = player.level().getGameTime();
        Long last = PRESSED.put(player.getUUID(), now);
        if (last != null && now - last <= 5 && now >= last) return;
        if (flashlight.has(Content.LIT)) {
            flashlight.remove(Content.LIT);
            click(player, 0.5F, 1.2F);
        } else if (charge(flashlight) > 0 || reload(player, flashlight)) {
            flashlight.set(Content.LIT, Unit.INSTANCE);
            click(player, 0.5F, 1.6F);
            player.sendOverlayMessage(Component.translatable("message.backrooms.battery", Component.literal(charge(flashlight) * 100 / FULL + "%").withStyle(ChatFormatting.YELLOW)).withStyle(ChatFormatting.GRAY));
        }
    }

    static void tick(ServerPlayer player) {
        ItemStack flashlight = held(player);
        if (flashlight != null && player.tickCount % STEP == 0) drain(player, flashlight);
        if (flashlight != null && flashlight.has(Content.LIT) && player.isAlive() && !player.isSpectator()) shine(player);
        else putOut(player);
    }

    private static ItemStack held(ServerPlayer player) {
        for (InteractionHand hand : InteractionHand.values()) {
            ItemStack stack = player.getItemInHand(hand);
            if (stack.is(Content.FLASHLIGHT) && stack.has(Content.LIT)) return stack;
        }
        return null;
    }

    private static void drain(ServerPlayer player, ItemStack flashlight) {
        int left = Math.max(0, charge(flashlight) - STEP);
        flashlight.set(Content.CHARGE, left);
        if (left == 0 && !reload(player, flashlight)) flashlight.remove(Content.LIT);
    }

    /** Puts a new battery in, or says there is none. */
    private static boolean reload(ServerPlayer player, ItemStack flashlight) {
        if (takeBattery(player)) {
            flashlight.set(Content.CHARGE, FULL);
            click(player, 0.6F, 1.4F);
            return true;
        }
        player.sendOverlayMessage(Component.translatable("message.backrooms.battery_empty").withStyle(ChatFormatting.RED));
        click(player, 0.5F, 0.8F);
        return false;
    }

    public static boolean takeBattery(ServerPlayer player) {
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (stack.is(Content.BATTERY)) {
                stack.consume(1, player);
                return true;
            }
        }
        return false;
    }

    public static int charge(ItemStack flashlight) {
        return flashlight.getOrDefault(Content.CHARGE, FULL);
    }

    private static void click(ServerPlayer player, float volume, float pitch) {
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.LEVER_CLICK, SoundSource.PLAYERS, volume, pitch);
    }

    // ---------- the light itself ----------
    private static void shine(ServerPlayer player) {
        ServerLevel level = player.level();
        Vec3 eyes = player.getEyePosition(), look = player.getLookAngle();
        double reach = level.clip(new ClipContext(eyes, eyes.add(look.scale(REACH)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getLocation().distanceTo(eyes);
        BlockPos spot = null;
        for (double d = 0; d <= reach; d += 0.5) {
            BlockPos pos = BlockPos.containing(eyes.add(look.scale(d)));
            BlockState state = level.getBlockState(pos);
            if (state.isAir() || state.is(Content.FLASHLIGHT_GLOW)) spot = pos;
        }
        GlobalPos old = GLOWS.get(player.getUUID()), now = spot == null ? null : GlobalPos.of(level.dimension(), spot);
        if (now == null) putOut(player);
        else if (!now.equals(old)) {
            GLOWS.put(player.getUUID(), now);
            if (!level.getBlockState(spot).is(Content.FLASHLIGHT_GLOW)) level.setBlock(spot, Content.FLASHLIGHT_GLOW.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
            level.scheduleTick(spot, Content.FLASHLIGHT_GLOW, FlashlightGlowBlock.CHECK);
            remove(level.getServer(), old);
        }
    }

    public static void putOut(ServerPlayer player) {
        GlobalPos old = GLOWS.remove(player.getUUID());
        if (old != null) remove(player.level().getServer(), old);
    }

    private static void remove(MinecraftServer server, GlobalPos glow) {
        if (glow == null || isUsed(glow.dimension(), glow.pos())) return;
        ServerLevel level = server.getLevel(glow.dimension());
        if (level != null && level.isLoaded(glow.pos()) && level.getBlockState(glow.pos()).is(Content.FLASHLIGHT_GLOW))
            level.setBlock(glow.pos(), Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
    }

    public static boolean isUsed(ResourceKey<Level> level, BlockPos pos) {
        return GLOWS.containsValue(GlobalPos.of(level, pos));
    }

    static void forgetAll() {
        GLOWS.clear();
        PRESSED.clear();
    }
}
