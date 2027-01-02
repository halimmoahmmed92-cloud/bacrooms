package backrooms.test;

import backrooms.Backrooms;
import backrooms.Content;
import backrooms.Flashlight;
import backrooms.Stalker;
import backrooms.block.CeilingLightBlock;
import backrooms.block.ChalkMarkBlock;
import backrooms.block.FlashlightGlowBlock;
import backrooms.block.OldComputerBlock;
import backrooms.entity.CorpseEntity;
import backrooms.item.CassetteItem;
import backrooms.level.BeaconColour;
import backrooms.level.Halls;
import backrooms.level.Hunt;
import backrooms.level.HuntState;
import backrooms.level.Journals;
import backrooms.level.Portals;
import backrooms.level.Spots;
import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.decoration.painting.Painting;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.slf4j.LoggerFactory;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.level.storage.TagValueOutput;

/** Rules that do not need a level to run: portals, clues, chalk, flashlight light. */
public class RulesTest {
    @GameTest
    public void portalsMatchVersion8(GameTestHelper helper) {
        JsonParser.parseReader(new InputStreamReader(RulesTest.class.getResourceAsStream("/portals_v8.json"))).getAsJsonArray().forEach(line -> {
            JsonArray a = line.getAsJsonArray();
            boolean expected = a.get(4).getAsInt() == 1;
            if (Portals.isPortal(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt()) != expected) helper.fail("differs from version 8: " + line);
        });
        for (int density : new int[] {0, 1, 10, 100}) {
            int n = 0;
            for (int x = -50; x < 50; x++) for (int z = -50; z < 50; z++) if (Portals.isPortal(x, z, 987654321, density)) n++;
            helper.assertValueEqual(n, density * 100, "portals in 100 cells");
        }
        helper.succeed();
    }

    /** A world can begin on a portal. The player must take a step before anything happens. */
    @GameTest(maxTicks = 200)
    public void arrivingOnAPortalIsNotAStep(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        BlockPos floor = helper.absolutePos(new BlockPos(0, 0, 0));
        int seed = HuntState.get(level.getServer()).portalSeed(), density = level.getGameRules().get(Content.PORTAL_DENSITY);
        BlockPos portal = null, plain = null;
        for (BlockPos pos : BlockPos.betweenClosed(floor.offset(0, 0, 0), floor.offset(7, 0, 7))) {
            level.setBlockAndUpdate(pos, Blocks.SMOOTH_STONE.defaultBlockState());
            if (Portals.isPortal(pos.getX(), pos.getZ(), seed, density)) portal = pos.immutable();
            else plain = pos.immutable();
        }
        helper.assertTrue(level.dimension() == Level.OVERWORLD && portal != null, "no portal here to test with");
        Vec3 on = Vec3.atBottomCenterOf(portal.above()), off = Vec3.atBottomCenterOf(plain.above());
        ServerPlayer player = Players.join(level.getServer(), "sleeper", level, on);
        helper.startSequence().thenExecuteFor(40, () -> {
            player.setOnGround(true);
            helper.assertFalse(Backrooms.isInside(player), "fell in without a step");
        }).thenExecute(() -> Players.move(player, off.x, off.y, off.z)).thenExecuteFor(5, () -> player.setOnGround(true))
            .thenExecute(() -> {
                helper.assertFalse(Backrooms.isInside(player), "fell through an ordinary block");
                Players.move(player, on.x, on.y, on.z);
            }).thenWaitUntil(() -> {
                player.setOnGround(true);
                helper.assertTrue(Backrooms.isInside(player), "the portal did not open");
            }).thenExecute(() -> leave(player)).thenSucceed();
    }

