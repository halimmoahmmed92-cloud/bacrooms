package backrooms.test;

import backrooms.Backrooms;
import backrooms.Content;
import backrooms.block.OldComputerBlock;
import backrooms.entity.CorpseEntity;
import backrooms.level.BeaconColour;
import backrooms.level.Halls;
import backrooms.level.Hunt;
import backrooms.level.HuntState;
import backrooms.level.Spots;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.fabricmc.fabric.api.client.gametest.v1.world.TestWorldSave;
import net.fabricmc.fabric.impl.client.gametest.world.TestWorldSaveImpl;
import net.minecraft.client.sounds.SoundEventListener;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.slf4j.LoggerFactory;

/**
 * Plays in a real client and takes pictures, for a person to look at.
 * The environment variable BACKROOMS_SCENE can pick scenes: studio, blocks, level, rooms, halls, play and sounds.
 * The scene "old" opens the world that stands in the saves folder, made by an earlier version, and goes to a new hall in it.
 * The scene "world" takes no picture: it leaves a fresh survival world with commands, ready to be copied into a real game.
 * BACKROOMS_WORLD is its name and BACKROOMS_PORTALS its number of portals per zone.
 */
public class ClientTest implements FabricClientGameTest {
    private ClientGameTestContext game;
    private TestSingleplayerContext world;

    @Override
    public void runTest(ClientGameTestContext context) {
        game = context;
        String scene = System.getenv().getOrDefault("BACKROOMS_SCENE", "studio blocks level rooms halls play sounds");
        if (scene.equals("world")) {
            String name = System.getenv().getOrDefault("BACKROOMS_WORLD", "Backrooms Mod"), density = System.getenv().getOrDefault("BACKROOMS_PORTALS", "10");
            try (TestSingleplayerContext fresh = context.worldBuilder().setUseConsistentSettings(false).adjustSettings(settings -> {
                settings.setName(name);
                settings.setAllowCommands(true);
            }).create()) {
                fresh.getServer().runCommand("gamerule backrooms:portal_density " + density);
                context.waitTicks(20);
            }
            return;
        }
        if (scene.equals("old")) {
            openOldWorld();
            return;
        }
        TestWorldSave save;
        try (TestSingleplayerContext created = context.worldBuilder().create()) {
            world = created;
            save = created.getWorldSave();
            world.getConnection().waitForChunksRender(true, 1200);
            command("gamerule backrooms:portal_density 0");
            command("gamemode spectator @a");
            if (scene.contains("studio")) studio();
            if (scene.contains("blocks")) blocks();
            if (scene.contains("level")) level();
            if (scene.contains("rooms")) places(List.of("waiting_room", "restroom", "server_room", "chair_circle", "living_room", "open_plan", "flooded", "spiral"));
            if (scene.contains("halls")) places(List.of("great_hall", "archives", "cafeteria", "long_corridor"));
            if (scene.contains("play")) play();
            if (scene.contains("sounds")) sounds();
        }
        if (!scene.contains("play")) return;
        // opening the world again: no warning on the way in, and the hunt is still there
        try (TestSingleplayerContext again = save.open()) {
            again.getConnection().waitForChunksRender(true, 1200);
            boolean started = again.getServer().computeOnServer(server -> HuntState.get(server).started());
            if (!started) throw new AssertionError("the hunt was forgotten");
            context.takeScreenshot(TestScreenshotOptions.of("play_world_opened_again").withSize(960, 540).disableCounterPrefix());
        }
    }

    private void command(String command) {
        world.getServer().runCommand(command);
    }

    private void hud(boolean shown) {
        game.runOnClient(client -> {
            if (client.gui.hud.isHidden() == shown) client.gui.hud.toggle();
        });
    }

    /** Puts the camera (eyes) somewhere and takes a picture. */
    private void shot(String name, String dimension, double x, double y, double z, double yaw, double pitch) {
        command(String.format(Locale.ROOT, "execute in %s run tp @p %.2f %.2f %.2f %.1f %.1f", dimension, x, y - 1.62, z, yaw, pitch));
        game.waitTicks(8);
        world.getConnection().waitForChunksRender(true, 1200);
        game.waitTicks(4);
        game.takeScreenshot(TestScreenshotOptions.of(name).withSize(960, 540).disableCounterPrefix());
    }

