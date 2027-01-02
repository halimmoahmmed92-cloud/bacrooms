package backrooms.block;

import backrooms.Content;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A computer on a desk. It still starts, and its screen gives a little light. */
public class OldComputerBlock extends FurnitureBlock {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;

    public OldComputerBlock(Properties properties, Map<Direction, VoxelShape> shapes) {
        super(properties, shapes);
        registerDefaultState(defaultBlockState().setValue(LIT, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, LIT);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide()) {
            level.setBlockAndUpdate(pos, state.cycle(LIT));
            level.playSound(null, pos, Content.SOFT_CLICK.value(), SoundSource.BLOCKS, 0.6F, state.getValue(LIT) ? 0.8F : 1);
        }
        return InteractionResult.SUCCESS;
    }
}
