package backrooms.test;

import backrooms.Backrooms;
import backrooms.Content;
import backrooms.Session;
import backrooms.Stalker;
import backrooms.Visits;
import backrooms.block.SignalLampBlock;
import backrooms.block.WingBeaconBlock;
import backrooms.entity.CorpseEntity;
import backrooms.entity.SteveEntity;
import backrooms.level.BeaconColour;
import backrooms.level.Hunt;
import backrooms.level.HuntState;
import backrooms.level.Journals;
import backrooms.level.Spots;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.ProblemReporter;
import net.minecraft.util.Unit;
import net.minecraft.world.Container;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.level.storage.TagValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.slf4j.LoggerFactory;

/** One whole visit to the Backrooms, step by step, with two players: kit, rooms, beacons, journals, Steve, death and a new hunt. */
public class StoryTest {
    private GameTestHelper helper;
    private MinecraftServer server;
    private ServerLevel level;
    private HuntState hunt;
    private ServerPlayer ana, ben;
    private CorpseEntity body;
    private HuntState.Site[] oldSites;
    private BlockPos oldReception;
    private double firstDistance;
    private Vec3 place;
    private final List<CorpseEntity> explorers = new ArrayList<>();
    private List<ItemStack> carried;

    @GameTest(maxTicks = 20000)
    public void aWholeVisit(GameTestHelper test) {
        helper = test;
        server = test.getLevel().getServer();
        level = server.getLevel(Backrooms.LEVEL0);
        check(level != null, "the Backrooms dimension does not exist");
        // a test server keeps almost nothing moving around its players; a real one does
        server.getPlayerList().setViewDistance(8);
        server.getPlayerList().setSimulationDistance(6);
        hunt = HuntState.get(server);
        if (hunt.started()) Hunt.reset(server);   // the test world remembers the last run
        test.startSequence()
            .thenExecute(() -> {
                ana = Players.join(server, "Ana", level, new Vec3(8.5, 2, 8.5));
                ben = Players.join(server, "Ben", level, new Vec3(10.5, 2, 8.5));
            })
            .thenExecuteAfter(5, this::kitAndPlaces)
            .thenWaitUntil(this::roomsAreBuilt)
            .thenExecute(this::beaconWithoutBattery)
            .thenExecute(() -> {
                oneBeacon();
                explorersCarryTheJournals();
            })
            .thenExecuteAfter(2, this::otherBeacons)
            .thenExecuteAfter(2, this::doorIsOpen)
            .thenExecute(this::callSteve)
            .thenWaitUntil(() -> helper.assertTrue(Session.of(ana).steve != null, "Steve never came"))
            .thenExecute(this::steveAppearedUnseen)
            .thenExecuteAfter(120, this::steveCameCloser)
            .thenExecuteAfter(10, this::steveLeftWhenSeen)
            .thenExecute(this::dieWithFullPockets)
            .thenExecuteAfter(3, this::everythingIsInTheBodyOnce)
            .thenExecute(this::bodySurvivesSaving)
            .thenExecute(this::benTakesEverything)
            .thenExecuteAfter(3, () -> check(body.isRemoved(), "the empty body is still there"))
            .thenExecute(this::newHunt)
            .thenExecuteAfter(45, this::oldRoomsAreDark)
            .thenExecute(this::leaving)
            .thenSucceed();
    }

    private void check(boolean ok, String message) {
        helper.assertTrue(ok, message);
    }

    private void kitAndPlaces() {
        for (ServerPlayer p : List.of(ana, ben)) {
            check(Players.count(p, Content.FLASHLIGHT) == 1 && Players.count(p, Content.BATTERY) == 1 && Players.count(p, Content.CHALK) == 16, "wrong kit: " + p.getInventory().getNonEquipmentItems().subList(0, 4));
        }
        check(hunt.started(), "the hunt did not start");
        // a room is never built around somebody: for this test, keep them all away from the two players
        while (corners().stream().anyMatch(c -> Math.abs(c.getX()) <= 64 && Math.abs(c.getZ()) <= 64)) {
            Hunt.reset(server);
            Hunt.start(hunt, ana);
        }
        for (BlockPos corner : corners()) level.setChunkForced(corner.getX() >> 4, corner.getZ() >> 4, true);
    }

