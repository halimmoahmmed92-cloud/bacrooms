package backrooms.block;

import backrooms.Content;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Holds nothing: it is there so that the client can draw the beam of a burning beacon. */
public class WingBeaconBlockEntity extends BlockEntity {
    public WingBeaconBlockEntity(BlockPos pos, BlockState state) {
        super(Content.WING_BEACON_ENTITY, pos, state);
    }
}
