package backrooms.block;

import backrooms.Content;
import backrooms.item.CassetteItem;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.protocol.game.ClientboundStopSoundPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A computer on a desk. It still starts, and it plays the cassette somebody puts in: everybody around hears it. */
public class OldComputerBlock extends FurnitureBlock {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    /** The recording in the drive, 0 when it is empty. */
    public static final IntegerProperty TAPE = IntegerProperty.create("tape", 0, CassetteItem.RECORDINGS);
    /** Ticks each recording lasts, as tools/tapes.py made them. */
    public static final int[] LENGTH = {0, 350, 370, 320};
    private static final float VOLUME = 2;

    public OldComputerBlock(Properties properties, Map<Direction, VoxelShape> shapes) {
        super(properties, shapes);
        registerDefaultState(defaultBlockState().setValue(LIT, false).setValue(TAPE, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, LIT, TAPE);
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (!stack.is(Content.CASSETTE) || state.getValue(TAPE) > 0) return InteractionResult.TRY_WITH_EMPTY_HAND;
        if (!level.isClientSide()) {
            int recording = CassetteItem.recording(stack);
            stack.consume(1, player);
            level.setBlockAndUpdate(pos, state.setValue(LIT, true).setValue(TAPE, recording));
            click(level, pos, 0.6F);
            level.playSound(null, pos, sound(recording), SoundSource.BLOCKS, VOLUME, 1);
            level.scheduleTick(pos, this, LENGTH[recording]);
        }
        return InteractionResult.SUCCESS;
    }

    /** An empty hand takes the cassette out. Without a cassette, it is the power button. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level instanceof ServerLevel server) {
            if (state.getValue(TAPE) > 0) eject(state, server, pos);
            else {
                level.setBlockAndUpdate(pos, state.cycle(LIT));
                click(level, pos, state.getValue(LIT) ? 0.8F : 1);
            }
        }
        return InteractionResult.SUCCESS;
    }

    /** The recording is over. */
    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (state.getValue(TAPE) > 0) eject(state, level, pos);
    }

    private void eject(BlockState state, ServerLevel level, BlockPos pos) {
        level.setBlockAndUpdate(pos, state.setValue(LIT, false).setValue(TAPE, 0));
        level.getBlockTicks().clearArea(new BoundingBox(pos));   // or the next cassette would stop when this one should have
        stopSound(state, level, pos);
        popResourceFromFace(level, pos, state.getValue(FACING), CassetteItem.of(state.getValue(TAPE)));
        click(level, pos, 0.8F);
    }

    /** Broken while it plays: the cassette is not lost. */
    @Override
    protected void affectNeighborsAfterRemoval(BlockState state, ServerLevel level, BlockPos pos, boolean movedByPiston) {
        super.affectNeighborsAfterRemoval(state, level, pos, movedByPiston);
        if (state.getValue(TAPE) == 0) return;
        stopSound(state, level, pos);
        if (!movedByPiston) popResource(level, pos, CassetteItem.of(state.getValue(TAPE)));
    }

    private static SoundEvent sound(int recording) {
        return Content.RECORDINGS.get(recording - 1).value();
    }

    private static void stopSound(BlockState state, ServerLevel level, BlockPos pos) {
        level.getServer().getPlayerList().broadcast(null, pos.getX(), pos.getY(), pos.getZ(), 16 * VOLUME + 32, level.dimension(),
            new ClientboundStopSoundPacket(sound(state.getValue(TAPE)).location(), SoundSource.BLOCKS));
    }

    private static void click(Level level, BlockPos pos, float pitch) {
        level.playSound(null, pos, Content.SOFT_CLICK.value(), SoundSource.BLOCKS, 0.8F, pitch);
    }
}