    private List<BlockPos> corners() {
        List<BlockPos> corners = new ArrayList<>(List.of(hunt.reception()));
        for (BeaconColour c : BeaconColour.values()) corners.add(hunt.site(c).corner());
        return corners;
    }

    private BlockPos base(BeaconColour colour) {
        return hunt.site(colour).corner().offset(8, 1, 8);
    }

    private void roomsAreBuilt() {
        for (BeaconColour c : BeaconColour.values()) {
            BlockState lower = level.getBlockState(base(c)), upper = level.getBlockState(base(c).above());
            helper.assertTrue(lower.is(Content.WING_BEACON) && lower.getValue(WingBeaconBlock.COLOUR) == c && !lower.getValue(WingBeaconBlock.LIT), "no " + c + " beacon: " + lower + ", chunk loaded: " + level.hasChunkAt(base(c)) + ", entities loaded: " + level.areEntitiesLoaded(ChunkPos.containing(base(c)).pack()));
            helper.assertTrue(upper.is(Content.WING_BEACON) && upper.getValue(WingBeaconBlock.HALF) == DoubleBlockHalf.UPPER, "no glass on " + c);
        }
        helper.assertTrue(level.getBlockState(hunt.reception().offset(5, 3, 5)).is(Content.SIGNAL_LAMP), "no Reception");
        helper.assertTrue(level.getBlockState(Hunt.bell(hunt)).is(Blocks.BELL), "the bell is not where the compass points: " + level.getBlockState(Hunt.bell(hunt)));
    }

    private void touch(ServerPlayer player, BeaconColour colour, boolean top) {
        BlockPos pos = top ? base(colour).above() : base(colour);
        level.getBlockState(pos).useWithoutItem(level, player, new BlockHitResult(Vec3.atCenterOf(pos), Direction.NORTH, pos, false));
    }

    private void beaconWithoutBattery() {
        ana.getInventory().clearOrCountMatchingItems(s -> s.is(Content.BATTERY), false, -1, ana.inventoryMenu.getCraftSlots());
        touch(ana, BeaconColour.RED, false);
        check(hunt.litCount() == 0, "a beacon burns without a battery");
    }

    private void oneBeacon() {
        ana.getInventory().setItem(30, new ItemStack(Content.BATTERY, 4));
        touch(ana, BeaconColour.RED, true);
        touch(ben, BeaconColour.RED, false);
        check(hunt.litCount() == 1 && hunt.isLit(BeaconColour.RED), "the red beacon does not burn");
        check(Players.count(ana, Content.BATTERY) == 3 && Players.count(ben, Content.BATTERY) == 1, "wrong number of batteries used");
        check(level.getBlockState(base(BeaconColour.RED).above()).getValue(WingBeaconBlock.LIT), "the glass is dark");
        check(level.getBlockState(hunt.reception().offset(5, 3, 5)).getValue(SignalLampBlock.LIT) && !level.getBlockState(hunt.reception().offset(6, 3, 5)).getValue(SignalLampBlock.LIT), "wrong lamps in the Reception");
        check(!level.getBlockState(hunt.reception().offset(7, 0, 5)).is(Blocks.REINFORCED_DEEPSLATE), "the door opened too early");
    }