    /** Follows the words of the real books from the bell, and checks that they lead to the real beacons. */
    @GameTest
    public void cluesLeadToTheBeacons(GameTestHelper helper) {
        ServerPlayer player = Players.join(helper.getLevel().getServer(), "clues", helper.getLevel(), helper.absoluteVec(Vec3.ZERO));
        for (int i = 0; i < 300; i++) {
            HuntState hunt = TestHunts.fresh();
            Hunt.start(hunt, player);
            Set<Direction> wings = new HashSet<>();
            StringBuilder text = new StringBuilder();
            for (int j = 0; j < Journals.ALL.size(); j++)
                for (Component page : Journals.book(hunt, j, 0).get(DataComponents.WRITTEN_BOOK_CONTENT).getPages(false)) text.append(page.getString()).append('\n');
            helper.assertTrue(!text.toString().contains("$("), "a clue was left blank");
            for (BeaconColour colour : BeaconColour.values()) {
                HuntState.Site site = hunt.site(colour);
                wings.add(site.wing());
                helper.assertTrue(site.turn().getAxis() != site.wing().getAxis(), "the turn goes back");
                helper.assertValueEqual(hunt.reception().relative(site.wing(), site.forward()).relative(site.turn(), site.sideways()), site.corner(), "beacon position");
                helper.assertTrue(site.forward() >= 80 && site.forward() <= 128 && site.sideways() >= 32 && site.sideways() <= 64, "distance out of range");
                helper.assertTrue(Math.floorMod(site.corner().getX(), 16) == 0 && Math.floorMod(site.corner().getZ(), 16) == 0, "room not on a chunk");
            }
            helper.assertValueEqual(wings.size(), 4, "one beacon in each wing");
        }
        leave(player);
        helper.succeed();
    }

    @GameTest
    public void huntSurvivesSaving(GameTestHelper helper) {
        ServerPlayer player = Players.join(helper.getLevel().getServer(), "saving", helper.getLevel(), helper.absoluteVec(Vec3.ZERO));
        HuntState hunt = TestHunts.fresh();
        Hunt.start(hunt, player);
        hunt.nextBody();
        Tag saved = TestHunts.codec().encodeStart(NbtOps.INSTANCE, hunt).getOrThrow();
        HuntState loaded = TestHunts.codec().parse(NbtOps.INSTANCE, saved).getOrThrow();
        helper.assertValueEqual(TestHunts.codec().encodeStart(NbtOps.INSTANCE, loaded).getOrThrow(), saved, "saved hunt");
        helper.assertValueEqual(loaded.reception(), hunt.reception(), "reception");
        helper.assertValueEqual(loaded.portalSeed(), hunt.portalSeed(), "portal seed");
        leave(player);
        helper.succeed();
    }

