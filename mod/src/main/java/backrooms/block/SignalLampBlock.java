package backrooms.block;

import backrooms.level.BeaconColour;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;

/** One of the four lamps above the Reception desk. It lights up with its beacon. */
public class SignalLampBlock extends Block {
    public static final EnumProperty<BeaconColour> COLOUR = WingBeaconBlock.COLOUR;
    public static final BooleanProperty LIT = BlockStateProperties.LIT;

    public SignalLampBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(COLOUR, BeaconColour.RED).setValue(LIT, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(COLOUR, LIT);
    }
}