    private void explorersCarryTheJournals() {
        for (int i = 0; i < 40; i++) {
            CorpseEntity explorer = new CorpseEntity(Content.CORPSE, level);
            explorer.snapTo(8.5, 2, 6.5, 0, 0);
            level.addFreshEntity(explorer);
            explorers.add(explorer);
            explorer.search(ana);
            check(ana.containerMenu instanceof ChestMenu, "no inventory window");
            ItemStack book = explorer.contents().getItem(13);
            if (i < 8) {
                WrittenBookContent content = book.get(DataComponents.WRITTEN_BOOK_CONTENT);
                check(content != null && content.author().equals(Journals.ALL.get(i).author()) && content.generation() == 0, "body " + i + " does not carry journal " + i);
            }
            List<ItemStack> first = copy(explorer.contents());
            check(!first.isEmpty(), "empty pockets");
            explorer.search(ben);
            check(ItemStack.listMatches(first, copy(explorer.contents())), "a second player sees other items");
        }
        long copies = explorers.subList(8, 40).stream().filter(e -> e.contents().getItem(13).is(Items.WRITTEN_BOOK)).count();
        check(copies >= 5 && copies <= 27, "torn copies in 32 bodies: " + copies);
        ana.closeContainer();
        ben.closeContainer();
        explorers.forEach(Entity::discard);

        // a body placed by the level itself
        StructureTemplate template = server.getStructureTemplateManager().get(Backrooms.id("body_skeleton")).orElseThrow();
        template.placeInWorld(level, new BlockPos(20, 2, 8), new BlockPos(20, 2, 8), new StructurePlaceSettings().setRotation(Rotation.CLOCKWISE_90), level.getRandom(), 2);
    }

    private static List<ItemStack> copy(Container container) {
        List<ItemStack> list = new ArrayList<>();
        for (int i = 0; i < container.getContainerSize(); i++) if (!container.getItem(i).isEmpty()) list.add(container.getItem(i).copy());
        return list;
    }

    private void otherBeacons() {
        List<CorpseEntity> placed = level.getEntitiesOfClass(CorpseEntity.class, new AABB(new BlockPos(20, 2, 8)).inflate(4));
        check(placed.size() == 1 && placed.get(0).posture() == CorpseEntity.Posture.LIE && !placed.get(0).isPlayer(), "the level placed the wrong body: " + placed);
        for (BeaconColour c : List.of(BeaconColour.BLUE, BeaconColour.GREEN, BeaconColour.YELLOW)) touch(ana, c, false);
        check(hunt.escapeOpen() && Players.count(ana, Content.BATTERY) == 0, "four beacons should burn, and four batteries be gone");
    }

    private void doorIsOpen() {
        BlockPos r = hunt.reception();
        check(level.getBlockState(r.offset(7, 0, 5)).is(Blocks.REINFORCED_DEEPSLATE) && level.getBlockState(r.offset(7, 1, 5)).isAir() && level.getBlockState(r.offset(8, 2, 5)).isAir(), "the door behind the desk is closed");
        Players.move(ana, r.getX() + 7.5, r.getY() + 1, r.getZ() + 5.5);
        Session.of(ana);
    }

    private void callSteve() {
        place = Spots.nearWithWayOut(level, 8.5, 8.5, 6, ana.getRandom());   // the level decides what stands here
        Players.move(ana, place.x, place.y, place.z);
        Players.move(ben, -30.5, 2, 8.5);
        Players.look(ana, place.add(0, 1.62, 100));
        for (ServerPlayer p : List.of(ana, ben)) if (Session.of(p).steve != null) Session.of(p).steve.discard();   // he may have come earlier
        Session.of(ana).steve = null;
        Session.of(ana).steveTimer = 1;
        Session.of(ben).steveTimer = 100000;
    }

    private void steveAppearedUnseen() {
        SteveEntity steve = Session.of(ana).steve;
        firstDistance = steve.distanceTo(ana);
        check(firstDistance >= 4.5 && firstDistance <= 12.5, "with four beacons he should appear 5 to 12 blocks away: " + firstDistance);
        check(!Stalker.isFacing(ana, steve.getEyePosition(), Stalker.IN_VIEW), "he appeared in plain view");
    }

