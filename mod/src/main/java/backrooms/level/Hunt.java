package backrooms.level;

import backrooms.Backrooms;
import backrooms.Content;
import backrooms.Flashlight;
import backrooms.Session;
import backrooms.block.WingBeaconBlock;
import backrooms.entity.CorpseEntity;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.util.Util;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.painting.Painting;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.AABB;

/** Places the Reception and the four beacon rooms, lights the beacons and opens the way out. */
public final class Hunt {
    private static final int CHUNK = 16, FLOOR = 1;
    /** Inside each beacon room, and the door behind the Reception desk. */
    static final BlockPos BEACON = new BlockPos(8, 1, 8), BELL = new BlockPos(8, 2, 8);
    private static final int PLACE = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;

    private Hunt() {}

    /** Chooses where everything is, around the first player inside: a Reception 4 to 6 chunks away, then one beacon in each wing. */
    public static void start(HuntState hunt, ServerPlayer player) {
        ServerLevel level = player.level().getServer().getLevel(Backrooms.LEVEL0);
        for (int tries = 0; ; tries++) {
            BlockPos reception = new BlockPos(centre(player.getBlockX(), player.getRandom()), FLOOR, centre(player.getBlockZ(), player.getRandom()));
            List<HuntState.Site> sites = chooseSites(level, reception, player.getRandom());
            boolean clear = !Halls.mayCover(level, reception) && sites.stream().noneMatch(site -> Halls.mayCover(level, site.corner()));
            if (!clear && tries < 200) continue;
            hunt.begin(reception, sites);
            return;
        }
    }

    /** In the order of the colours. Looks for places that no hall covers; a wing may have none, and then the whole hunt is drawn again. */
    private static List<HuntState.Site> chooseSites(ServerLevel level, BlockPos reception, RandomSource random) {
        List<Direction> wings = new ArrayList<>(List.of(Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST));
        Util.shuffle(wings, random);
        List<HuntState.Site> sites = new ArrayList<>();
        for (Direction wing : wings) {
            HuntState.Site site;
            int tries = 0;
            do {
                int forward = random.nextIntBetweenInclusive(5, 8) * CHUNK, sideways = random.nextIntBetweenInclusive(2, 4) * CHUNK;
                Direction turn = random.nextBoolean() ? wing.getClockWise() : wing.getCounterClockWise();
                site = new HuntState.Site(reception.relative(wing, forward).relative(turn, sideways), wing, forward, turn, sideways);
            } while (Halls.mayCover(level, site.corner()) && ++tries < 20);
            sites.add(site);
        }
        return sites;
    }

    private static int centre(int coordinate, RandomSource random) {
        int offset = random.nextIntBetweenInclusive(4, 6);
        return (Math.floorDiv(coordinate, CHUNK) + (random.nextBoolean() ? offset : -offset)) * CHUNK;
    }

    public static BlockPos bell(HuntState hunt) {
        return hunt.reception().offset(BELL);
    }

    /** Once a second: builds the rooms players come near, and keeps their lights in step with the hunt. */
    public static void update(MinecraftServer server) {
        ServerLevel level = server.getLevel(Backrooms.LEVEL0);
        if (level == null) return;
        HuntState hunt = HuntState.get(server);
        if (hunt.oldRooms().removeIf(corner -> isLoaded(level, corner) && goDark(level, corner))) hunt.setDirty();
        if (!hunt.started()) return;
        if (isLoaded(level, hunt.reception())) updateReception(level, hunt);
        boolean pulse = server.getTickCount() % 80 == 0;
        for (BeaconColour colour : BeaconColour.values()) {
            BlockPos corner = hunt.site(colour).corner();
            if (!isLoaded(level, corner)) continue;
            BlockPos base = corner.offset(BEACON);
            BlockState state = level.getBlockState(base);
            if (!(state.is(Content.WING_BEACON) && state.getValue(WingBeaconBlock.COLOUR) == colour) && !build(level, corner, "beacon_" + colour.getSerializedName())) continue;
            setLit(level, base, hunt.isLit(colour));
            setLit(level, base.above(), hunt.isLit(colour));
            if (pulse) level.playSound(null, base.above(), SoundEvents.BEACON_AMBIENT, SoundSource.AMBIENT, 1.8F, 0.6F);
        }
    }

    private static void updateReception(ServerLevel level, HuntState hunt) {
        BlockPos corner = hunt.reception();
        if (!level.getBlockState(lamp(corner, BeaconColour.RED)).is(Content.SIGNAL_LAMP) && !build(level, corner, "reception")) return;
        for (BeaconColour colour : BeaconColour.values()) setLit(level, lamp(corner, colour), hunt.isLit(colour));
        if (hunt.escapeOpen() && !isDoorOpen(level, corner)) {
            fill(level, corner, 6, 1, 4, 9, 4, 4, Blocks.CONCRETE.black());
            fill(level, corner, 7, 1, 5, 8, 3, 5, Blocks.AIR);
            fill(level, corner, 7, 0, 5, 8, 0, 5, Blocks.REINFORCED_DEEPSLATE);
        }
    }

    private static BlockPos lamp(BlockPos corner, BeaconColour colour) {
        return corner.offset(colour.lamp, 3, 5);
    }

