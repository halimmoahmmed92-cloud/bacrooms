package backrooms.client;

import backrooms.Backrooms;
import backrooms.block.WingBeaconBlockEntity;
import backrooms.entity.CorpseEntity;
import backrooms.entity.SteveEntity;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.core.registries.BuiltInClientRegistries;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.core.Registry;

/** Everything a player sees that the server does not draw. */
public class BackroomsClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        Registry.register(BuiltInClientRegistries.ENTITY_RENDERER, Backrooms.id("corpse"), (EntityRendererProvider<CorpseEntity>) CorpseRenderer::new);
        Registry.register(BuiltInClientRegistries.ENTITY_RENDERER, Backrooms.id("steve"), (EntityRendererProvider<SteveEntity>) SteveRenderer::new);
        Registry.register(BuiltInClientRegistries.BLOCK_ENTITY_RENDERER, Backrooms.id("wing_beacon"), (BlockEntityRendererProvider<WingBeaconBlockEntity, WingBeaconRenderer.State>) context -> new WingBeaconRenderer());
    }
}
