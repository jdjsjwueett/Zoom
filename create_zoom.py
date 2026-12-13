
from pathlib import Path

ROOT = Path("Zoom")

FILES = {
    "settings.gradle": r"""
pluginManagement {
    repositories {
        maven { url = 'https://maven.fabricmc.net/' }
        gradlePluginPortal()
        mavenCentral()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        maven { url = 'https://maven.fabricmc.net/' }
        mavenCentral()
    }
}
rootProject.name = 'Zoom'
""",

    "gradle.properties": r"""
org.gradle.jvmargs=-Xmx2G
org.gradle.parallel=true
minecraft_version=1.21.11
yarn_mappings=1.21.11+build.1
loader_version=0.18.4
fabric_version=0.141.4+1.21.11
mod_version=1.0.0
maven_group=dev.zoom
archives_base_name=Zoom
""",

    "build.gradle": r"""
plugins {
    id 'fabric-loom' version '1.14-SNAPSHOT'
}

version = project.mod_version
group = project.maven_group

base {
    archivesName = project.archives_base_name
}

repositories {
    mavenCentral()
}

dependencies {
    minecraft "com.mojang:minecraft:${project.minecraft_version}"
    mappings "net.fabricmc:yarn:${project.yarn_mappings}:v2"
    modImplementation "net.fabricmc:fabric-loader:${project.loader_version}"
    modImplementation "net.fabricmc.fabric-api:fabric-api:${project.fabric_version}"
}

processResources {
    inputs.property "version", project.version
    filesMatching("fabric.mod.json") {
        expand "version": project.version
    }
}

tasks.withType(JavaCompile).configureEach {
    options.release = 21
    options.encoding = "UTF-8"
}
""",

    ".github/workflows/build.yml": r"""
name: Build Zoom

on:
  workflow_dispatch:
  push:
    branches: [main, master]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: 21

      - uses: gradle/actions/setup-gradle@v4

      - name: Build
        run: gradle build --no-daemon

      - uses: actions/upload-artifact@v4
        with:
          name: Zoom-Mod
          path: build/libs/*.jar
""",

    "src/main/resources/fabric.mod.json": r"""
{
  "schemaVersion": 1,
  "id": "zoom",
  "version": "${version}",
  "name": "Zoom",
  "description": "Zoom client automation framework",
  "environment": "client",
  "entrypoints": {
    "client": [
      "dev.zoom.ZoomClient"
    ]
  },
  "depends": {
    "fabricloader": ">=0.18.0",
    "minecraft": "1.21.11",
    "java": ">=21",
    "fabric-api": "*"
  }
}
""",

    "src/main/java/dev/zoom/ZoomClient.java": r"""
package dev.zoom;

import dev.zoom.config.ZoomConfig;
import dev.zoom.gui.ZoomScreen;
import dev.zoom.automation.AutomationController;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;

import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;

import org.lwjgl.glfw.GLFW;

public class ZoomClient implements ClientModInitializer {
    private static KeyBinding menuKey;

    @Override
    public void onInitializeClient() {
        ZoomConfig.load();

        menuKey = KeyBindingHelper.registerKeyBinding(
            new KeyBinding(
                "key.zoom.menu",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_F7,
                KeyBinding.Category.MISC
            )
        );

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (menuKey.wasPressed()) {
                if (client.currentScreen == null) {
                    client.setScreen(new ZoomScreen());
                }
            }

            AutomationController.tick(client);
        });
    }
}
""",

    "src/main/java/dev/zoom/config/ZoomConfig.java": r"""
package dev.zoom.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.fabricmc.loader.api.FabricLoader;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public final class ZoomConfig {
    private static final Gson GSON =
        new GsonBuilder().setPrettyPrinting().create();

    private static final Path FILE =
        FabricLoader.getInstance().getConfigDir().resolve("zoom.json");

    public static Data data = new Data();

    public static class Data {
        public boolean enabled = false;
        public int activeCity = 0;
        public int waitAfterZeroSeconds = 1;
        public int waitAfterLootSeconds = 30;
        public String homeCommand = "home";
        public String clanHomeCommand = "clan home";
        public String storageChest = "";
        public List<City> cities = new ArrayList<>(
            List.of(new City("Город 1"))
        );
    }

    public static class City {
        public String name;
        public List<String> chests = new ArrayList<>();

        public City(String name) {
            this.name = name;
        }
    }

    public static void load() {
        try {
            Files.createDirectories(FILE.getParent());

            if (Files.exists(FILE)) {
                Data loaded = GSON.fromJson(
                    Files.readString(FILE), Data.class
                );
                if (loaded != null) data = loaded;
            } else {
                save();
            }

            if (data.cities == null) {
                data.cities = new ArrayList<>();
            }
        } catch (Exception e) {
            System.err.println("[Zoom] Config error: " + e.getMessage());
        }
    }

    public static void save() {
        try {
            Files.createDirectories(FILE.getParent());
            Files.writeString(FILE, GSON.toJson(data));
        } catch (Exception e) {
            System.err.println("[Zoom] Save error: " + e.getMessage());
        }
    }
}
""",

    "src/main/java/dev/zoom/baritone/BaritoneBridge.java": r"""
package dev.zoom.baritone;

import net.minecraft.client.MinecraftClient;
import net.minecraft.util.math.BlockPos;

public final class BaritoneBridge {
    private BaritoneBridge() {}

    public static void gotoBlock(MinecraftClient client, BlockPos pos) {
        if (client.player == null) return;

        client.player.networkHandler.sendChatMessage(
            "#goto " + pos.getX() + " " + pos.getZ()
        );
    }

    public static void stop(MinecraftClient client) {
        if (client.player == null) return;
        client.player.networkHandler.sendChatMessage("#stop");
    }
}
""",

    "src/main/java/dev/zoom/automation/ChestTimerReader.java": r"""
package dev.zoom.automation;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class ChestTimerReader {
    private static final Pattern TIMER =
        Pattern.compile("(\\d{1,2}):(\\d{2})");

    private ChestTimerReader() {}

    public static int parse(String text) {
        if (text == null) return -1;

        Matcher matcher = TIMER.matcher(text);
        if (!matcher.find()) return -1;

        try {
            int minutes = Integer.parseInt(matcher.group(1));
            int seconds = Integer.parseInt(matcher.group(2));

            if (seconds > 59) return -1;
            return minutes * 60 + seconds;
        } catch (NumberFormatException e) {
            return -1;
        }
    }
}
""",

    "src/main/java/dev/zoom/automation/AutomationController.java": r"""
package dev.zoom.automation;

import net.minecraft.client.MinecraftClient;

public final class AutomationController {
    private static int ticks;

    private AutomationController() {}

    public static void tick(MinecraftClient client) {
        if (client.player == null || client.world == null) return;

        if (++ticks >= 20) {
            ticks = 0;
        }
    }
}
""",

    "src/main/java/dev/zoom/gui/ZoomScreen.java": r"""
package dev.zoom.gui;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;

public class ZoomScreen extends Screen {
    public ZoomScreen() {
        super(Text.literal("Zoom"));
    }

    @Override
    protected void init() {
        int centerX = width / 2;
        int centerY = height / 2;

        addDrawableChild(
            net.minecraft.client.gui.widget.ButtonWidget.builder(
                Text.literal("Закрыть"),
                button -> close()
            ).dimensions(centerX - 60, centerY + 35, 120, 20).build()
        );
    }

    @Override
    public void render(
        DrawContext context,
        int mouseX,
        int mouseY,
        float delta
    ) {
        renderBackground(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(
            textRenderer,
            "ZOOM",
            width / 2,
            height / 2 - 35,
            0xFFFFFF
        );
        super.render(context, mouseX, mouseY, delta);
    }
}
""",

    "README.md": r"""
# Zoom

Minecraft Fabric 1.21.11 client mod.

## Build
Java 21 required.

    gradle build

JAR output: build/libs/

F7 opens the menu.

Baritone must be installed separately for its navigation commands.
This project is a starter framework, not a verified working automation system.
"""
}


def create_project():
    print("Creating Zoom project...")

    for filename, content in FILES.items():
        path = ROOT / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.strip() + "\n", encoding="utf-8")
        print("[OK]", path)

    print("\nProject created:", ROOT.resolve())
    print("Files:", len(FILES))
    print("Next: upload the Zoom folder to GitHub.")


if __name__ == "__main__":
    create_project()
