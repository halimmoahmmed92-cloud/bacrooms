package backrooms.client;

import backrooms.Backrooms;
import backrooms.entity.CorpseEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.util.List;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.renderer.PlayerSkinRenderCache;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.entity.player.PlayerSkin;

/** Draws the dead: explorers in their old clothes, players in their own skin. */
public class CorpseRenderer extends EntityRenderer<CorpseEntity, CorpseRenderer.State> {
    private static final Identifier[] EXPLORERS = new Identifier[CorpseEntity.CLOTHES];
    static {
        for (int i = 0; i < EXPLORERS.length; i++) EXPLORERS[i] = Backrooms.id("textures/entity/explorer_" + i + ".png");
    }

    private static final RenderType CAMCORDER = RenderTypes.entityCutout(Backrooms.id("textures/entity/camcorder.png"));
    private static final RenderType RED_LIGHT = RenderTypes.eyes(Backrooms.id("textures/entity/camcorder_light.png"));

    private final Model wide, slim;
    private final Camcorder camcorder = new Camcorder();
    private final PlayerSkinRenderCache skins;

    /** Not a player state: the game would draw it as a living player. */
    public static class State extends HumanoidRenderState {
        CorpseEntity.Posture posture = CorpseEntity.Posture.SIT;
        float yaw;
        Identifier texture = EXPLORERS[0];
        boolean slim;
        CorpseEntity.Camera camera = CorpseEntity.Camera.NONE;
    }

    public CorpseRenderer(EntityRendererProvider.Context context) {
        super(context);
        wide = new Model(context.bakeLayer(ModelLayers.PLAYER));
        slim = new Model(context.bakeLayer(ModelLayers.PLAYER_SLIM));
        skins = context.getPlayerSkinRenderCache();
        shadowRadius = 0.4F;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(CorpseEntity body, State state, float partialTicks) {
        super.extractRenderState(body, state, partialTicks);
        state.posture = body.posture();
        state.yaw = body.getYRot(partialTicks);
        state.camera = body.camera();
        state.slim = false;
        state.texture = EXPLORERS[body.clothes()];
        if (body.isPlayer()) {
            PlayerSkin skin = skins.getOrDefault(body.profile()).playerSkin();
            state.texture = skin.body().texturePath();
            state.slim = skin.model() == PlayerModelType.SLIM;
        }
    }

    @Override
    public void submit(State state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        poseStack.pushPose();
        poseStack.rotateDegrees(Axis.YP, 180 - state.yaw);
        switch (state.posture) {   // in blocks: how far the hips are from a standing player's
            case SIT -> poseStack.translate(0, -0.58F, 0.15F);
            case SLUMP -> {
                poseStack.translate(0.1F, -0.56F, 0.15F);
                poseStack.rotateDegrees(Axis.ZP, 9);
            }
            case STAND -> {}
            case LIE -> {
                poseStack.translate(0, 0.13F, 0.95F);
                poseStack.rotateDegrees(Axis.XP, -90);
            }
        }
        poseStack.scale(-0.9375F, -0.9375F, 0.9375F);
        poseStack.translate(0, -1.501F, 0);
        Model model = state.slim ? slim : wide;
        collector.submitModel(model, state, poseStack, RenderTypes.entityCutout(state.texture), state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
        if (state.camera != CorpseEntity.Camera.NONE) {
            collector.submitModel(camcorder, state, poseStack, CAMCORDER, state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
            boolean blink = state.ageInTicks % 32 < 24;
            if (state.camera == CorpseEntity.Camera.RECORDING && blink) collector.submitModel(camcorder, state, poseStack, RED_LIGHT, state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
        }
        poseStack.popPose();
        super.submit(state, poseStack, collector, camera);
    }

    /** A video camera on a strap. It hangs on the chest, which never moves. Somebody who lies on their face dropped it beside their head. */
    static class Camcorder extends net.minecraft.client.model.Model<State> {
        Camcorder() {
            super(shape().bakeRoot(), RenderTypes::entityCutout);
        }

        private static LayerDefinition shape() {
            MeshDefinition mesh = new MeshDefinition();
            mesh.getRoot().addOrReplaceChild("camera", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-2, 5.5F, -7.3F, 4, 4, 5)
                .texOffs(18, 0).addBox(-1, 7, -9.3F, 2, 2, 2)
                .texOffs(0, 9).addBox(2, 6, -5.8F, 1, 3, 3), PartPose.ZERO);
            mesh.getRoot().addOrReplaceChild("strap", CubeListBuilder.create()
                .texOffs(8, 9).addBox(-3.2F, -0.2F, -2.4F, 1, 7, 0)
                .texOffs(8, 9).addBox(2.2F, -0.2F, -2.4F, 1, 7, 0), PartPose.ZERO);
            return LayerDefinition.create(mesh, 32, 32);
        }

        @Override
        public void setupAnim(State state) {
            super.setupAnim(state);
            boolean dropped = state.posture == CorpseEntity.Posture.LIE;
            root.getChild("strap").visible = !dropped;
            if (!dropped) return;
            ModelPart camera = root.getChild("camera");   // the back of the model is up: turn the camera upright, then a little aside
            camera.setPos(6.7F, 1.1F, 7.3F);
            camera.setRotation(-Mth.HALF_PI, 0, 0.5F);
        }
    }

    /** A player model whose joints are set once and for all by the posture. */
    static class Model extends HumanoidModel<State> {
        Model(ModelPart root) {
            super(root);
        }

        @Override
        public void setupAnim(State state) {
            super.setupAnim(state);
            for (ModelPart part : List.of(head, body, rightArm, leftArm, rightLeg, leftLeg)) part.setRotation(0, 0, 0);
            switch (state.posture) {
                case SIT -> {   // against a wall, chin on the chest
                    head.setRotation(0.55F, 0.25F, 0.1F);
                    rightArm.setRotation(-0.25F, 0, 0.14F);
                    leftArm.setRotation(-0.45F, 0, -0.1F);
                    rightLeg.setRotation(-1.5F, 0.22F, 0);
                    leftLeg.setRotation(-1.5F, -0.28F, 0);
                }
                case SLUMP -> {   // falling sideways, head on the shoulder
                    head.setRotation(0.35F, -0.3F, 0.5F);
                    rightArm.setRotation(-0.1F, 0, 0.35F);
                    leftArm.setRotation(-0.75F, 0.35F, 0);
                    rightLeg.setRotation(-1.45F, 0.5F, 0);
                    leftLeg.setRotation(-1.5F, 0.05F, 0);
                }
                case STAND -> {   // still on its feet, and that is the worst part
                    head.setRotation(0.75F, 0.15F, -0.12F);
                    rightArm.setRotation(-0.16F, 0, 0.04F);
                    leftArm.setRotation(-0.1F, 0, -0.04F);
                    rightLeg.setRotation(0.03F, 0.08F, 0.02F);
                    leftLeg.setRotation(-0.05F, -0.08F, -0.02F);
                }
                case LIE -> {
                    head.setRotation(0, 0.6F, 0.15F);
                    rightArm.setRotation(0, 0, 0.7F);
                    leftArm.setRotation(0, 0, -0.25F);
                    rightLeg.setRotation(0, 0, 0.16F);
                    leftLeg.setRotation(0, 0, -0.1F);
                }
            }
        }
    }
}
