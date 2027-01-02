package backrooms;

import backrooms.block.CeilingLightBlock;
import backrooms.block.ChalkMarkBlock;
import backrooms.block.FlashlightGlowBlock;
import backrooms.block.FurnitureBlock;
import backrooms.block.LeakingCeilingBlock;
import backrooms.block.OfficeTableBlock;
import backrooms.block.OldComputerBlock;
import backrooms.block.SignalLampBlock;
import backrooms.block.WingBeaconBlock;
import backrooms.block.WingBeaconBlockEntity;
import backrooms.entity.CorpseEntity;
import backrooms.entity.SteveEntity;
import backrooms.item.CassetteItem;
import backrooms.item.FlashlightItem;
import com.mojang.serialization.Codec;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.gamerule.v1.GameRuleBuilder;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Unit;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.food.Foods;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.sounds.BlockSoundSet;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.gamerules.GameRule;
import net.minecraft.world.level.gamerules.GameRuleCategory;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Every block, item, entity, sound and setting the mod adds to the game. */
public final class Content {
    private Content() {}

    // ---------- data stored on items ----------
    /** Present on a flashlight that is switched on. */
    public static final DataComponentType<Unit> LIT = component("lit", DataComponentType.<Unit>builder().persistent(Unit.CODEC).networkSynchronized(Unit.STREAM_CODEC).ignoreSwapAnimation());
    /** Ticks of light left in a flashlight. */
    public static final DataComponentType<Integer> CHARGE = component("charge", DataComponentType.<Integer>builder().persistent(Codec.intRange(0, Flashlight.FULL)).networkSynchronized(ByteBufCodecs.VAR_INT).ignoreSwapAnimation());
    /** Which recording is on a cassette. */
    public static final DataComponentType<Integer> RECORDING = component("recording", DataComponentType.<Integer>builder().persistent(Codec.intRange(1, CassetteItem.RECORDINGS)).networkSynchronized(ByteBufCodecs.VAR_INT));

