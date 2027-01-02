package backrooms.client;

import backrooms.Backrooms;
import backrooms.entity.SteveEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.EyesLayer;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/** An ordinary Steve, except for the eyes. His state is not a player state: the game would draw it as an ordinary player. */
public class SteveRenderer extends LivingEntityRenderer<SteveEntity, HumanoidRenderState, SteveRenderer.Model> {
    private static final Identifier SKIN = Identifier.withDefaultNamespace("textures/entity/player/wide/steve.png");

    public SteveRenderer(EntityRendererProvider.Context context) {
        super(context, new Model(context.bakeLayer(ModelLayers.PLAYER)), 0.5F);
        addLayer(new Eyes(this));
    }

    @Override
    public HumanoidRenderState createRenderState() {
        return new HumanoidRenderState();
    }

    @Override
    public Identifier getTextureLocation(HumanoidRenderState state) {
        return SKIN;
    }

    @Override
    protected void scale(HumanoidRenderState state, PoseStack poseStack) {
        poseStack.scale(0.9375F, 0.9375F, 0.9375F);
    }

    @Override
    protected boolean shouldShowName(SteveEntity steve, double distance) {
        return false;
    }

    /** Arms hanging, head a little to one side, and slow deep breaths. */
    static class Model extends HumanoidModel<HumanoidRenderState> {
        Model(ModelPart root) {
            super(root);
        }

        @Override
        public void setupAnim(HumanoidRenderState state) {
            super.setupAnim(state);
            float breath = Mth.sin(state.ageInTicks * 0.09F);
            head.zRot += 0.1F + 0.02F * Mth.sin(state.ageInTicks * 0.031F);
            head.y += 0.22F * breath;
            rightArm.y += 0.3F * breath;
            leftArm.y += 0.3F * breath;
            rightArm.xRot *= 0.35F;
            leftArm.xRot *= 0.35F;
            body.zScale = 1.02F + 0.03F * breath;
        }
    }

    static class Eyes extends EyesLayer<HumanoidRenderState, Model> {
        private static final RenderType GLOW = RenderTypes.eyes(Backrooms.id("textures/entity/steve_eyes.png"));

        Eyes(RenderLayerParent<HumanoidRenderState, Model> renderer) {
            super(renderer);
        }

        @Override
        public RenderType renderType() {
            return GLOW;
        }
    }
}
