package backrooms;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.network.protocol.game.ClientboundStopSoundPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;

/** Sounds that only one player hears: everybody has their own Backrooms. */
final class Sounds {
    private Sounds() {}

    static void play(ServerPlayer player, Holder<SoundEvent> sound, Vec3 at, float volume, float pitch) {
        player.connection.send(new ClientboundSoundPacket(sound, SoundSource.AMBIENT, at.x, at.y, at.z, volume, pitch, player.getRandom().nextLong()));
    }

    static void play(ServerPlayer player, SoundEvent sound, Vec3 at, float volume, float pitch) {
        play(player, BuiltInRegistries.SOUND_EVENT.wrapAsHolder(sound), at, volume, pitch);
    }

    static void stop(ServerPlayer player, Holder<SoundEvent> sound) {
        player.connection.send(new ClientboundStopSoundPacket(sound.value().location(), SoundSource.AMBIENT));
    }
}
