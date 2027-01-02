package backrooms.entity;

import backrooms.Backrooms;
import backrooms.Content;
import backrooms.item.CassetteItem;
import backrooms.level.HuntState;
import backrooms.level.Journals;
import backrooms.level.Spots;
import com.mojang.serialization.Codec;
import java.util.Locale;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.decoration.Mannequin;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ResolvableProfile;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;

/**
 * A dead body with pockets: an explorer from long ago, or a player who died here.
 * Everybody who searches it opens the same inventory, so nothing is ever lost or copied.
 */
public class CorpseEntity extends Entity {
    public enum Posture implements StringRepresentable {
        SIT(0.9F, 1.15F), SLUMP(1.0F, 1.0F), STAND(0.6F, 1.8F), LIE(1.5F, 0.5F);

        static final Codec<Posture> CODEC = StringRepresentable.fromEnum(Posture::values);
        private final EntityDimensions size;

        Posture(float width, float height) {
            size = EntityDimensions.fixed(width, height);
        }

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    /** The camcorder some explorers wear around their neck. */
    public enum Camera implements StringRepresentable {
        NONE, RECORDING, EMPTY;

        static final Codec<Camera> CODEC = StringRepresentable.fromEnum(Camera::values);

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    public static final int CLOTHES = 4;
    /** One explorer in this many has a camera. */
    private static final int CAMERAS = 3;
    private static final int POCKETS = 27, EVERYTHING = 54;
    private static final ResourceKey<LootTable> LOOT = ResourceKey.create(Registries.LOOT_TABLE, Backrooms.id("explorer"));
    private static final EntityDataAccessor<Integer> DATA_POSTURE = SynchedEntityData.defineId(CorpseEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DATA_CLOTHES = SynchedEntityData.defineId(CorpseEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DATA_CAMERA = SynchedEntityData.defineId(CorpseEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> DATA_PLAYER = SynchedEntityData.defineId(CorpseEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<ResolvableProfile> DATA_PROFILE = SynchedEntityData.defineId(CorpseEntity.class, EntityDataSerializers.RESOLVABLE_PROFILE);

    private final SimpleContainer contents = new SimpleContainer(EVERYTHING) {
        @Override
        public boolean stillValid(Player player) {
            return !isRemoved() && player.isWithinEntityInteractionRange(CorpseEntity.this, 4);
        }
    };
    /** An explorer's pockets are filled when somebody opens them for the first time. */
    private boolean opened;
    private String who = "";
    private boolean hadItems;

    public CorpseEntity(EntityType<? extends CorpseEntity> type, Level level) {
        super(type, level);
    }

    /** Moves everything a dying player carries into a new body where they fell. Anything that does not fit stays with them and drops as usual. */
    public static void leaveBehind(ServerPlayer player) {
        ServerLevel level = player.level();
        player.doCloseContainer();   // what was on the cursor or in the crafting grid goes back to the inventory first
        CorpseEntity body = new CorpseEntity(Content.CORPSE, level);
        body.entityData.set(DATA_PLAYER, true);
        body.entityData.set(DATA_PROFILE, ResolvableProfile.createResolved(player.getGameProfile()));
        body.who = player.getGameProfile().name();
        Vec3 floor = Spots.below(level, player.position());
        body.snapTo(floor.x, floor.y, floor.z, player.getYRot(), 0);
        if (!level.addFreshEntity(body)) return;
        Inventory inventory = player.getInventory();
        int next = 0;
        for (int slot = 0; slot < inventory.getContainerSize() && next < EVERYTHING; slot++) {
            ItemStack stack = inventory.removeItemNoUpdate(slot);
            if (stack.isEmpty()) continue;
            stack.remove(Content.LIT);
            body.contents.setItem(next++, stack);
        }
        body.hadItems = next > 0;
    }

    public boolean isPlayer() {
        return entityData.get(DATA_PLAYER);
    }

    public ResolvableProfile profile() {
        return entityData.get(DATA_PROFILE);
    }

    public Posture posture() {
        return Posture.values()[Math.clamp(entityData.get(DATA_POSTURE), 0, Posture.values().length - 1)];
    }

    public int clothes() {
        return Math.floorMod(entityData.get(DATA_CLOTHES), CLOTHES);
    }

    public Camera camera() {
        return Camera.values()[Math.clamp(entityData.get(DATA_CAMERA), 0, Camera.values().length - 1)];
    }

    public void setCamera(Camera camera) {
        entityData.set(DATA_CAMERA, camera.ordinal());
    }

    public Container contents() {
        return contents;
    }

    // ---------- searching ----------
    @Override
    public InteractionResult interact(Player player, InteractionHand hand, Vec3 location) {
        if (player.isSpectator()) return InteractionResult.PASS;
        if (player instanceof ServerPlayer serverPlayer) search(serverPlayer);
        return InteractionResult.SUCCESS;
    }

    public void search(ServerPlayer player) {
        if (!isPlayer() && !opened) fillPockets(player);
        level().playSound(null, getX(), getY(), getZ(), SoundEvents.ARMOR_EQUIP_LEATHER, SoundSource.PLAYERS, 1, 0.6F);
        Component title = who.isEmpty() ? Component.translatable("container.backrooms.nobody") : Component.translatable("container.backrooms.pockets", who);
        player.openMenu(new SimpleMenuProvider((id, inventory, p) -> isPlayer() ? ChestMenu.sixRows(id, inventory, contents) : ChestMenu.threeRows(id, inventory, contents), title));
    }

    /** The first eight bodies found are the eight explorers, in order. After that, half of them carry a torn copy of a journal. */
    private void fillPockets(ServerPlayer player) {
        ServerLevel level = player.level();
        HuntState hunt = HuntState.get(level.getServer());
        opened = true;
        int journal = -1, generation = Journals.ORIGINAL;
        if (hunt.started()) {
            journal = hunt.nextBody();
            if (journal >= Journals.ALL.size()) {
                generation = Journals.TORN_COPY;
                journal = random.nextInt(2 * Journals.ALL.size());
                if (journal >= Journals.ALL.size()) journal = -1;
            }
        }
        if (journal < 0) {
            tell(player, Component.translatable("message.backrooms.body.nobody"));
        } else {
            Journals.Journal author = Journals.ALL.get(journal);
            contents.setItem(POCKETS / 2, Journals.book(hunt, journal, generation));
            if (journal == Journals.INES) contents.setItem(POCKETS / 2 - 1, Journals.compass(hunt));
            if (generation == Journals.ORIGINAL) {
                who = author.author();
                if (journal == Journals.CORIN) contents.setItem(POCKETS / 2 - 1, new ItemStack(Content.BATTERY, 5));
                tell(player, Component.translatable("message.backrooms.body.explorer", Component.literal(author.author()).withStyle(s -> s.withColor(ChatFormatting.WHITE).withItalic(false)), author.role()));
            } else {
                tell(player, Component.translatable("message.backrooms.body.copy", author.author()));
            }
        }
        if (camera() == Camera.RECORDING) {
            contents.setItem(POCKETS / 2 + 1, CassetteItem.of(random.nextIntBetweenInclusive(1, CassetteItem.RECORDINGS)));
            tell(player, Component.translatable("message.backrooms.body.camera"));
        }
        LootParams loot = new LootParams.Builder(level).withParameter(LootContextParams.ORIGIN, position()).withOptionalParameter(LootContextParams.THIS_ENTITY, player).create(LootContextParamSets.CHEST);
        for (ItemStack stack : level.getServer().reloadableRegistries().getLootTable(LOOT).getRandomItems(loot)) putSomewhere(stack);
    }

    private void putSomewhere(ItemStack stack) {
        int first = random.nextInt(POCKETS);
        for (int i = 0; i < POCKETS; i++) {
            int slot = (first + i) % POCKETS;
            if (contents.getItem(slot).isEmpty()) {
                contents.setItem(slot, stack);
                return;
            }
        }
    }

    private static void tell(ServerPlayer player, MutableComponent message) {
        player.sendSystemMessage(message.withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }

    @Override
    public void tick() {
        super.tick();
        // the body of a player goes away once everything has been taken
        if (!level().isClientSide() && hadItems && isPlayer() && contents.isEmpty()) discard();
        // the red light goes out with the cassette
        if (!level().isClientSide() && opened && camera() != Camera.NONE && tickCount % 5 == 0) setCamera(contents.hasAnyMatching(stack -> stack.is(Content.CASSETTE)) ? Camera.RECORDING : Camera.EMPTY);
    }

    // ---------- shape ----------
    @Override
    public EntityDimensions getDimensions(Pose pose) {
        return posture().size;
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> accessor) {
        super.onSyncedDataUpdated(accessor);
        if (DATA_POSTURE.equals(accessor)) refreshDimensions();
    }

    @Override
    public boolean isPickable() {
        return !isRemoved();
    }

    @Override
    public boolean skipAttackInteraction(Entity source) {
        return true;
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        return false;
    }

    @Override
    public boolean ignoreExplosion(Explosion explosion) {
        return true;
    }

    @Override
    public PushReaction getPistonPushReaction() {
        return PushReaction.IGNORE_ENTITY;
    }

    @Override
    protected Component getTypeName() {
        return who == null || who.isEmpty() ? super.getTypeName() : Component.literal(who);
    }

    // ---------- saving ----------
    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(DATA_POSTURE, 0);
        builder.define(DATA_CLOTHES, 0);
        builder.define(DATA_CAMERA, 0);
        builder.define(DATA_PLAYER, false);
        builder.define(DATA_PROFILE, Mannequin.DEFAULT_PROFILE);
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        output.store("pose", Posture.CODEC, posture());
        output.putInt("clothes", clothes());
        output.store("camera", Camera.CODEC, camera());
        output.putBoolean("opened", opened);
        output.putString("who", who);
        if (isPlayer()) output.store("profile", ResolvableProfile.CODEC, profile());
        ContainerHelper.saveAllItems(output, contents.getItems());
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        entityData.set(DATA_POSTURE, input.read("pose", Posture.CODEC).orElse(Posture.SIT).ordinal());
        entityData.set(DATA_CLOTHES, input.getInt("clothes").orElseGet(() -> random.nextInt(CLOTHES)));   // the level leaves it out
        opened = input.getBooleanOr("opened", false);
        who = input.getStringOr("who", "");
        boolean explorer = !opened && input.read("profile", ResolvableProfile.CODEC).isEmpty();   // the level leaves the camera out as well
        setCamera(input.read("camera", Camera.CODEC).orElseGet(() -> explorer && random.nextInt(CAMERAS) == 0 ? Camera.RECORDING : Camera.NONE));
        input.read("profile", ResolvableProfile.CODEC).ifPresent(profile -> {
            entityData.set(DATA_PLAYER, true);
            entityData.set(DATA_PROFILE, profile);
        });
        contents.clearContent();
        ContainerHelper.loadAllItems(input, contents.getItems());
        hadItems = !contents.isEmpty();
    }
}