    // ---------- blocks ----------
    private static final float UNBREAKABLE = -1, BLAST_PROOF = 3600000;
    public static final ChalkMarkBlock CHALK_MARK = block("chalk_mark", ChalkMarkBlock::new,
        Properties.of().noCollision().noOcclusion().instabreak().noLootTable().sound(BlockSoundSets.CALCITE).pushReaction(PushReaction.POPPED));
    public static final WingBeaconBlock WING_BEACON = block("wing_beacon", WingBeaconBlock::new,
        Properties.of().strength(UNBREAKABLE, BLAST_PROOF).noLootTable().noOcclusion().pushReaction(PushReaction.IMMOVEABLE).lightLevel(s -> s.getValue(WingBeaconBlock.LIT) ? 15 : 0));
    public static final SignalLampBlock SIGNAL_LAMP = block("signal_lamp", SignalLampBlock::new,
        Properties.of().strength(1.8F).noLootTable().lightLevel(s -> s.getValue(SignalLampBlock.LIT) ? 7 : 0));
    public static final LeakingCeilingBlock LEAKING_CEILING = block("leaking_ceiling", LeakingCeilingBlock::new,
        Properties.of().strength(1).noLootTable().sound(BlockSoundSets.MUD));
    public static final FlashlightGlowBlock FLASHLIGHT_GLOW = block("flashlight_glow", FlashlightGlowBlock::new,
        Properties.of().strength(UNBREAKABLE, BLAST_PROOF).replaceable().noCollision().noOcclusion().noLootTable().noTerrainParticles().lightLevel(s -> 15));
    public static final BlockEntityType<WingBeaconBlockEntity> WING_BEACON_ENTITY = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, Backrooms.id("wing_beacon"),
        FabricBlockEntityTypeBuilder.create(WingBeaconBlockEntity::new, WING_BEACON).build());

    // ---------- what the offices are built of ----------
    /** Everything the creative tab shows after the tools. */
    private static final List<Block> BUILDING = new ArrayList<>();
    public static final Block WALLPAPER = wall("wallpaper"), TORN_WALLPAPER = wall("torn_wallpaper"), DAMP_WALLPAPER = wall("damp_wallpaper"),
        WALLPAPER_SKIRTING = wall("wallpaper_skirting"), WALLPAPER_OUTLET = wall("wallpaper_outlet"),
        PLASTER = wall("plaster"), PLASTER_SKIRTING = wall("plaster_skirting");
    public static final Block OFFICE_CARPET = carpet("office_carpet", MapColor.COLOR_BROWN), WORN_OFFICE_CARPET = carpet("worn_office_carpet", MapColor.COLOR_BROWN),
        DAMP_OFFICE_CARPET = carpet("damp_office_carpet", MapColor.TERRACOTTA_BROWN);
    public static final Block CEILING_TILE = tile("ceiling_tile"), OLD_CEILING_TILE = tile("old_ceiling_tile"), STAINED_CEILING_TILE = tile("stained_ceiling_tile"), CEILING_VENT = tile("ceiling_vent");
    /** The ordinary lamp, the one that fails now and then, and the cold one that darkness never puts out. */
    public static final CeilingLightBlock FLUORESCENT_LIGHT = light("fluorescent_light"), FAULTY_LIGHT = light("faulty_light"), COLD_LIGHT = light("cold_light");
    public static final Block EXIT_SIGN = building("exit_sign", p -> new FurnitureBlock(p, facing(Block.box(1, 4, 14, 15, 12, 16))),
        Properties.of().strength(0.5F).mapColor(MapColor.COLOR_GREEN).sound(BlockSoundSets.LANTERN).noOcclusion().lightLevel(s -> 5).pushReaction(PushReaction.POPPED));
    public static final Block OFFICE_CHAIR = building("office_chair", p -> new FurnitureBlock(p, facing(Shapes.or(Block.box(3, 0, 3, 13, 10, 13), Block.box(3, 10, 12, 13, 20, 14)))),
        Properties.of().strength(1).mapColor(MapColor.COLOR_GRAY).sound(BlockSoundSets.WOOL).noOcclusion());
    public static final Block OFFICE_TABLE = building("office_table", OfficeTableBlock::new,
        Properties.of().strength(1.5F).mapColor(MapColor.WOOD).sound(BlockSoundSets.WOOD).noOcclusion());
    public static final Block FILING_CABINET = building("filing_cabinet", p -> new FurnitureBlock(p, facing(Block.box(1, 0, 1, 15, 16, 16))),
        Properties.of().strength(2).mapColor(MapColor.METAL).sound(BlockSoundSets.METAL).noOcclusion());
    public static final Block CUBICLE_WALL = building("cubicle_wall", Block::new, Properties.of().strength(1).mapColor(MapColor.COLOR_LIGHT_GRAY).sound(BlockSoundSets.WOOL));
    public static final Block SERVER_RACK = building("server_rack", p -> new FurnitureBlock(p, facing(Shapes.block())),
        Properties.of().strength(2).mapColor(MapColor.COLOR_BLACK).sound(BlockSoundSets.METAL).lightLevel(s -> 3));
    public static final Block OLD_COMPUTER = building("old_computer", p -> new OldComputerBlock(p, facing(Shapes.or(Block.box(2, 0, 1, 14, 2, 15), Block.box(3, 2, 6, 13, 12, 14)))),
        Properties.of().strength(1).mapColor(MapColor.SAND).sound(BlockSoundSets.METAL).noOcclusion().lightLevel(s -> s.getValue(OldComputerBlock.LIT) ? 6 : 0));

    // ---------- items ----------
    public static final Item FLASHLIGHT = item("flashlight", FlashlightItem::new, new Item.Properties().stacksTo(1).component(CHARGE, Flashlight.FULL));
    public static final Item BATTERY = item("battery", Item::new, new Item.Properties());
    public static final Item CHALK = item("chalk", p -> new BlockItem(CHALK_MARK, p), new Item.Properties());
    public static final Item ALMOND_WATER = item("almond_water", Item::new, new Item.Properties().stacksTo(16)
        .food(Foods.HONEY_BOTTLE, Consumables.HONEY_BOTTLE).craftRemainder(Items.GLASS_BOTTLE).usingConvertsTo(Items.GLASS_BOTTLE));
    public static final Item CASSETTE = item("cassette", CassetteItem::new, new Item.Properties().stacksTo(1).component(RECORDING, 1));

    // ---------- entities ----------
    public static final EntityType<CorpseEntity> CORPSE = entity("corpse", EntityType.Builder.of(CorpseEntity::new, MobCategory.MISC).sized(0.8F, 1.1F).clientTrackingRange(10).noLootTable());
    /** Steve is never saved: he belongs to a player who is online. */
    public static final EntityType<SteveEntity> STEVE = entity("steve", EntityType.Builder.of(SteveEntity::new, MobCategory.MISC).sized(0.6F, 1.8F).eyeHeight(1.62F).clientTrackingRange(10).noLootTable().noSave());

    // ---------- sounds ----------
    public static final Holder<SoundEvent> HUM = sound("ambient.hum"), DRONE = sound("deep.drone"), PHONE = sound("phone.ring"), KNOCK = sound("wall.knock"),
        STEP = sound("step.carpet"), STEVE_APPEARS = sound("stalker.drop"), SOFT_CLICK = sound("soft.click");
    /** What the camcorders filmed, in the order of their numbers. */
    public static final List<Holder<SoundEvent>> RECORDINGS = List.of(sound("tape.1"), sound("tape.2"), sound("tape.3"));

    // ---------- what is remembered about a player ----------
    public static final AttachmentType<Visitor> VISITOR = AttachmentRegistry.create(Backrooms.id("visitor"), b -> b.persistent(Visitor.CODEC).copyOnDeath().initializer(() -> Visitor.NEW));

    // ---------- settings ----------
    /** How many of every 100 blocks of Overworld floor drop you into the Backrooms. 0 turns the portals off. */
    public static final GameRule<Integer> PORTAL_DENSITY = GameRuleBuilder.forInteger(10).range(0, 100).category(GameRuleCategory.MISC).buildAndRegister(Backrooms.id("portal_density"));

    // ---------- groups of blocks ----------
    public static final TagKey<Block> WALLS = TagKey.create(Registries.BLOCK, Backrooms.id("walls"));
    public static final TagKey<Block> FLOOR = TagKey.create(Registries.BLOCK, Backrooms.id("floor"));

    static void register() {
        FabricDefaultAttributeRegistry.register(STEVE, SteveEntity.attributes());
        Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, Backrooms.id("main"), FabricCreativeModeTab.builder()
            .title(Component.translatable("itemGroup.backrooms")).icon(() -> new ItemStack(FLASHLIGHT))
            .displayItems((parameters, output) -> {
                List.of(FLASHLIGHT, BATTERY, CHALK, ALMOND_WATER).forEach(output::accept);
                for (int i = 1; i <= CassetteItem.RECORDINGS; i++) output.accept(CassetteItem.of(i));
                BUILDING.forEach(output::accept);
            }).build());
    }

    private static <T> DataComponentType<T> component(String name, DataComponentType.Builder<T> builder) {
        return Registry.register(BuiltInRegistries.DATA_COMPONENT_TYPE, Backrooms.id(name), builder.build());
    }

    private static <T extends Block> T block(String name, Function<Properties, T> factory, Properties properties) {
        ResourceKey<Block> key = ResourceKey.create(Registries.BLOCK, Backrooms.id(name));
        return Registry.register(BuiltInRegistries.BLOCK, key, factory.apply(properties.setId(key)));
    }

    /** A block players can hold and build with. */
    private static <T extends Block> T building(String name, Function<Properties, T> factory, Properties properties) {
        T block = block(name, factory, properties);
        item(name, p -> new BlockItem(block, p), new Item.Properties().useBlockDescriptionPrefix());
        BUILDING.add(block);
        return block;
    }

    private static Block plain(String name, float strength, MapColor colour, ResourceKey<BlockSoundSet> sound) {
        return building(name, Block::new, Properties.of().strength(strength).mapColor(colour).sound(sound));
    }

    private static Block wall(String name) {
        return plain(name, 2, MapColor.COLOR_YELLOW, BlockSoundSets.WOOD);
    }

    private static Block carpet(String name, MapColor colour) {
        return plain(name, 1, colour, BlockSoundSets.WOOL);
    }

    private static Block tile(String name) {
        return plain(name, 0.8F, MapColor.SAND, BlockSoundSets.CALCITE);
    }

    private static CeilingLightBlock light(String name) {
        return building(name, CeilingLightBlock::new, Properties.of().strength(0.5F).mapColor(MapColor.QUARTZ).sound(BlockSoundSets.GLASS));
    }

    private static Map<Direction, VoxelShape> facing(VoxelShape north) {
        return Shapes.rotateHorizontal(north);
    }

    private static Item item(String name, Function<Item.Properties, Item> factory, Item.Properties properties) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Backrooms.id(name));
        return Registry.register(BuiltInRegistries.ITEM, key, factory.apply(properties.setId(key)));
    }

    private static <T extends Entity> EntityType<T> entity(String name, EntityType.Builder<T> builder) {
        ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, Backrooms.id(name));
        return Registry.register(BuiltInRegistries.ENTITY_TYPE, key, builder.build(key));
    }

    private static Holder<SoundEvent> sound(String name) {
        Identifier id = Backrooms.id(name);
        return Registry.registerForHolder(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id));
    }
}