    // ---------- everything side by side, in daylight ----------
    private void studio() {
        String o = "minecraft:overworld";
        command("time set noon");
        command("fill -2 -61 -2 20 -61 20 minecraft:smooth_stone");
        for (int i = 0; i < 8; i++) {
            command("setblock " + i * 2 + " -60 0 backrooms:chalk_mark[facing=up,rotation=" + i + "]");
            command("setblock " + i * 2 + " -56 0 minecraft:smooth_stone");
            command("setblock " + i * 2 + " -57 0 backrooms:chalk_mark[facing=down,rotation=" + i + "]");
            command("setblock " + i * 2 + " -59 10 minecraft:smooth_stone");
            command("setblock " + i * 2 + " -59 9 backrooms:chalk_mark[facing=north,rotation=" + i + "]");
        }
        hud(false);
        shot("chalk_floor_north_is_up", o, 7.5, -57.1, 0.5, 180, 90);
        shot("chalk_ceiling_looking_up_south_is_up", o, 7.5, -60 - 4, 0.5, 180, -90);
        shot("chalk_wall_facing_north", o, 7.5, -58.5, 1.5, 0, 0);

        command("fill -2 -60 -2 20 -50 20 minecraft:air");
        String[] poses = {"sit", "slump", "stand", "lie"};
        for (int i = 0; i < 4; i++) {
            command(String.format(Locale.ROOT, "summon backrooms:corpse %.1f -60 5.5 {Rotation:[180f,0f],pose:\"%s\",clothes:%d,camera:\"recording\"}", 1.5 + i * 2.5, poses[i], i));
            command("setblock " + (1 + i * 5 / 2) + " -60 6 minecraft:air");
        }
        command("fill 0 -60 6 12 -58 6 minecraft:smooth_sandstone");
        shot("bodies_front", o, 5.3, -58.3, 0.6, 0, 14);
        shot("bodies_side", o, 12.6, -59.2, 4.6, 80, 8);
        command("kill @e[type=backrooms:corpse]");
        command("summon backrooms:corpse 2.5 -60 5.5 {Rotation:[180f,0f],pose:\"sit\",who:\"Steve\",profile:{name:\"MHF_Steve\"},Items:[{Slot:0b,id:\"minecraft:stone\",count:1}]}");
        command("summon backrooms:steve 5.5 -60 4.5 {Rotation:[180f,0f]}");
        command("setblock 8 -60 4 backrooms:wing_beacon[color=red,half=lower]");
        command("setblock 8 -59 4 backrooms:wing_beacon[color=red,half=upper]");
        command("setblock 10 -60 4 backrooms:wing_beacon[color=blue,half=lower,lit=true]");
        command("setblock 10 -59 4 backrooms:wing_beacon[color=blue,half=upper,lit=true]");
        command("setblock 7 -58 5 backrooms:signal_lamp[color=green,lit=false]");
        command("setblock 9 -58 5 backrooms:signal_lamp[color=green,lit=true]");
        shot("player_body_steve_beacons", o, 6.3, -58.4, 0.2, 0, 12);
        command("time set midnight");
        shot("steve_at_night", o, 5.5, -58.4, 1.8, 0, 0);
        command("time set noon");
    }

