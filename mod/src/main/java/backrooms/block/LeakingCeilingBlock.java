package backrooms.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** A wet ceiling tile that drips. */
public class LeakingCeilingBlock extends Block {
    public LeakingCeilingBlock(Properties properties) {
        super(properties);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!level.getBlockState(pos.below()).isAir()) return;
        level.addParticle(ParticleTypes.FALLING_WATER, pos.getX() + 0.3 + random.nextDouble() * 0.4, pos.getY() - 0.05, pos.getZ() + 0.3 + random.nextDouble() * 0.4, 0, 0, 0);
        if (random.nextInt(4) == 0) level.playLocalSound(pos.getX() + 0.5, pos.getY() - 3, pos.getZ() + 0.5, SoundEvents.POINTED_DRIPSTONE_DRIP_WATER, SoundSource.AMBIENT, 0.6F, 1, false);
    }
}
