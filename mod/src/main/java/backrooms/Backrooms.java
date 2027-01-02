package backrooms;

import backrooms.level.Hunt;
import java.util.List;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;

/** Starting point of the mod: registers everything, then runs the level once per tick. */
public class Backrooms implements ModInitializer {
    public static final String ID = "backrooms";
    public static final ResourceKey<Level> LEVEL0 = ResourceKey.create(Registries.DIMENSION, id("level0"));

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(ID, path);
    }

    public static boolean isInside(Entity entity) {
        return entity.level().dimension() == LEVEL0;
    }

    @Override
    public void onInitialize() {
        Content.register();
        CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> BackroomsCommand.register(dispatcher));
        ServerTickEvents.END_SERVER_TICK.register(Backrooms::tick);
        ServerPlayConnectionEvents.DISCONNECT.register((connection, server) -> server.execute(() -> Session.end(connection.player)));
        ServerLifecycleEvents.SERVER_STOPPED.register(server -> Session.endAll());
    }

    private static void tick(MinecraftServer server) {
        for (ServerPlayer player : List.copyOf(server.getPlayerList().getPlayers())) {
            Flashlight.tick(player);
            if (!player.isSpectator() && player.isAlive()) Visits.tick(player, Session.of(player));
        }
        if (server.getTickCount() % 20 == 0) Hunt.update(server);
    }
}