    @GameTest
    public void chalkPointsWhereYouLook(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        BlockPos floor = new BlockPos(3, 1, 3);
        helper.setBlock(floor, Blocks.STONE);
        helper.setBlock(floor.above(3), Blocks.STONE);
        ServerPlayer player = Players.join(level.getServer(), "chalk", level, helper.absoluteVec(new Vec3(3.5, 2, 1.5)));
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Content.CHALK, 64));
        int[] yaws = {180, -135, -90, -45, 0, 45, 90, 135};   // north, north-east, east ... north-west
        for (int i = 0; i < 8; i++) for (Direction side : List.of(Direction.UP, Direction.DOWN)) {
            player.snapTo(player.getX(), player.getY(), player.getZ(), yaws[i], 30);
            BlockPos support = helper.absolutePos(side == Direction.UP ? floor : floor.above(3)), mark = support.relative(side);
            place(player, support, side);
            BlockState state = level.getBlockState(mark);
            helper.assertTrue(state.is(Content.CHALK_MARK), "no mark on " + side);
            helper.assertValueEqual(state.getValue(ChalkMarkBlock.ROTATION), i, "direction on " + side);
            state.useWithoutItem(level, player, new BlockHitResult(Vec3.atCenterOf(mark), side, mark, false));
            helper.assertValueEqual(level.getBlockState(mark).getValue(ChalkMarkBlock.ROTATION), (i + 1) % 8, "turned mark");
            level.removeBlock(mark, false);
        }
        helper.assertValueEqual(player.getMainHandItem().getCount(), 64 - 16, "chalk used");
        place(player, helper.absolutePos(floor), Direction.SOUTH);
        BlockPos wall = helper.absolutePos(floor.south());
        helper.assertValueEqual(level.getBlockState(wall).getValue(ChalkMarkBlock.ROTATION), 0, "arrow on a wall points up");
        helper.setBlock(floor, Blocks.AIR);
        helper.assertTrue(level.getBlockState(wall).isAir(), "the mark stayed in the air");
        helper.assertTrue(level.getEntitiesOfClass(ItemEntity.class, new AABB(wall).inflate(3)).isEmpty(), "a mark dropped something");
        leave(player);
        helper.succeed();
    }

    private static void place(ServerPlayer player, BlockPos support, Direction side) {
        Vec3 point = Vec3.atCenterOf(support).relative(side, 0.5);
        player.getMainHandItem().useOn(new UseOnContext(player, InteractionHand.MAIN_HAND, new BlockHitResult(point, side, support, false)));
    }

    @GameTest(maxTicks = 200)
    public void flashlightLeavesNoLightBehind(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        ServerPlayer player = Players.join(level.getServer(), "torch", level, helper.absoluteVec(new Vec3(1.5, 3, 1.5)));
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Content.FLASHLIGHT));
        player.getInventory().setItem(20, new ItemStack(Content.BATTERY, 2));
        player.setNoGravity(true);
        BlockPos orphan = helper.absolutePos(new BlockPos(6, 6, 6));
        int[] before = {0};
        helper.startSequence()
            .thenExecute(() -> Flashlight.press(player, player.getMainHandItem()))
            .thenExecuteAfter(2, () -> {
                helper.assertTrue(player.getMainHandItem().has(Content.LIT), "the flashlight did not turn on");
                helper.assertValueEqual(glows(level, player), 1, "lights while it is on");
                player.snapTo(player.getX(), player.getY(), player.getZ(), 90, -20);
            })
            .thenExecuteAfter(2, () -> {
                helper.assertValueEqual(glows(level, player), 1, "lights after turning around");
                player.getMainHandItem().set(Content.CHARGE, 1);
            })
            .thenExecuteAfter(25, () -> {
                helper.assertValueEqual(Players.count(player, Content.BATTERY), 1, "batteries after changing one");
                helper.assertTrue(Flashlight.charge(player.getMainHandItem()) > 2000, "the new battery is not full");
                player.getInventory().clearOrCountMatchingItems(s -> s.is(Content.BATTERY), false, -1, player.inventoryMenu.getCraftSlots());
                player.getMainHandItem().set(Content.CHARGE, 1);
            })
            .thenExecuteAfter(25, () -> {
                helper.assertTrue(!player.getMainHandItem().has(Content.LIT), "it still burns without a battery");
                helper.assertValueEqual(glows(level, player), 0, "lights with an empty battery");
                Flashlight.press(player, player.getMainHandItem());
                helper.assertTrue(!player.getMainHandItem().has(Content.LIT), "it turned on with an empty battery");
                player.getMainHandItem().set(Content.CHARGE, 500);
            })
            .thenExecuteAfter(8, () -> Flashlight.press(player, player.getMainHandItem()))
            .thenExecuteAfter(2, () -> {
                helper.assertValueEqual(glows(level, player), 1, "lights before leaving");
                // a light that nobody holds, as after a crash
                level.setBlockAndUpdate(orphan, Content.FLASHLIGHT_GLOW.defaultBlockState());
                level.scheduleTick(orphan, Content.FLASHLIGHT_GLOW, FlashlightGlowBlock.CHECK);
                leave(player);
            })
            .thenExecuteAfter(25, () -> {
                helper.assertValueEqual(glows(level, player), 0, "lights after leaving the game");
                helper.assertTrue(level.getBlockState(orphan).isAir(), "the light of a crashed game stayed");
            })
            .thenSucceed();
    }

    private static int glows(ServerLevel level, ServerPlayer player) {
        int n = 0;
        for (BlockPos pos : BlockPos.betweenClosed(player.blockPosition().offset(-18, -18, -18), player.blockPosition().offset(18, 18, 18))) if (level.getBlockState(pos).is(Content.FLASHLIGHT_GLOW)) n++;
        return n;
    }

    /** Generates a piece of the level and counts what is in it. */
    @GameTest(maxTicks = 1200)
    public void theOfficesAreFurnished(GameTestHelper helper) {
        ServerLevel level = helper.getLevel().getServer().getLevel(Backrooms.LEVEL0);
        int chunks = 14, first = 100;
        for (int x = first - 2; x < first + chunks + 2; x++) for (int z = first - 2; z < first + chunks + 2; z++) level.setChunkForced(x, z, true);
        helper.startSequence().thenWaitUntil(() -> {
            for (int x = first; x < first + chunks; x++) for (int z = first; z < first + chunks; z++)
                helper.assertTrue(level.hasChunk(x, z) && level.areEntitiesLoaded(ChunkPos.pack(x, z)), "not generated yet");
        }).thenExecute(() -> {
            int walls = 0, exits = 0, lights = 0, barrels = 0, full = 0;
            Map<Block, Integer> ours = new HashMap<>();
            for (BlockPos pos : BlockPos.betweenClosed(first * 16, 0, first * 16, (first + chunks) * 16 - 1, 7, (first + chunks) * 16 - 1)) {
                BlockState state = level.getBlockState(pos);
                if (state.is(Content.WALLS)) walls++;
                if (state.is(Blocks.CRYING_OBSIDIAN)) exits++;
                if (state.getBlock() instanceof CeilingLightBlock && state.getValue(CeilingLightBlock.LIT)) lights++;
                if (isOurs(state.getBlock())) ours.merge(state.getBlock(), 1, Integer::sum);
                helper.assertTrue(!OLD_BUILDING_BLOCKS.contains(state.getBlock()), "a block of version 8 is left at " + pos + ": " + state);
                if (state.is(Blocks.BARREL)) {
                    barrels++;
                    if (level.getBlockEntity(pos) instanceof RandomizableContainerBlockEntity barrel && barrel.getLootTable() != null) {
                        full++;
                        helper.assertValueEqual(barrel.getLootTable().identifier(), Backrooms.id("barrel"), "loot of a barrel");
                    }
                }
            }
            Map<String, Integer> bodies = new TreeMap<>();
            AABB area = new AABB(first * 16, 0, first * 16, (first + chunks) * 16, 8, (first + chunks) * 16);
            List<CorpseEntity> all = level.getEntitiesOfClass(CorpseEntity.class, area);
            for (CorpseEntity body : all) {
                bodies.merge(body.posture() + "/" + body.clothes(), 1, Integer::sum);
                helper.assertTrue(!level.getBlockState(body.blockPosition().below()).isAir(), "a body floats at " + body.position());
            }
            LoggerFactory.getLogger("backrooms-test").info("in {} chunks: {} wall blocks, {} lights, {} exit blocks, {} barrels ({} with loot), {} bodies {}", chunks * chunks, walls, lights, exits, barrels, full, all.size(), bodies);
            walkEverywhere(helper, level, first * 16, chunks * 16);
            steveComesEverywhere(helper, level, first * 16, chunks * 16);
            Map<String, Integer> counted = new TreeMap<>();
            ours.forEach((block, count) -> counted.put(BuiltInRegistries.BLOCK.getKey(block).getPath(), count));
            LoggerFactory.getLogger("backrooms-test").info("built of {}", counted);
            for (Block block : BuiltInRegistries.BLOCK) if (isOurs(block) && block.asItem() != Items.AIR && block != Content.CHALK_MARK)
                helper.assertTrue(ours.containsKey(block), "the level never uses " + block);
            helper.assertTrue(lights > chunks * chunks, "almost no lights: " + lights);
            helper.assertTrue(walls > 5000, "almost no walls: " + walls);
            helper.assertTrue(!all.isEmpty(), "no bodies");
        }).thenIdle(110).thenExecute(() -> {   // paintings look for their wall every 100 ticks
            AABB area = new AABB(first * 16, 0, first * 16, (first + chunks) * 16, 32, (first + chunks) * 16);
            List<Painting> paintings = level.getEntitiesOfClass(Painting.class, area);
            helper.assertTrue(!paintings.isEmpty() && paintings.stream().allMatch(Painting::survives), "a painting hangs in the air");
            List<ItemEntity> litter = level.getEntitiesOfClass(ItemEntity.class, area);
            helper.assertTrue(litter.isEmpty(), "items on the floor: " + litter);
            for (int x = first - 2; x < first + chunks + 2; x++) for (int z = first - 2; z < first + chunks + 2; z++) level.setChunkForced(x, z, false);
        }).thenSucceed();
    }

    /** Nobody may be locked in: on foot, opening doors, nearly every free place leads to every other one. Also draws a map in the run folder. */
    private static void walkEverywhere(GameTestHelper helper, ServerLevel level, int first, int size) {
        int[][] group = new int[size][size];   // 0: blocked, -1: free, otherwise the number of its part
        StringBuilder map = new StringBuilder();
        int free = 0;
        for (int z = 0; z < size; z++) {
            for (int x = 0; x < size; x++) {
                BlockPos feet = new BlockPos(first + x, 2, first + z);
                if (isOpen(level, feet) && isOpen(level, feet.above())) {
                    group[x][z] = -1;
                    free++;
                }
                map.append(group[x][z] != 0 ? level.getBlockState(feet).getBlock() instanceof DoorBlock ? '+' : level.getBlockState(feet.atY(6)).isAir() ? ',' : ' ' : isOpen(level, feet.above()) ? 'o' : '#');
            }
            map.append('\n');
        }
        int parts = 0, largest = 0;
        List<String> closed = new ArrayList<>();
        Set<Integer> traps = new HashSet<>();
        for (int x = 0; x < size; x++) for (int z = 0; z < size; z++) {
            if (group[x][z] != -1) continue;
            int cells = 0;
            boolean border = false;
            ArrayDeque<int[]> next = new ArrayDeque<>();
            group[x][z] = ++parts;
            next.add(new int[] {x, z});
            while (!next.isEmpty()) {
                int[] at = next.poll();
                cells++;
                for (Direction side : Direction.Plane.HORIZONTAL) {
                    int nx = at[0] + side.getStepX(), nz = at[1] + side.getStepZ();
                    if (nx < 0 || nz < 0 || nx >= size || nz >= size) border = true;
                    else if (group[nx][nz] == -1) {
                        group[nx][nz] = parts;
                        next.add(new int[] {nx, nz});
                    }
                }
            }
            largest = Math.max(largest, cells);
            if (border || cells > 250) continue;
            traps.add(parts);
            if (cells >= 6) closed.add(cells + " at " + (first + x) + " " + (first + z));
        }
        try {
            Files.writeString(Path.of("level0-map.txt"), map);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        LoggerFactory.getLogger("backrooms-test").info("on foot: {} free places, {}% in one piece, closed parts: {}", free, 100 * largest / free, closed);
        helper.assertTrue(largest > free * 0.95, "only " + largest + " of " + free + " places are connected");
        // whoever falls in right above a closed corner still lands outside of it
        int above = 0;
        for (int x = 40; x < size - 40; x += 2) for (int z = 40; z < size - 40; z += 2) {
            if (!traps.contains(group[x][z])) continue;
            above++;
            BlockPos spot = BlockPos.containing(Spots.nearWithWayOut(level, first + x, first + z, 2, level.getRandom()));
            int landed = group[spot.getX() - first][spot.getZ() - first];
            helper.assertFalse(traps.contains(landed), "arrived in a closed corner at " + spot);
        }
        helper.assertTrue(above > 0, "no closed corner to test with");
        // whoever dies inside a wall leaves a body that can be reached
        int walls = 0;
        for (int x = 40; x < size - 40; x += 3) for (int z = 40; z < size - 40; z += 3) {
            if (Spots.at(level, first + x, first + z, false) != null) continue;
            walls++;
            Vec3 body = Spots.below(level, new Vec3(first + x + 0.5, 4, first + z + 0.5));
            helper.assertTrue(level.noCollision(new AABB(body.x - 0.2, body.y + 0.01, body.z - 0.2, body.x + 0.2, body.y + 0.4, body.z + 0.2)) && body.y < 6, "a body stuck in the wall at " + body);
        }
        helper.assertTrue(walls > 50, "only " + walls + " walls to test with");
    }

    /** Measures how long Steve looks for a place, in the same way as the game does, around players standing anywhere. */
    private static void steveComesEverywhere(GameTestHelper helper, ServerLevel level, int first, int size) {
        ServerPlayer inside = Players.join(level.getServer(), "prey", level, new Vec3(first + size / 2.0, 2, first + size / 2.0));
        RandomSource random = RandomSource.create(11);
        StringBuilder report = new StringBuilder();
        int[] search = {22, 20, 17, 14, 11};
        for (int lit = 0; lit <= 4; lit += 2) {
            int places = 150, never = 0;
            List<Integer> seconds = new ArrayList<>();
            for (int i = 0; i < places; i++) {
                Vec3 spot = null;
                while (spot == null) spot = Spots.at(level, first + 30 + random.nextInt(size - 60), first + 30 + random.nextInt(size - 60), false);
                inside.setPos(spot);
                inside.setYRot(random.nextFloat() * 360);
                inside.setXRot(0);
                int tick = 0;
                for (boolean found = false; !found && tick < 1200; tick++) for (int n = 0; n < 4 && !found; n++) {
                    Vec3 steve = Spots.tryNear(level, spot.x, spot.z, search[lit], random);
                    found = steve != null && Stalker.isGood(inside, steve, lit, tick > 100);
                }
                if (tick >= 1200) never++;
                else seconds.add(tick / 20);
            }
            Collections.sort(seconds);
            report.append(lit).append(" beacons: median ").append(seconds.get(seconds.size() / 2)).append(" s, nine in ten ").append(seconds.get(seconds.size() * 9 / 10)).append(" s, never ").append(never * 100 / places).append("%; ");
            helper.assertTrue(never < places / 5, "Steve cannot come near many places: " + report);
        }
        LoggerFactory.getLogger("backrooms-test").info("Steve looks for a place: {}", report);
        leave(inside);
    }

    private static final Set<Block> OLD_BUILDING_BLOCKS = Set.of(Blocks.STRIPPED_BAMBOO_BLOCK, Blocks.CUT_SANDSTONE, Blocks.SMOOTH_SANDSTONE, Blocks.MUSHROOM_STEM, Blocks.BROWN_MUSHROOM_BLOCK,
        Blocks.OCHRE_FROGLIGHT, Blocks.REDSTONE_LAMP, Blocks.OAK_STAIRS, Blocks.DRIPSTONE_BLOCK);

    private static boolean isOurs(Block block) {
        return BuiltInRegistries.BLOCK.getKey(block).getNamespace().equals(Backrooms.ID);
    }

    /** Every building block can be carried away and put back, tables join, and the computer on the desk still starts. */
    @GameTest
    public void theBlocksCanBeUsed(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        BlockPos at = new BlockPos(2, 2, 2);
        int count = 0;
        for (Block block : BuiltInRegistries.BLOCK) {
            if (!isOurs(block) || block.asItem() == Items.AIR || block == Content.CHALK_MARK) continue;
            List<ItemStack> drops = Block.getDrops(block.defaultBlockState(), level, helper.absolutePos(at), null, null, ItemStack.EMPTY);
            helper.assertTrue(drops.size() == 1 && drops.getFirst().is(block.asItem()), block + " drops " + drops);
            count++;
        }
        helper.assertValueEqual(count, 24, "building blocks");
        helper.setBlock(at, Content.OFFICE_TABLE);
        helper.setBlock(at.east(), Content.OFFICE_TABLE);
        helper.assertTrue(helper.getBlockState(at).getValue(PipeBlock.EAST) && helper.getBlockState(at.east()).getValue(PipeBlock.WEST) && !helper.getBlockState(at).getValue(PipeBlock.WEST), "the tables do not join");
        helper.assertTrue(helper.getBlockState(at).rotate(Rotation.CLOCKWISE_90).getValue(PipeBlock.SOUTH), "a turned table joins on the wrong side");
        helper.setBlock(at.above(), Content.OLD_COMPUTER);
        helper.useBlock(at.above());
        helper.assertTrue(helper.getBlockState(at.above()).getValue(OldComputerBlock.LIT), "the computer does not start");
        helper.useBlock(at.above());
        helper.assertTrue(!helper.getBlockState(at.above()).getValue(OldComputerBlock.LIT), "the computer does not stop");
        helper.succeed();
    }

    /** A computer takes a cassette, gives it back when asked or when the recording is over, and never loses or copies it. */
    @GameTest(maxTicks = 700)
    public void theComputersPlayCassettes(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        BlockPos at = new BlockPos(3, 2, 3);
        helper.setBlock(at, Content.OLD_COMPUTER);
        ServerPlayer player = Players.join(level.getServer(), "viewer", level, Vec3.atBottomCenterOf(helper.absolutePos(at.north(2))));
        player.setItemInHand(InteractionHand.MAIN_HAND, CassetteItem.of(2));
        helper.useBlock(at, player);
        helper.assertTrue(player.getMainHandItem().isEmpty(), "the cassette stayed in the hand");
        helper.assertValueEqual(helper.getBlockState(at).getValue(OldComputerBlock.TAPE), 2, "recording in the computer");
        helper.assertTrue(helper.getBlockState(at).getValue(OldComputerBlock.LIT), "the screen is dark");
        player.setItemInHand(InteractionHand.MAIN_HAND, CassetteItem.of(3));   // a second one does not fit: the first comes out
        helper.startSequence().thenExecuteAfter(40, () -> {
            helper.useBlock(at, player);
            helper.assertValueEqual(CassetteItem.recording(player.getMainHandItem()), 3, "cassette in the hand");
            helper.assertValueEqual(helper.getBlockState(at).getValue(OldComputerBlock.TAPE), 0, "recording after taking it out");
            helper.assertValueEqual(takeCassettes(helper, at), List.of(2), "cassettes on the floor");
            helper.useBlock(at, player);
        }).thenExecuteAfter(OldComputerBlock.LENGTH[3] - 20, () -> {   // longer than what was left of the first one
            helper.assertValueEqual(helper.getBlockState(at).getValue(OldComputerBlock.TAPE), 3, "recording that is still playing");
        }).thenExecuteAfter(25, () -> {
            helper.assertTrue(!helper.getBlockState(at).getValue(OldComputerBlock.LIT), "the screen is still on");
            helper.assertValueEqual(takeCassettes(helper, at), List.of(3), "cassettes after the end");
            player.setItemInHand(InteractionHand.MAIN_HAND, CassetteItem.of(1));
            helper.useBlock(at, player);
            level.destroyBlock(helper.absolutePos(at), false);
            helper.assertValueEqual(takeCassettes(helper, at), List.of(1), "cassettes of a broken computer");
            leave(player);
        }).thenSucceed();
    }

    private static List<Integer> takeCassettes(GameTestHelper helper, BlockPos at) {
        List<Integer> found = new ArrayList<>();
        for (ItemEntity item : helper.getLevel().getEntitiesOfClass(ItemEntity.class, new AABB(helper.absolutePos(at)).inflate(3))) {
            if (item.getItem().is(Content.CASSETTE)) for (int i = 0; i < item.getItem().getCount(); i++) found.add(CassetteItem.recording(item.getItem()));
            item.discard();
        }
        return found;
    }

    /** Some of the bodies the level places have a camera. Its light goes out with the cassette, and it stays that way after a restart. */
    @GameTest(maxTicks = 100)
    public void someExplorersHaveACamera(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        ServerPlayer player = Players.join(level.getServer(), "searcher", level, Vec3.atBottomCenterOf(helper.absolutePos(new BlockPos(2, 2, 2))));
        StructureTemplate template = level.getServer().getStructureTemplateManager().get(Backrooms.id("body_sit_a")).orElseThrow();
        BlockPos at = helper.absolutePos(new BlockPos(3, 2, 3));
        int cameras = 0;
        CorpseEntity kept = null;
        for (int i = 0; i < 120; i++) {
            template.placeInWorld(level, at, at, new StructurePlaceSettings(), level.getRandom(), 2);
            for (CorpseEntity body : level.getEntitiesOfClass(CorpseEntity.class, new AABB(at).inflate(4), b -> !b.isPlayer())) {
                if (body == kept) continue;
                helper.assertTrue(body.camera() != CorpseEntity.Camera.EMPTY, "a new body with an empty camera");
                boolean camera = body.camera() == CorpseEntity.Camera.RECORDING;
                if (camera) cameras++;
                body.search(player);
                helper.assertValueEqual(body.contents().countItem(Content.CASSETTE), camera ? 1 : 0, "cassettes in the pockets");
                if (camera && kept == null) kept = body;
                else body.discard();
            }
        }
        player.closeContainer();
        helper.assertTrue(cameras > 20 && cameras < 62, cameras + " cameras on 120 bodies");
        CorpseEntity body = kept;
        helper.startSequence().thenExecuteAfter(10, () -> {
            helper.assertTrue(body.camera() == CorpseEntity.Camera.RECORDING, "the light went out too early");
            for (int slot = 0; slot < body.contents().getContainerSize(); slot++) if (body.contents().getItem(slot).is(Content.CASSETTE)) body.contents().setItem(slot, ItemStack.EMPTY);
        }).thenExecuteAfter(10, () -> {
            helper.assertTrue(body.camera() == CorpseEntity.Camera.EMPTY, "the light still burns without a cassette");
            TagValueOutput saved = TagValueOutput.createWithContext(ProblemReporter.DISCARDING, level.registryAccess());
            body.saveWithoutId(saved);
            CorpseEntity again = new CorpseEntity(Content.CORPSE, level);
            again.load(TagValueInput.create(ProblemReporter.DISCARDING, level.registryAccess(), saved.buildResult()));
            helper.assertTrue(again.camera() == CorpseEntity.Camera.EMPTY, "the camera filled itself again");
            body.discard();
            leave(player);
        }).thenSucceed();
    }

    private static boolean isOpen(ServerLevel level, BlockPos pos) {
        return level.getBlockState(pos).getBlock() instanceof DoorBlock || Spots.isFree(level, pos) || level.getBlockState(pos).is(BlockTags.WOOL_CARPETS);
    }

    /** The hunt keeps its rooms out of the halls, so it must know every chunk a hall covers, before anyone has been there. */
    @GameTest(maxTicks = 400)
    public void theHuntKnowsWhereTheHallsAre(GameTestHelper helper) {
        ServerLevel level = helper.getLevel().getServer().getLevel(Backrooms.LEVEL0);
        Registry<Structure> structures = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        Map<String, Integer> found = new TreeMap<>();
        int avoided = 0, size = 30;
        for (int x = -400; x < -400 + size; x++) for (int z = 200; z < 200 + size; z++) {
            ChunkPos chunk = new ChunkPos(x, z);
            BlockPos corner = chunk.getWorldPosition().atY(1);
            boolean avoid = Halls.mayCover(level, corner);
            if (avoid) avoided++;
            for (StructureStart start : level.structureManager().startsForStructure(x, z, structure -> structures.getKey(structure).getNamespace().equals(Backrooms.ID))) {
                String name = structures.getKey(start.getStructure()).getPath();
                if (start.getChunkPos().equals(chunk)) found.merge(name, 1, Integer::sum);
                boolean hall = Set.of("great_hall", "archives", "cafeteria", "long_corridor").contains(name);
                if (hall && start.getBoundingBox().intersects(corner.getX(), corner.getZ(), corner.getX() + 15, corner.getZ() + 15)) helper.assertTrue(avoid, name + " covers chunk " + chunk);
            }
        }
        LoggerFactory.getLogger("backrooms-test").info("in {} chunks, {} are kept free for halls: {}", size * size, avoided, found);
        helper.assertTrue(avoided > 0 && avoided < size * size / 2, "chunks kept free: " + avoided);
        ServerPlayer player = Players.join(level.getServer(), "scout", helper.getLevel(), helper.absoluteVec(Vec3.ZERO));
        for (int i = 0; i < 400; i++) {
            player.setPos(i * 997, 2, -i * 613);   // only the numbers matter: nothing is generated there
            HuntState hunt = TestHunts.fresh();
            Hunt.start(hunt, player);
            helper.assertFalse(Halls.mayCover(level, hunt.reception()), "the Reception cuts a hall");
            for (BeaconColour colour : BeaconColour.values()) helper.assertFalse(Halls.mayCover(level, hunt.site(colour).corner()), "a beacon room cuts a hall");
        }
        leave(player);
        helper.succeed();
    }

    static void leave(ServerPlayer player) {
        player.level().getServer().getPlayerList().remove(player);
        ServerPlayConnectionEvents.DISCONNECT.invoker().onPlayDisconnect(player.connection, player.level().getServer());
    }
}