    static boolean isDoorOpen(ServerLevel level, BlockPos reception) {
        return level.getBlockState(reception.offset(7, 0, 5)).is(Blocks.REINFORCED_DEEPSLATE);
    }

    private static void setLit(ServerLevel level, BlockPos pos, boolean lit) {
        BlockState state = level.getBlockState(pos);
        if (state.hasProperty(BlockStateProperties.LIT) && state.getValue(BlockStateProperties.LIT) != lit) level.setBlock(pos, state.setValue(BlockStateProperties.LIT, lit), Block.UPDATE_CLIENTS);
    }

    private static void fill(ServerLevel level, BlockPos corner, int x1, int y1, int z1, int x2, int y2, int z2, Block block) {
        for (BlockPos pos : BlockPos.betweenClosed(corner.offset(x1, y1, z1), corner.offset(x2, y2, z2))) level.setBlock(pos, block.defaultBlockState(), PLACE);
    }

    /** A room of an earlier hunt: its lights go out, its beacon becomes plain stone and its door closes. */
    private static boolean goDark(ServerLevel level, BlockPos corner) {
        if (level.getBlockState(corner.offset(BEACON)).is(Content.WING_BEACON)) {
            level.setBlock(corner.offset(BEACON), Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState(), PLACE);
            level.setBlock(corner.offset(BEACON).above(), Blocks.AIR.defaultBlockState(), PLACE);
        }
        if (isDoorOpen(level, corner)) fill(level, corner, 7, 0, 5, 8, 3, 5, Blocks.CONCRETE.black());
        for (BeaconColour colour : BeaconColour.values()) setLit(level, lamp(corner, colour), false);
        return true;
    }

    private static boolean isLoaded(ServerLevel level, BlockPos corner) {
        ChunkPos chunk = ChunkPos.containing(corner);
        return level.hasChunk(chunk.x(), chunk.z()) && level.areEntitiesLoaded(chunk.pack());
    }

    /** Replaces one chunk of offices by a room. Waits while somebody is standing there. */
    private static boolean build(ServerLevel level, BlockPos corner, String room) {
        AABB box = new AABB(corner).expandTowards(CHUNK - 1, 6, CHUNK - 1);
        if (!level.getEntitiesOfClass(Player.class, box, player -> !player.isSpectator()).isEmpty()) return false;
        StructureTemplate template = level.getServer().getStructureTemplateManager().get(Backrooms.id(room)).orElse(null);
        if (template == null) return false;
        level.getEntitiesOfClass(Painting.class, box).forEach(Entity::discard);
        level.getEntitiesOfClass(CorpseEntity.class, box, body -> !body.isPlayer()).forEach(Entity::discard);
        template.placeInWorld(level, corner, corner, new StructurePlaceSettings(), level.getRandom(), PLACE);
        // what is left of a player is never lost: it moves to a free place in the new room
        for (CorpseEntity body : level.getEntitiesOfClass(CorpseEntity.class, box))
            if (!Spots.isFree(level, body.blockPosition())) body.setPos(Spots.near(level, corner.getX() + 8, corner.getZ() + 8, 6, level.getRandom()));
        return true;
    }

    public static void touch(ServerPlayer player, BlockPos base, BeaconColour colour) {
        MinecraftServer server = player.level().getServer();
        HuntState hunt = HuntState.get(server);
        ServerLevel level = player.level();
        if (!Backrooms.isInside(player) || !hunt.started() || !hunt.site(colour).corner().offset(BEACON).equals(base)) {
            whisper(player, "message.backrooms.beacon.dead");
            return;
        }
        if (hunt.isLit(colour)) {
            whisper(player, "message.backrooms.beacon.burning");
            return;
        }
        if (!Flashlight.takeBattery(player)) {
            level.playSound(null, base, SoundEvents.DISPENSER_FAIL, SoundSource.BLOCKS, 0.8F, 0.6F);
            whisper(player, "message.backrooms.beacon.no_power");
            return;
        }
        hunt.light(colour);
        server.getPlayerList().broadcastSystemMessage(tagged(Component.translatable("message.backrooms.beacon.lit", player.getDisplayName(), colour.title(), hunt.litCount())), false);
        level.playSound(null, base, SoundEvents.BEACON_ACTIVATE, SoundSource.AMBIENT, 3, 0.7F);
        for (ServerPlayer other : level.players()) {
            if (hunt.escapeOpen()) other.sendSystemMessage(tagged(Component.translatable("message.backrooms.all_lit")));
            else other.sendSystemMessage(Component.translatable("message.backrooms.closer").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
            Session.of(other).steveTimer = other.getRandom().nextIntBetweenInclusive(60, 240);
            other.connection.send(new ClientboundSoundPacket(Content.DRONE, SoundSource.AMBIENT, other.getX(), other.getY(), other.getZ(), 1.5F, 0.8F, other.getRandom().nextLong()));
        }
        update(server);
    }

    public static void reset(MinecraftServer server) {
        HuntState.get(server).reset();
        server.getPlayerList().broadcastSystemMessage(tagged(Component.translatable("message.backrooms.reset")), false);
        update(server);
    }

    private static void whisper(ServerPlayer player, String key) {
        player.sendSystemMessage(Component.translatable(key).withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }

    private static Component tagged(Component message) {
        return Component.empty().append(Component.literal("[Backrooms] ").withStyle(ChatFormatting.YELLOW)).append(message);
    }
}