    /** Every building block in a row, then the furniture from the front and from the back. */
    private void blocks() {
        String o = "minecraft:overworld";
        command("time set noon");
        shot("blocks_ground", o, 209.5, -58.6, 30, 0, 2);   // the ground must be there before anything is built on it
        List<String> cubes = List.of("wallpaper", "torn_wallpaper", "damp_wallpaper", "wallpaper_skirting", "wallpaper_outlet", "plaster", "plaster_skirting", "office_carpet", "worn_office_carpet", "damp_office_carpet",
            "ceiling_tile", "old_ceiling_tile", "stained_ceiling_tile", "ceiling_vent", "leaking_ceiling", "fluorescent_light", "fluorescent_light[lit=false]", "faulty_light", "server_rack", "cold_light[axis=z]");
        for (int i = 0; i < cubes.size(); i++) command("setblock " + (200 + i % 10) + " " + (-60 + i / 10) + " 4 backrooms:" + cubes.get(i));
        shot("blocks_cubes", o, 205, -58.9, -1.5, 0, 0);
        for (int side = 0; side < 2; side++) {
            String facing = side == 0 ? "north" : "south";
            int z = 24 + side * 40;
            command("fill 200 -60 " + z + " 202 -60 " + (z + 1) + " backrooms:office_table");
            for (int x = 200; x <= 202; x++) for (int dz = 0; dz <= 1; dz++)   // as the level stores them
                command("setblock " + x + " -60 " + (z + dz) + " backrooms:office_table[west=" + (x > 200) + ",east=" + (x < 202) + ",north=" + (dz == 1) + ",south=" + (dz == 0) + "]");
            command("setblock 201 -59 " + z + " backrooms:old_computer[facing=" + facing + ",lit=true]");
            command("setblock 202 -59 " + z + " backrooms:old_computer[facing=" + facing + "]");
            command("setblock 200 -59 " + z + " backrooms:old_computer[facing=" + facing + ",lit=true,tape=2]");
            command("setblock 204 -60 " + z + " backrooms:office_chair[facing=" + facing + "]");
            command("setblock 205 -60 " + z + " backrooms:filing_cabinet[facing=" + facing + "]");
            command("setblock 205 -59 " + z + " backrooms:filing_cabinet[facing=" + facing + "]");
            command("setblock 198 -60 " + z + " backrooms:office_table");
            command("fill 207 -60 " + (z + 1) + " 208 -58 " + (z + 1) + " backrooms:wallpaper");
            command("setblock 207 -59 " + z + " backrooms:exit_sign[facing=north]");
            shot("blocks_furniture_" + facing, o, 202.5, -58.4, z - 3.6, 0, 16);
        }
        for (String name : List.of("office_table", "office_chair", "filing_cabinet", "old_computer", "exit_sign", "wallpaper", "ceiling_tile", "cassette", "cubicle_wall")) command("give @a backrooms:" + name);
        hud(true);
        command("gamemode creative @a");
        shot("blocks_in_hand", o, 209.5, -58.38, 14, 0, 2);
        command("gamemode spectator @a");
        hud(false);
        command("clear @a");
    }

    // ---------- the level as players find it ----------
    private void level() {
        String l = "backrooms:level0";
        command("gamemode survival @a");
        command("execute as @p at @s run backrooms enter");
        game.waitTicks(60);
        command("gamemode spectator @a");
        for (String place : List.of("reception", "red", "yellow", "green", "blue")) {
            command("execute as @p at @s run backrooms goto " + place);
            game.waitTicks(45);
            hud(false);
            BlockPos corner = world.getServer().computeOnServer(server -> place.equals("reception") ? HuntState.get(server).reception() : HuntState.get(server).site(BeaconColour.valueOf(place.toUpperCase(Locale.ROOT))).corner());
            if (place.equals("reception")) {
                shot("level_reception", l, corner.getX() + 8, 3.2, corner.getZ() + 13.5, 180, 4);
                world.getServer().runOnServer(server -> {
                    ServerPlayer player = server.getPlayerList().getPlayers().get(0);
                    player.getInventory().add(new ItemStack(Content.BATTERY, 4));
                });
            } else {
                if (place.equals("green")) shot("level_green_dark", l, corner.getX() + 5, 3.4, corner.getZ() + 5.5, -45, 10);
                world.getServer().runOnServer(server -> Hunt.touch(server.getPlayerList().getPlayers().get(0), corner.offset(8, 1, 8), BeaconColour.valueOf(place.toUpperCase(Locale.ROOT))));
                game.waitTicks(5);
                shot("level_" + place, l, corner.getX() + 5, 3.4, corner.getZ() + 5.5, -45, 10);
            }
        }
        command("execute as @p at @s run backrooms goto reception");
        game.waitTicks(45);
        BlockPos r = world.getServer().computeOnServer(server -> HuntState.get(server).reception());
        shot("level_reception_open", l, r.getX() + 8, 3.2, r.getZ() + 13.5, 180, 4);
        for (int i = 0; i < 4; i++) {
            int x = 300 + i * 70;
            Vec3 spot = world.getServer().computeOnServer(server -> Spots.near(server.getLevel(Backrooms.LEVEL0), x, 300, 6, RandomSource.create(x)));
            shot("level_walk_" + i, l, spot.x, spot.y + 1.62, spot.z, 0, 0);
            shot("level_walk_" + i, l, spot.x, spot.y + 1.62, spot.z, longestView(spot), 2);
        }
        List<Vec3[]> bodies = world.getServer().computeOnServer(server -> {
            ServerLevel level = server.getLevel(Backrooms.LEVEL0);
            List<Vec3[]> views = new ArrayList<>();
            for (Entity entity : level.getAllEntities()) {
                if (!(entity instanceof CorpseEntity body) || views.size() == 4) continue;
                for (int angle = 0; angle < 360; angle += 15) {
                    Vec3 eyes = body.position().add(Vec3.directionFromRotation(0, angle).scale(2.8)).add(0, 1.6, 0), head = body.position().add(0, 0.6, 0);
                    BlockPos feet = BlockPos.containing(eyes.x, body.getY(), eyes.z);
                    if (Spots.isFree(level, feet) && Spots.isFree(level, feet.above()) && level.clip(new ClipContext(eyes, head, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, body)).getType() == HitResult.Type.MISS) {
                        views.add(new Vec3[] {eyes, new Vec3(angle + 180, 20, 0)});
                        break;
                    }
                }
            }
            return views;
        });
        for (int i = 0; i < bodies.size(); i++) shot("level_body_" + i, l, bodies.get(i)[0].x, bodies.get(i)[0].y, bodies.get(i)[0].z, bodies.get(i)[1].x, bodies.get(i)[1].y);
    }

