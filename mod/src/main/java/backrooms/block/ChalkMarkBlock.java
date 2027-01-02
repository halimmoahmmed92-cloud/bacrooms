package backrooms.block;

import java.util.EnumMap;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A chalk arrow on a floor, a wall or a ceiling.
 * ROTATION counts eighths of a turn. On floors and ceilings 0 points north and 2 east; on walls 0 points up and 2 to the right.
 */
public class ChalkMarkBlock extends Block {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.FACING;
    public static final IntegerProperty ROTATION = IntegerProperty.create("rotation", 0, 7);
    private static final Map<Direction, VoxelShape> SHAPES = new EnumMap<>(Map.of(
        Direction.UP, box(1, 0, 1, 15, 1, 15), Direction.DOWN, box(1, 15, 1, 15, 16, 15),
        Direction.NORTH, box(1, 1, 15, 15, 15, 16), Direction.SOUTH, box(1, 1, 0, 15, 15, 1),
        Direction.WEST, box(15, 1, 1, 16, 15, 15), Direction.EAST, box(0, 1, 1, 1, 15, 15)));

    public ChalkMarkBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.UP).setValue(ROTATION, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, ROTATION);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction side = context.getClickedFace();
        int turn = side.getAxis() == Direction.Axis.Y ? eighth(context.getRotation() + 180) : 0;   // the arrow points where you look
        BlockState state = defaultBlockState().setValue(FACING, side).setValue(ROTATION, turn);
        return state.canSurvive(context.getLevel(), context.getClickedPos()) ? state : null;
    }

    private static int eighth(float degrees) {
        return Math.floorMod(Math.round(degrees / 45), 8);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide()) {
            level.setBlockAndUpdate(pos, state.cycle(ROTATION));
            state.getSounds(level).placeSound().ifPresent(sound -> level.playSound(null, pos, sound.value(), SoundSource.BLOCKS, 0.4F, 1.8F));
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        Direction side = state.getValue(FACING);
        BlockPos support = pos.relative(side.getOpposite());
        return level.getBlockState(support).isFaceSturdy(level, support, side);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return canSurvive(state, level, pos) ? state : Blocks.AIR.defaultBlockState();
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        Direction side = state.getValue(FACING);
        if (side.getAxis() == Direction.Axis.Y) return state.setValue(ROTATION, Math.floorMod(state.getValue(ROTATION) + rotation.ordinal() * 2, 8));
        return state.setValue(FACING, rotation.rotate(side));
    }

    @Override
    protected boolean propagatesSkylightDown(BlockState state) {
        return true;
    }
}