    private void steveCameCloser() {
        SteveEntity steve = Session.of(ana).steve;
        check(steve != null && !steve.isRemoved(), "he left although nobody saw him");
        double now = steve.distanceTo(ana);
        check(now < firstDistance - 0.5 || firstDistance < 5.5, "he did not walk closer: " + firstDistance + " then " + now + " " + describe(steve));
        check(now > 2.6, "he came too close: " + now);
        Players.look(ana, steve.getEyePosition());
    }

    private String describe(SteveEntity steve) {
        return "[ticks " + steve.tickCount + ", at " + steve.position() + ", ground " + steve.onGround() + ", navigating " + !steve.getNavigation().isDone() + ", path " + steve.getNavigation().createPath(ana, 0)
            + ", Ana at " + ana.position() + " looking " + ana.getLookAngle() + ", ticking " + level.isPositionEntityTicking(steve.blockPosition()) + "]";
    }

    private void steveLeftWhenSeen() {
        check(Session.of(ana).steve == null, "he stayed although she looked at him");
        int rest = Session.of(ana).steveTimer;
        check(rest > 100 && rest <= 380, "time before he comes back: " + rest);
        Session.of(ana).steveTimer = 100000;
    }

    private void dieWithFullPockets() {
        Inventory inventory = ana.getInventory();
        inventory.clearContent();
        List<Item> items = BuiltInRegistries.ITEM.stream().filter(i -> i != Items.AIR && i.getDefaultMaxStackSize() == 64).limit(60).toList();
        for (int slot = 0; slot < 41; slot++) inventory.setItem(slot, new ItemStack(items.get(slot), slot + 1));
        ItemStack torch = new ItemStack(Content.FLASHLIGHT);
        torch.set(Content.LIT, Unit.INSTANCE);
        inventory.setItem(0, torch);
        inventory.setItem(7, ItemStack.EMPTY);
        inventory.setItem(8, ItemStack.EMPTY);
        ana.containerMenu.setCarried(new ItemStack(items.get(50), 3));             // held by the mouse
        ana.inventoryMenu.getCraftSlots().setItem(0, new ItemStack(items.get(51), 5));   // left in the crafting grid
        carried = new ArrayList<>();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) if (!inventory.getItem(slot).isEmpty()) carried.add(inventory.getItem(slot).copy());
        carried.get(0).remove(Content.LIT);
        carried.add(new ItemStack(items.get(50), 3));
        carried.add(new ItemStack(items.get(51), 5));
        LoggerFactory.getLogger("backrooms-test").info("column 8 8 from the floor up: {}", java.util.stream.IntStream.rangeClosed(1, 6).mapToObj(y -> level.getBlockState(new BlockPos(8, y, 8)).getBlock().toString()).toList());
        Players.move(ana, place.x, place.y + 2, place.z);   // in mid-air
        Players.ready(ana);
        ana.hurtServer(level, level.damageSources().genericKill(), Float.MAX_VALUE);
        check(ana.isDeadOrDying(), "she did not die");
    }

    private void everythingIsInTheBodyOnce() {
        AABB around = new AABB(new BlockPos(8, 2, 8)).inflate(12);
        List<CorpseEntity> bodies = level.getEntitiesOfClass(CorpseEntity.class, around, CorpseEntity::isPlayer);
        check(bodies.size() == 1, "bodies: " + bodies.size());
        body = bodies.get(0);
        check(body.getY() == place.y, "the body floats at " + body.getY() + " above " + place);
        check(body.profile().partialProfile().name().equals("Ana"), "the body has the wrong face");
        sameItems(copy(body.contents()), carried, "in the body");
        check(level.getEntitiesOfClass(ItemEntity.class, around).isEmpty(), "items on the floor: " + level.getEntitiesOfClass(ItemEntity.class, around));
        check(ana.getInventory().isEmpty() && ana.containerMenu.getCarried().isEmpty(), "she still has items");
        ServerPlayer again = server.getPlayerList().respawn(ana, false, Entity.RemovalReason.KILLED);
        check(again.getInventory().isEmpty(), "she came back with items");
        check(again.getAttachedOrCreate(Content.VISITOR).kit(), "she would get a second kit");
        ana = again;
    }

    private void sameItems(List<ItemStack> found, List<ItemStack> expected, String where) {
        Map<String, Integer> a = new TreeMap<>(), b = new TreeMap<>();
        found.forEach(s -> a.merge(s.getItem() + "" + s.getComponentsPatch(), s.getCount(), Integer::sum));
        expected.forEach(s -> b.merge(s.getItem() + "" + s.getComponentsPatch(), s.getCount(), Integer::sum));
        helper.assertValueEqual(a, b, "items " + where);
    }

    private void bodySurvivesSaving() {
        TagValueOutput output = TagValueOutput.createWithContext(ProblemReporter.DISCARDING, server.registryAccess());
        body.saveWithoutId(output);
        CorpseEntity loaded = new CorpseEntity(Content.CORPSE, level);
        loaded.load(TagValueInput.create(ProblemReporter.DISCARDING, server.registryAccess(), output.buildResult()));
        sameItems(copy(loaded.contents()), carried, "after saving and loading");
        check(loaded.isPlayer() && loaded.profile().partialProfile().name().equals("Ana"), "the saved body lost its name");
    }

    private void benTakesEverything() {
        Players.move(ben, 9.5, 2, 9.5);
        ben.getInventory().clearContent();
        body.search(ben);
        check(ben.containerMenu instanceof ChestMenu, "no window on the body of a player");
        for (int slot = 0; slot < 54; slot++) if (ben.containerMenu.getSlot(slot).hasItem()) ben.containerMenu.quickMoveStack(ben, slot);
        List<ItemStack> left = copy(body.contents());   // he only has 36 places
        check(!left.isEmpty() && !body.isRemoved(), "the body should still hold what did not fit");
        List<ItemStack> all = new ArrayList<>(left);
        all.addAll(copy(ben.getInventory()));
        sameItems(all, carried, "shared between the body and Ben");
        body.contents().clearContent();
    }

    private void newHunt() {
        oldSites = new HuntState.Site[] {hunt.site(BeaconColour.RED), hunt.site(BeaconColour.YELLOW), hunt.site(BeaconColour.GREEN), hunt.site(BeaconColour.BLUE)};
        oldReception = hunt.reception();
        Hunt.reset(server);
        check(hunt.litCount() == 0 && !hunt.escapeOpen(), "beacons still burn after a reset");
    }

    private void oldRoomsAreDark() {
        check(hunt.started(), "no new hunt although Ben is inside");
        for (HuntState.Site site : oldSites) {
            if (corners().contains(site.corner())) continue;
            check(!level.getBlockState(site.corner().offset(8, 1, 8)).is(Content.WING_BEACON), "an old beacon is still there");
        }
        if (!corners().contains(oldReception)) {
            check(!level.getBlockState(oldReception.offset(7, 0, 5)).is(Blocks.REINFORCED_DEEPSLATE), "the old door is still open");
            check(!level.getBlockState(oldReception.offset(5, 3, 5)).getValue(SignalLampBlock.LIT), "an old lamp still burns");
        }
    }

    private void leaving() {
        ServerLevel overworld = server.overworld();
        Vec3 place = helper.absoluteVec(new Vec3(2.5, 2, 2.5));
        ben.teleportTo(overworld, place.x, place.y, place.z, Set.of(), 45, 0, true);
        Visits.enter(ben);
        check(ben.level() == level, "he did not fall in");
        check(level.getBlockState(ben.blockPosition().below()).is(Content.FLOOR) && Spots.isFree(level, ben.blockPosition()), "he did not land on the floor: " + ben.position());
        Visits.leave(ben);
        check(ben.level() == overworld && ben.position().distanceTo(place) < 0.1, "he did not come back to where he fell: " + ben.position());
        RulesTest.leave(ana);
        RulesTest.leave(ben);
    }
}