    // ---------- every new room, where the level has put it ----------
    private void places(List<String> names) {
        hud(false);
        Map<String, BoundingBox> found = world.getServer().computeOnServer(server -> find(server.getLevel(Backrooms.LEVEL0), names));
        for (String name : names) {
            BoundingBox box = found.get(name);
            BlockPos middle = box.getCenter();
            command("execute in backrooms:level0 run tp @p " + middle.getX() + " 3 " + middle.getZ());
            game.waitTicks(30);
            world.getConnection().waitForChunksRender(true, 1200);
            List<double[]> views = world.getServer().computeOnServer(server -> views(server.getLevel(Backrooms.LEVEL0), server.getPlayerList().getPlayers().get(0), box));
            for (int i = 0; i < views.size(); i++) shot("place_" + name + "_" + i, "backrooms:level0", views.get(i)[0], 3.62, views.get(i)[1], views.get(i)[2], box.getYSpan() > 8 ? -12 : 8);
        }
    }

    /** The first of each, leaving out the small rooms that a hall may have replaced. */
    private static Map<String, BoundingBox> find(ServerLevel level, List<String> names) {
        Registry<Structure> structures = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        Map<String, BoundingBox> found = new HashMap<>();
        for (int x = 0; x < 60 && found.size() < names.size(); x++) for (int z = 0; z < 60 && found.size() < names.size(); z++)
            for (StructureStart start : level.structureManager().startsForStructure(x, z, structure -> names.contains(structures.getKey(structure).getPath()))) {
                BoundingBox box = start.getBoundingBox();
                boolean hall = box.getXSpan() > 16 || box.getZSpan() > 16;
                if (hall || !Halls.mayCover(level, new BlockPos(box.minX(), 1, box.minZ())) && !Halls.mayCover(level, new BlockPos(box.maxX(), 1, box.maxZ())))
                    found.putIfAbsent(structures.getKey(start.getStructure()).getPath(), box);
            }
        if (found.size() < names.size()) throw new AssertionError("only found " + found.keySet());
        return found;
    }

    /** Two places to stand in, far from each other, and the direction where the room is the largest. */
    private static List<double[]> views(ServerLevel level, ServerPlayer player, BoundingBox box) {
        List<double[]> all = new ArrayList<>();
        for (int x = box.minX() + 2; x <= box.maxX() - 2; x++) for (int z = box.minZ() + 2; z <= box.maxZ() - 2; z++) {
            BlockPos feet = new BlockPos(x, 2, z);
            if (!Spots.isFree(level, feet) || !Spots.isFree(level, feet.above())) continue;
            Vec3 eyes = new Vec3(x + 0.5, 3.62, z + 0.5);
            for (int yaw = 0; yaw < 360; yaw += 15) {
                double seen = 0;
                for (int side = -30; side <= 30; side += 10) {
                    Vec3 end = level.clip(new ClipContext(eyes, eyes.add(Vec3.directionFromRotation(4, yaw + side).scale(60)), ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, player)).getLocation();
                    double d = end.distanceTo(eyes);
                    seen += d < 1.5 ? -20 : box.isInside(BlockPos.containing(end.x, 3, end.z)) ? d : d * 0.3;
                }
                all.add(new double[] {eyes.x, eyes.z, yaw, seen});
            }
        }
        all.sort(Comparator.comparingDouble(view -> -view[3]));
        List<double[]> best = new ArrayList<>(all.subList(0, 1));
        double apart = Math.min(box.getXSpan(), box.getZSpan()) * 0.4;
        for (double[] view : all) if (best.size() < 2 && Math.hypot(view[0] - best.get(0)[0], view[1] - best.get(0)[1]) > apart) best.add(view);
        return best;
    }

