package backrooms;

import backrooms.entity.CorpseEntity;
import backrooms.level.BeaconColour;
import backrooms.level.Hunt;
import backrooms.level.HuntState;
import backrooms.level.Journals;
import backrooms.level.Portals;
import backrooms.level.Spots;
import com.mojang.brigadier.Command;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.commands.CommandPermissionLevels;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** /backrooms leave for everyone, and the tools for operators. */
final class BackroomsCommand {
    private BackroomsCommand() {}

    private interface Action {
        void run(ServerPlayer player, CommandSourceStack source);
    }

    static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
        LiteralArgumentBuilder<CommandSourceStack> root = Commands.literal("backrooms");
        root.then(Commands.literal("leave").executes(run((player, source) -> {
            if (Backrooms.isInside(player)) Visits.leave(player);
            else source.sendFailure(Component.translatable("commands.backrooms.not_inside"));
        })));
        operator(root, "enter", (player, source) -> Visits.enter(player));
        operator(root, "kit", (player, source) -> Visits.giveKit(player));
        operator(root, "reset", (player, source) -> Hunt.reset(source.getServer()));
        operator(root, "map", BackroomsCommand::map);
        operator(root, "battery", (player, source) -> {
            player.addItem(new ItemStack(Content.BATTERY, 8));
            for (ItemStack stack : List.of(player.getMainHandItem(), player.getOffhandItem())) if (stack.is(Content.FLASHLIGHT)) stack.set(Content.CHARGE, 100);
        });
        operator(root, "journals", inside((player, source) -> {
            for (int i = 0; i < Journals.ALL.size(); i++) player.addItem(Journals.book(HuntState.get(source.getServer()), i, Journals.ORIGINAL));
            player.addItem(Journals.compass(HuntState.get(source.getServer())));
        }));
        operator(root, "body", inside((player, source) -> {
            CorpseEntity body = new CorpseEntity(Content.CORPSE, player.level());
            Vec3 spot = Spots.below(player.level(), player.position().add(Vec3.directionFromRotation(0, player.getYRot()).scale(2)));
            body.setCamera(CorpseEntity.Camera.RECORDING);
            body.snapTo(spot.x, spot.y, spot.z, player.getYRot() + 180, 0);
            player.level().addFreshEntity(body);
        }));
        operator(root, "portals", (player, source) -> showPortals(player));

        LiteralArgumentBuilder<CommandSourceStack> go = Commands.literal("goto").requires(Commands.hasPermission(CommandPermissionLevels.LEVEL_GAMEMASTERS));
        go.then(Commands.literal("reception").executes(run(inside((player, source) -> go(player, HuntState.get(source.getServer()).reception())))));
        for (BeaconColour colour : BeaconColour.values())
            go.then(Commands.literal(colour.getSerializedName()).executes(run(inside((player, source) -> go(player, HuntState.get(source.getServer()).site(colour).corner())))));
        root.then(go);

        LiteralArgumentBuilder<CommandSourceStack> event = Commands.literal("event").requires(Commands.hasPermission(CommandPermissionLevels.LEVEL_GAMEMASTERS));
        Map<String, Action> events = new LinkedHashMap<>();
        events.put("steve", (player, source) -> Session.of(player).steveTimer = 1);
        events.put("blackout", (player, source) -> Ambience.startBlackout(player, Session.of(player)));
        events.put("steps", (player, source) -> Ambience.startSteps(player, Session.of(player)));
        events.put("phone", (player, source) -> Ambience.startPhone(player, Session.of(player)));
        events.put("knock", (player, source) -> Ambience.knock(player));
        events.forEach((name, action) -> event.then(Commands.literal(name).executes(run(inside(action)))));
        dispatcher.register(root.then(event));
    }

    private static void operator(LiteralArgumentBuilder<CommandSourceStack> root, String name, Action action) {
        root.then(Commands.literal(name).requires(Commands.hasPermission(CommandPermissionLevels.LEVEL_GAMEMASTERS)).executes(run(action)));
    }

    private static Command<CommandSourceStack> run(Action action) {
        return context -> {
            action.run(context.getSource().getPlayerOrException(), context.getSource());
            return 1;
        };
    }

    /** For things that only make sense once the hunt has begun. */
    private static Action inside(Action action) {
        return (player, source) -> {
            if (Backrooms.isInside(player) && HuntState.get(source.getServer()).started()) action.run(player, source);
            else source.sendFailure(Component.translatable("commands.backrooms.not_inside"));
        };
    }

    private static void map(ServerPlayer player, CommandSourceStack source) {
        HuntState hunt = HuntState.get(source.getServer());
        if (!hunt.started()) {
            source.sendFailure(Component.translatable("commands.backrooms.not_started"));
            return;
        }
        BlockPos bell = Hunt.bell(hunt);
        source.sendSuccess(() -> Component.translatable("commands.backrooms.map.reception", bell.getX(), bell.getZ()), false);
        for (BeaconColour colour : BeaconColour.values()) {
            HuntState.Site site = hunt.site(colour);
            source.sendSuccess(() -> Component.translatable("commands.backrooms.map.beacon", colour.title(), site.corner().getX() + 8, site.corner().getZ() + 8,
                site.wing().getSerializedName(), site.forward(), site.turn().getSerializedName(), site.sideways(), Component.translatable(hunt.isLit(colour) ? "options.on" : "options.off")), false);
        }
    }

    private static void go(ServerPlayer player, BlockPos corner) {
        ServerLevel level = player.level();
        level.getChunk(corner);
        Hunt.update(level.getServer());   // builds the room before anybody stands in it
        Vec3 spot = Spots.near(level, corner.getX() + 8, corner.getZ() + 12, 2, player.getRandom());
        player.teleportTo(spot.x, spot.y, spot.z);
    }

    /** Red particles over the portals around an operator. */
    private static void showPortals(ServerPlayer player) {
        ServerLevel level = player.level();
        if (level.dimension() != Level.OVERWORLD) return;
        int seed = HuntState.get(level.getServer()).portalSeed(), density = level.getGameRules().get(Content.PORTAL_DENSITY);
        for (int dx = -15; dx <= 15; dx++) for (int dz = -15; dz <= 15; dz++) {
            int x = player.getBlockX() + dx, z = player.getBlockZ() + dz;
            if (Portals.isPortal(x, z, seed, density)) level.sendParticles(player, new DustParticleOptions(0xFF2020, 1.5F), true, true, x + 0.5, player.getY() + 0.3, z + 0.5, 20, 0.2, 0.2, 0.2, 0);
        }
    }
}
