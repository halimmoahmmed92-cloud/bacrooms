package backrooms.level;

import backrooms.Backrooms;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.LodestoneTracker;
import net.minecraft.world.item.component.WrittenBookContent;

/** The eight journals. Their clues are filled in from the real positions when a book is found. */
public final class Journals {
    public record Journal(String title, String author, String role, List<String> pages) {
        static final Codec<Journal> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.STRING.fieldOf("title").forGetter(Journal::title), Codec.STRING.fieldOf("author").forGetter(Journal::author),
            Codec.STRING.fieldOf("role").forGetter(Journal::role), Codec.STRING.listOf().fieldOf("pages").forGetter(Journal::pages)).apply(i, Journal::new));
    }

    public static final List<Journal> ALL = load();
    /** Ines carries a compass to the bell, Corin a handful of batteries. */
    public static final int INES = 0, CORIN = 4;
    public static final int ORIGINAL = 0, TORN_COPY = 3;

    private Journals() {}

    private static List<Journal> load() {
        try (Reader reader = new InputStreamReader(Journals.class.getResourceAsStream("/data/backrooms/journals.json"), StandardCharsets.UTF_8)) {
            return Journal.CODEC.listOf().parse(JsonOps.INSTANCE, JsonParser.parseReader(reader)).getOrThrow();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    public static ItemStack book(HuntState hunt, int number, int generation) {
        Journal journal = ALL.get(number);
        Map<String, String> clues = clues(hunt);
        List<Filterable<Component>> pages = journal.pages().stream().map(page -> {
            for (Map.Entry<String, String> clue : clues.entrySet()) page = page.replace("$(" + clue.getKey() + ")", clue.getValue());
            return Filterable.<Component>passThrough(Component.literal(page));
        }).toList();
        ItemStack book = new ItemStack(Items.WRITTEN_BOOK);
        book.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(journal.title()), journal.author(), generation, pages, true));
        return book;
    }

    static Map<String, String> clues(HuntState hunt) {
        Map<String, String> clues = new HashMap<>();
        for (BeaconColour colour : BeaconColour.values()) {
            HuntState.Site site = hunt.site(colour);
            String name = colour.getSerializedName();
            clues.put(name + "_w", site.wing().getSerializedName());
            clues.put(name + "_f", String.valueOf(site.forward()));
            clues.put(name + "_t", site.turn().getSerializedName());
            clues.put(name + "_s", String.valueOf(site.sideways()));
        }
        clues.put("blue_x", clues.get("red_w"));   // Corin's mistake: he sends people to the red wing
        return clues;
    }

    public static ItemStack compass(HuntState hunt) {
        ItemStack compass = new ItemStack(Items.COMPASS);
        compass.set(DataComponents.LODESTONE_TRACKER, new LodestoneTracker(Optional.of(GlobalPos.of(Backrooms.LEVEL0, Hunt.bell(hunt))), false));
        compass.set(DataComponents.ITEM_NAME, Component.translatable("item.backrooms.ines_compass"));
        return compass;
    }
}