    private double longestView(Vec3 spot) {
        return world.getServer().computeOnServer(server -> {
            double best = 0, far = 0;
            ServerPlayer player = server.getPlayerList().getPlayers().get(0);
            for (int yaw = 0; yaw < 360; yaw += 15) {
                Vec3 eyes = spot.add(0, 1.6, 0);
                double d = player.level().clip(new ClipContext(eyes, eyes.add(Vec3.directionFromRotation(0, yaw).scale(40)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getLocation().distanceTo(eyes);
                if (d > far && d < 25) {
                    far = d;
                    best = yaw;
                }
            }
            return best;
        });
    }

    // ---------- with hands and eyes: inventory, flashlight, searching a body ----------
    private void play() {
        String l = "backrooms:level0";
        command("gamemode survival @a");
        command("clear @a");
        command("execute as @p at @s run backrooms enter");
        game.waitTicks(70);
        command("gamerule minecraft:spawn_mobs false");
        command("execute in backrooms:level0 run tp @p 500.5 2 500.5 0 0");
        game.waitTicks(30);
        command("execute in backrooms:level0 run fill 490 1 490 511 5 511 backrooms:wallpaper hollow");
        command("execute in backrooms:level0 run fill 491 1 491 510 1 510 backrooms:office_carpet");
        command("give @p backrooms:almond_water");
        command("execute in backrooms:level0 run tp @p 500.5 2 500.5 0 5");
        game.waitTicks(20);
        hud(true);
        game.takeScreenshot(TestScreenshotOptions.of("play_dark").withSize(960, 540).disableCounterPrefix());
        game.runOnClient(client -> client.player.getInventory().setSelectedSlot(0));
        game.waitTicks(2);
        game.getInput().pressKey(options -> options.keyUse);
        game.waitTicks(10);
        game.takeScreenshot(TestScreenshotOptions.of("play_flashlight_on").withSize(960, 540).disableCounterPrefix());
        game.getInput().holdKeyFor(options -> options.keyUse, 30);   // holding the button is one press: it must end up off
        game.waitTicks(10);
        boolean lit = world.getServer().computeOnServer(server -> server.getPlayerList().getPlayers().get(0).getMainHandItem().has(Content.LIT));
        if (lit) throw new AssertionError("holding the button did not switch the flashlight off once");
        game.getInput().pressKey(options -> options.keyUse);
        command("execute in backrooms:level0 run summon backrooms:corpse 500.5 2 502.5 {Rotation:[180f,0f],pose:\"sit\",clothes:1,camera:\"recording\"}");
        command("execute in backrooms:level0 run tp @p 500.5 2 500.5 0 35");
        game.waitTicks(15);
        game.takeScreenshot(TestScreenshotOptions.of("play_body").withSize(960, 540).disableCounterPrefix());
        game.runOnClient(client -> client.player.getInventory().setSelectedSlot(7));
        game.waitTicks(2);
        game.getInput().pressKey(options -> options.keyUse);
        game.waitTicks(10);
        game.takeScreenshot(TestScreenshotOptions.of("play_body_search").withSize(960, 540).disableCounterPrefix());
        game.runOnClient(client -> client.player.closeContainer());
        game.waitTicks(5);
        game.getInput().pressKey(options -> options.keyInventory);
        game.waitTicks(10);
        game.takeScreenshot(TestScreenshotOptions.of("play_inventory").withSize(960, 540).disableCounterPrefix());
        game.runOnClient(client -> client.player.closeContainer());
        cassette();
    }

    /** A cassette in a computer, with the use key: it plays, the screen shows it, and an empty hand stops it. */
    private void cassette() {
        BlockPos computer = new BlockPos(505, 3, 502);
        command("execute in backrooms:level0 run setblock 505 2 502 backrooms:office_table");
        command("execute in backrooms:level0 run setblock 505 3 502 backrooms:old_computer[facing=north]");
        command("clear @p");
        command("give @p backrooms:cassette[backrooms:recording=2]");
        command("execute in backrooms:level0 run tp @p 505.5 2 500.5 0 5");
        game.runOnClient(client -> client.player.getInventory().setSelectedSlot(0));
        game.waitTicks(15);
        List<String> heard = new ArrayList<>();
        SoundEventListener listener = (sound, events, range, looping) -> heard.add(sound.getIdentifier() + " at volume " + sound.getVolume());
        game.runOnClient(client -> client.getSoundManager().addListener(listener));
        game.getInput().pressKey(options -> options.keyUse);
        game.waitTicks(30);
        game.takeScreenshot(TestScreenshotOptions.of("play_cassette").withSize(960, 540).disableCounterPrefix());
        LoggerFactory.getLogger("backrooms-test").info("heard with the cassette: {}", heard);
        if (heard.stream().noneMatch(sound -> sound.startsWith("backrooms:tape.2"))) throw new AssertionError("the cassette is silent: " + heard);
        int tape = world.getServer().computeOnServer(server -> server.getLevel(Backrooms.LEVEL0).getBlockState(computer).getValue(OldComputerBlock.TAPE));
        if (tape != 2) throw new AssertionError("the computer holds recording " + tape);
        game.getInput().pressKey(options -> options.keyUse);
        game.waitTicks(40);
        game.takeScreenshot(TestScreenshotOptions.of("play_cassette_out").withSize(960, 540).disableCounterPrefix());
        int left = world.getServer().computeOnServer(server -> Players.count(server.getPlayerList().getPlayers().get(0), Content.CASSETTE));
        if (left != 1) throw new AssertionError(left + " cassettes after taking it out");
        game.runOnClient(client -> client.getSoundManager().removeListener(listener));
    }

    /** One minute in the level: how often the lamps hum and crackle, as the sound engine plays them. */
    private void sounds() {
        command("gamemode survival @a");
        command("gamerule minecraft:spawn_mobs false");
        command("effect give @a minecraft:resistance infinite 4 true");
        command("execute as @p at @s run backrooms enter");
        game.waitTicks(60);
        Map<String, List<Float>> heard = new TreeMap<>();
        SoundEventListener listener = (sound, events, range, looping) -> heard.computeIfAbsent(sound.getIdentifier().toString(), k -> new ArrayList<>()).add(sound.getVolume());
        game.runOnClient(client -> client.getSoundManager().addListener(listener));
        game.waitTicks(1200);
        game.runOnClient(client -> client.getSoundManager().removeListener(listener));
        heard.forEach((sound, volumes) -> LoggerFactory.getLogger("backrooms-test").info("one minute of {}: {} times, volumes {}", sound, volumes.size(), volumes));
        for (String sound : List.of("backrooms:ambient.hum", "backrooms:soft.click")) if (heard.getOrDefault(sound, List.of()).size() < 3) throw new AssertionError("too quiet: " + heard);
    }

    private void openOldWorld() {
        String name = game.computeOnClient(mc -> mc.getLevelSource().findLevelCandidates().levels().getFirst().directoryName());
        Path folder = game.computeOnClient(mc -> mc.getLevelSource().getLevelPath(name));
        try (TestSingleplayerContext old = new TestWorldSaveImpl(game, folder).open()) {
            game.waitTicks(100);
            for (String command : List.of("execute in backrooms:level0 run tp @s 0 2 0", "backrooms map", "locate structure backrooms:great_hall")) {
                game.runOnClient(mc -> mc.player.connection.sendCommand(command));
                game.waitTicks(100);
            }
            game.takeScreenshot("old_world");
            old.getServer().runOnServer(server -> {
                HuntState hunt = HuntState.get(server);
                LoggerFactory.getLogger("backrooms-test").info("old world \"{}\": hunt started {}, {} beacons lit, Reception at {}, portal density {}",
                    name, hunt.started(), hunt.litCount(), hunt.reception(), server.overworld().getGameRules().get(Content.PORTAL_DENSITY));
            });
        }
    }
}
