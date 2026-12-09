
from pathlib import Path

ROOT = Path("GPTBYSTIT")

files = {
    "settings.gradle": """
pluginManagement {
    repositories {
        maven { url = 'https://maven.fabricmc.net/' }
        gradlePluginPortal()
        mavenCentral()
    }
}
rootProject.name = 'GPTBYSTIT'
""",

    "gradle.properties": """
org.gradle.jvmargs=-Xmx2G
org.gradle.parallel=true

minecraft_version=1.21.11
loader_version=0.19.5
fabric_api_version=0.141.1+1.21.11

mod_version=1.0.0
maven_group=gptbystit
archives_base_name=GPTBYSTIT
""",

    "build.gradle": """
plugins {
    id 'net.fabricmc.fabric-loom-remap' version '1.18-SNAPSHOT'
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
    mappings loom.officialMojangMappings()
    modImplementation "net.fabricmc:fabric-loader:${project.loader_version}"
    modImplementation "net.fabricmc.fabric-api:fabric-api:${project.fabric_api_version}"
}

processResources {
    inputs.property "version", project.version
    filesMatching("fabric.mod.json") {
        expand "version": project.version
    }
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
    withSourcesJar()
}
""",

    "src/main/resources/fabric.mod.json": """
{
  "schemaVersion": 1,
  "id": "gptbystit",
  "version": "${version}",
  "name": "GPTBYSTIT",
  "description": "AutoWarden client mod",
  "environment": "client",
  "entrypoints": {
    "client": [
      "gptbystit.GPTBYSTIT"
    ]
  },
  "depends": {
    "fabricloader": ">=0.19.5",
    "minecraft": "1.21.11",
    "java": ">=21",
    "fabric-api": "*"
  }
}
""",

    "src/main/java/gptbystit/GPTBYSTIT.java": """
package gptbystit;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

public class GPTBYSTIT implements ClientModInitializer {

    public static KeyBinding OPEN_MENU;

    @Override
    public void onInitializeClient() {

        AutoWardenConfig.load();

        OPEN_MENU = KeyBindingHelper.registerKeyBinding(
            new KeyBinding(
                "key.gptbystit.open_menu",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_F7,
                "category.gptbystit"
            )
        );

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (OPEN_MENU.wasPressed()) {
                if (client.currentScreen == null) {
                    client.setScreen(new AutoWardenScreen());
                }
            }
        });

        System.out.println("[GPTBYSTIT] Loaded!");
    }
}
""",

    "src/main/java/gptbystit/AutoWardenConfig.java": """
package gptbystit;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.minecraft.client.MinecraftClient;

import java.nio.file.Files;
import java.nio.file.Path;

public class AutoWardenConfig {

    private static final Gson GSON =
        new GsonBuilder().setPrettyPrinting().create();

    public static String homeCommand = "/home";
    public static String spawnCommand = "/spawn";

    public static boolean buyInvisibility = false;
    public static boolean enabled = false;

    public static int cheaperBy = 1;

    private static Path getPath() {
        return MinecraftClient.getInstance()
            .runDirectory.toPath()
            .resolve("config/GPTBYSTIT.json");
    }

    public static void save() {
        try {
            Path path = getPath();
            Files.createDirectories(path.getParent());

            Files.writeString(
                path,
                GSON.toJson(new Data())
            );
        } catch (Exception e) {
            System.err.println("[GPTBYSTIT] Save error: " + e);
        }
    }

    public static void load() {
        try {
            Path path = getPath();

            if (!Files.exists(path)) {
                save();
                return;
            }

            Data data = GSON.fromJson(
                Files.readString(path), Data.class
            );

            if (data != null) {
                homeCommand = data.homeCommand;
                spawnCommand = data.spawnCommand;
                buyInvisibility = data.buyInvisibility;
                enabled = data.enabled;
                cheaperBy = data.cheaperBy;
            }
        } catch (Exception e) {
            System.err.println("[GPTBYSTIT] Load error: " + e);
        }
    }

    private static class Data {
        String homeCommand = AutoWardenConfig.homeCommand;
        String spawnCommand = AutoWardenConfig.spawnCommand;
        boolean buyInvisibility = AutoWardenConfig.buyInvisibility;
        boolean enabled = AutoWardenConfig.enabled;
        int cheaperBy = AutoWardenConfig.cheaperBy;
    }
}
""",

    "src/main/java/gptbystit/AutoWardenScreen.java": """
package gptbystit;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

public class AutoWardenScreen extends Screen {

    public AutoWardenScreen() {
        super(Text.literal("GPTBYSTIT - AutoWarden"));
    }

    @Override
    protected void init() {

        int center = width / 2;
        int top = height / 2 - 95;

        addDrawableChild(ButtonWidget.builder(
            Text.literal("Покупка инвизки: " +
                (AutoWardenConfig.buyInvisibility ? "ON" : "OFF")),
            button -> {
                AutoWardenConfig.buyInvisibility =
                    !AutoWardenConfig.buyInvisibility;
                AutoWardenConfig.save();
                button.setMessage(Text.literal(
                    "Покупка инвизки: " +
                    (AutoWardenConfig.buyInvisibility ? "ON" : "OFF")
                ));
            }
        ).dimensions(center - 100, top, 200, 20).build());

        addDrawableChild(ButtonWidget.builder(
            Text.literal("Команда дома: " +
                AutoWardenConfig.homeCommand),
            button -> {
                AutoWardenConfig.homeCommand =
                    AutoWardenConfig.homeCommand.equals("/home")
                    ? "/home warden" : "/home";
                AutoWardenConfig.save();
                button.setMessage(Text.literal(
                    "Команда дома: " + AutoWardenConfig.homeCommand
                ));
            }
        ).dimensions(center - 100, top + 27, 200, 20).build());

        addDrawableChild(ButtonWidget.builder(
            Text.literal("Команда спавна: " +
                AutoWardenConfig.spawnCommand),
            button -> {
                AutoWardenConfig.spawnCommand =
                    AutoWardenConfig.spawnCommand.equals("/spawn")
                    ? "/hub" : "/spawn";
                AutoWardenConfig.save();
                button.setMessage(Text.literal(
                    "Команда спавна: " + AutoWardenConfig.spawnCommand
                ));
            }
        ).dimensions(center - 100, top + 54, 200, 20).build());

        addDrawableChild(ButtonWidget.builder(
            Text.literal("Разница цены: " +
                AutoWardenConfig.cheaperBy),
            button -> {
                AutoWardenConfig.cheaperBy++;
                if (AutoWardenConfig.cheaperBy > 10) {
                    AutoWardenConfig.cheaperBy = 1;
                }
                AutoWardenConfig.save();
                button.setMessage(Text.literal(
                    "Разница цены: " + AutoWardenConfig.cheaperBy
                ));
            }
        ).dimensions(center - 100, top + 81, 200, 20).build());

        addDrawableChild(ButtonWidget.builder(
            Text.literal("ЗАКРЫТЬ"),
            button -> close()
        ).dimensions(center - 100, top + 112, 200, 20).build());
    }

    @Override
    public void render(DrawContext context,
                       int mouseX, int mouseY, float delta) {

        renderBackground(context, mouseX, mouseY, delta);

        context.drawCenteredTextWithShadow(
            textRenderer,
            "GPTBYSTIT",
            width / 2,
            height / 2 - 120,
            0x55AAFF
        );

        context.drawCenteredTextWithShadow(
            textRenderer,
            "AUTO WARDEN",
            width / 2,
            height / 2 - 108,
            0xFFFFFF
        );

        super.render(context, mouseX, mouseY, delta);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
""",

    "src/main/resources/assets/gptbystit/lang/en_us.json": """
{
  "key.gptbystit.open_menu": "Open AutoWarden Menu",
  "category.gptbystit": "GPTBYSTIT"
}
""",

    ".github/workflows/build.yml": """
name: Build GPTBYSTIT

on:
  workflow_dispatch:
  push:
    branches:
      - main

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Install Java 21
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '21'

      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v4

      - name: Build mod
        run: gradle build

      - name: Upload GPTBYSTIT
        uses: actions/upload-artifact@v4
        with:
          name: GPTBYSTIT
          path: build/libs/*.jar
          if-no-files-found: error
"""
}

for name, content in files.items():
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print("Создан:", path)

print("\nGPTBYSTIT: файлы созданы!")
print("Папка проекта:", ROOT.resolve())
print("Следующий шаг: загрузить содержимое GPTBYSTIT на GitHub.")
