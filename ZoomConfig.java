package dev.zoom.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.util.math.BlockPos;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public final class ZoomConfig {
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("zoom.json");
    public static Data data = new Data();
    private ZoomConfig() {}

    public static final class Data {
        public boolean enabled = false;
        public int scanRadius = 32;
        public int timerAssociationRadius = 5;
        public int waitAfterLootSeconds = 30;
        public int teleportWaitSeconds = 8;
        public boolean pauseWithoutInvisibility = false;
        public String homeCommand = "home";
        public String clanHomeCommand = "clan home";
        public String storageChest = "";
        public int activeCity = 0;
        public List<City> cities = new ArrayList<>(List.of(new City("Город 1")));
    }
    public static final class City {
        public String name;
        public List<String> chests = new ArrayList<>();
        public City(String name) { this.name = name; }
    }
    public static void load() {
        try {
            Files.createDirectories(FILE.getParent());
            if (Files.exists(FILE)) {
                Data loaded = GSON.fromJson(Files.readString(FILE), Data.class);
                if (loaded != null) data = loaded;
            } else save();
            normalize();
        } catch (Exception e) { System.err.println("[Zoom] Config load: " + e); }
    }
    public static void save() {
        try { Files.createDirectories(FILE.getParent()); Files.writeString(FILE, GSON.toJson(data)); }
        catch (Exception e) { System.err.println("[Zoom] Config save: " + e); }
    }
    private static void normalize() {
        if (data.cities == null || data.cities.isEmpty()) data.cities = new ArrayList<>(List.of(new City("Город 1")));
        if (data.activeCity < 0 || data.activeCity >= data.cities.size()) data.activeCity = 0;
        if (data.scanRadius < 4) data.scanRadius = 4;
        if (data.timerAssociationRadius < 2) data.timerAssociationRadius = 2;
        if (data.waitAfterLootSeconds < 0) data.waitAfterLootSeconds = 0;
        if (data.teleportWaitSeconds < 1) data.teleportWaitSeconds = 1;
        for (City city : data.cities) if (city.chests == null) city.chests = new ArrayList<>();
    }
    public static List<BlockPos> chestPositions() {
        normalize(); List<BlockPos> out = new ArrayList<>();
        for (String s : data.cities.get(data.activeCity).chests) {
            try { String[] p = s.split(","); if (p.length == 3) out.add(new BlockPos(Integer.parseInt(p[0].trim()), Integer.parseInt(p[1].trim()), Integer.parseInt(p[2].trim()))); }
            catch (RuntimeException ignored) { }
        }
        return out;
    }
    public static BlockPos storagePosition() {
        try { String[] p = data.storageChest.split(","); if (p.length == 3) return new BlockPos(Integer.parseInt(p[0].trim()), Integer.parseInt(p[1].trim()), Integer.parseInt(p[2].trim())); }
        catch (RuntimeException ignored) { }
        return null;
    }
}
