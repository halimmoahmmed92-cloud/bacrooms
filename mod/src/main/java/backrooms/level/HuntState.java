package backrooms.level;

import backrooms.Backrooms;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.RandomSource;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

/** The hunt for the four beacons, shared by the whole server and saved with the world. */
public class HuntState extends SavedData {
    /** Where a beacon room is: from the bell, [forward] blocks into a wing, then [sideways] blocks after the turn. */
    public record Site(BlockPos corner, Direction wing, int forward, Direction turn, int sideways) {
        static final Codec<Site> CODEC = RecordCodecBuilder.create(i -> i.group(
            BlockPos.CODEC.fieldOf("corner").forGetter(Site::corner), Direction.CODEC.fieldOf("wing").forGetter(Site::wing), Codec.INT.fieldOf("forward").forGetter(Site::forward),
            Direction.CODEC.fieldOf("turn").forGetter(Site::turn), Codec.INT.fieldOf("sideways").forGetter(Site::sideways)).apply(i, Site::new));
    }

    private static final Codec<HuntState> CODEC = RecordCodecBuilder.create(i -> i.group(
        Codec.INT.fieldOf("portal_seed").forGetter(s -> s.portalSeed),
        BlockPos.CODEC.optionalFieldOf("reception").forGetter(s -> Optional.ofNullable(s.reception)),
        Site.CODEC.listOf().optionalFieldOf("sites", List.of()).forGetter(s -> s.sites),
        Codec.INT.optionalFieldOf("lit", 0).forGetter(s -> s.lit),
        Codec.INT.optionalFieldOf("bodies", 0).forGetter(s -> s.bodies),
        BlockPos.CODEC.listOf().optionalFieldOf("old_rooms", List.of()).forGetter(s -> s.oldRooms)).apply(i, HuntState::new));
    private static final SavedDataType<HuntState> TYPE = new SavedDataType<>(Backrooms.id("hunt"), HuntState::new, CODEC, DataFixTypes.SAVED_DATA_COMMAND_STORAGE);

    private final int portalSeed;
    private BlockPos reception;
    private List<Site> sites;
    /** One bit per beacon. */
    private int lit;
    /** Explorers searched since the hunt began: the first eight carry the eight journals. */
    private int bodies;
    /** Rooms of earlier hunts that still have to go dark, as soon as somebody comes near. */
    private final List<BlockPos> oldRooms;

    private HuntState() {
        this(RandomSource.create().nextIntBetweenInclusive(1, 2_000_000_000), Optional.empty(), List.of(), 0, 0, List.of());
    }

    private HuntState(int portalSeed, Optional<BlockPos> reception, List<Site> sites, int lit, int bodies, List<BlockPos> oldRooms) {
        this.portalSeed = portalSeed;
        this.reception = reception.orElse(null);
        this.sites = List.copyOf(sites);
        this.lit = lit;
        this.bodies = bodies;
        this.oldRooms = new ArrayList<>(oldRooms);
    }

    public static HuntState get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(TYPE);
    }

    public int portalSeed() {
        return portalSeed;
    }

    public boolean started() {
        return reception != null;
    }

    public BlockPos reception() {
        return reception;
    }

    public Site site(BeaconColour colour) {
        return sites.get(colour.ordinal());
    }

    public boolean isLit(BeaconColour colour) {
        return (lit >> colour.ordinal() & 1) == 1;
    }

    public int litCount() {
        return Integer.bitCount(lit);
    }

    public boolean escapeOpen() {
        return litCount() == BeaconColour.values().length;
    }

    void begin(BlockPos newReception, List<Site> newSites) {
        reception = newReception;
        sites = List.copyOf(newSites);
        setDirty();
    }

    void light(BeaconColour colour) {
        lit |= 1 << colour.ordinal();
        setDirty();
    }

    /** Number of the explorer being searched, from 0. */
    public int nextBody() {
        setDirty();
        return bodies++;
    }

    List<BlockPos> oldRooms() {
        return oldRooms;
    }

    /** Everything goes dark. The next player inside decides where the new Reception is. */
    void reset() {
        if (reception != null) oldRooms.add(reception);
        sites.forEach(site -> oldRooms.add(site.corner()));
        reception = null;
        sites = List.of();
        lit = 0;
        bodies = 0;
        setDirty();
    }
}
