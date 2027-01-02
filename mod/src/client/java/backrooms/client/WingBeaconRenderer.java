package backrooms.client;

import backrooms.block.WingBeaconBlock;
import backrooms.block.WingBeaconBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BeaconRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.phys.Vec3;

/** The coloured beam of a burning beacon, from the glass up to the ceiling. */
public class WingBeaconRenderer implements BlockEntityRenderer<WingBeaconBlockEntity, WingBeaconRenderer.State> {
    private static final int HEIGHT = 2;

    public static class State extends BlockEntityRenderState {
        boolean lit;
        int colour;
        float time;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(WingBeaconBlockEntity beacon, State state, float partialTicks, Vec3 camera, ModelFeatureRenderer.CrumblingOverlay breaking) {
        BlockEntityRenderer.super.extractRenderState(beacon, state, partialTicks, camera, breaking);
        state.lit = beacon.getBlockState().getValue(WingBeaconBlock.LIT);
        state.colour = beacon.getBlockState().getValue(WingBeaconBlock.COLOUR).beam;
        state.time = beacon.getLevel() == null ? 0 : Math.floorMod(beacon.getLevel().getGameTime(), 40) + partialTicks;
    }

    @Override
    public void submit(State state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.lit) BeaconRenderer.submitBeaconBeam(poseStack, collector, BeaconRenderer.BEAM_LOCATION, 1, state.time, 1, HEIGHT, state.colour, 0.2F, 0.25F);
    }
}
