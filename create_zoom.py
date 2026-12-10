
from pathlib import Path
import json

ROOT = Path("Zoom")

FILES = {
    "settings.gradle": r"""
pluginManagement {
    repositories {
        maven { url = "https://maven.fabricmc.net/" }
        gradlePluginPortal()
        mavenCentral()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        mavenCentral()
        maven { url = "https://maven.fabricmc.net/" }
    }
}

rootProject.name = "Zoom"
""",

    "gradle.properties": r"""
org.gradle.jvmargs=-Xmx3G
org.gradle.parallel=true
org.gradle.caching=true

minecraft_version=1.21.11
loader_version=0.18.1
fabric_api_version=0.141.7+1.21.11
loom_version=1.14-SNAPSHOT

mod_version=1.0.0
maven_group=dev.zoom
archives_base_name=Zoom
""",

    "build.gradle": r"""
plugins {
    id "net.fabricmc.fabric-loom" version "${loom_version}"
}

version = project.mod_version
group = project.maven_group

base {
    archivesName = project.archives_base_name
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

tasks.withType(JavaCompile).configureEach {
    options.release = 21
}

java {
    sourceCompatibility = JavaVersion.VERSION_21
    targetCompatibility = JavaVersion.VERSION_21
    withSourcesJar()
}
""",

    "src/main/resources/fabric.mod.json": r"""
{
  "schemaVersion": 1,
  "id": "zoom",
  "version": "${version}",
  "name": "Zoom",
  "description": "Zoom client mod",
  "environment": "client",
  "entrypoints": {
    "client": [
      "dev.zoom.ZoomClient"
    ]
  },
  "depends": {
    "fabricloader": ">=0.18.1",
    "minecraft": "1.21.11",
    "java": ">=21",
    "fabric-api": "*"
  }
}
""",

    "src/main/resources/assets/zoom/lang/en_us.json": r"""
{
  "key.zoom.menu": "Open Zoom menu",
  "category.zoom.main": "Zoom"
}
""",

    "src/main/resources/assets/zoom/lang/ru_ru.json": r"""
{
  "key.zoom.menu": "Открыть меню Zoom",
  "category.zoom.main": "Zoom"
}
""",

    "src/main/java/dev/zoom/ZoomClient.java": r"""
package dev.zoom;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

public class ZoomClient implements ClientModInitializer {
    private static KeyMapping openMenu;

    @Override
    public void onInitializeClient() {
        openMenu = KeyBindingHelper.registerKeyBinding(
            new KeyMapping(
                "key.zoom.menu",
                InputConstants.Type.KEYSYM,
                GLFW.GLFW_KEY_F7,
                KeyMapping.Category.MISC
            )
        );

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (openMenu.consumeClick()) {
                if (client.screen == null) {
                    client.setScreen(new ZoomScreen());
                }
            }
        });
    }

    public static void notify(String message) {
        Minecraft client = Minecraft.getInstance();

        if (client.player != null) {
            client.player.displayClientMessage(
                Component.literal("[Zoom] " + message),
                false
            );
        }
    }
}
""",

    "src/main/java/dev/zoom/ZoomScreen.java": r"""
package dev.zoom;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

public class ZoomScreen extends Screen {

    public ZoomScreen() {
        super(Component.literal("Zoom"));
    }

    @Override
    protected void init() {
        int centerX = this.width / 2;
        int centerY = this.height / 2;

        this.addRenderableWidget(
            Button.builder(
                Component.literal("Проверить работу мода"),
                button -> ZoomClient.notify("Мод загружен")
            ).bounds(centerX - 100, centerY - 10, 200, 20).build()
        );

        this.addRenderableWidget(
            Button.builder(
                Component.literal("Закрыть"),
                button -> this.onClose()
            ).bounds(centerX - 100, centerY + 18, 200, 20).build()
        );
    }

    @Override
    public void render(
        GuiGraphics graphics,
        int mouseX,
        int mouseY,
        float delta
    ) {
        this.renderBackground(graphics, mouseX, mouseY, delta);

        graphics.drawCenteredString(
            this.font,
            "ZOOM",
            this.width / 2,
            this.height / 2 - 45,
            0xFFFFFF
        );

        super.render(graphics, mouseX, mouseY, delta);
    }
}
""",

    "README.md": r"""
# Zoom

Minecraft Java 1.21.11
Fabric Loader 0.18.1
Fabric API 0.141.7
Java 21

## Build

Run:

    gradle build

The mod JAR will be in:

    build/libs/

## Menu

Press F7 in-game to open the Zoom menu.

## Important

This is the initial project scaffold.
Automatic chest navigation, looting, death recovery,
auction-screen integration and automatic selling
are not implemented in this starter version.
""",

    ".gitignore": r"""
.gradle/
build/
run/
*.iml
.idea/
.vscode/
.DS_Store
""",

    ".github/workflows/build.yml": r"""
name: Build Zoom

on:
  workflow_dispatch:
  push:
    branches:
      - main
      - master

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
          java-version: "21"

      - name: Set up Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: "8.14.3"

      - name: Build mod
        run: gradle build --no-daemon

      - name: Upload mod JAR
        uses: actions/upload-artifact@v4
        with:
          name: Zoom-mod
          path: build/libs/*.jar
"""
}

def create_project():
    ROOT.mkdir(parents=True, exist_ok=True)

    for relative_name, content in FILES.items():
        file_path = ROOT / relative_name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(
            content.strip() + "\n",
            encoding="utf-8"
        )
        print("[OK]", file_path)

    print()
    print("Проект Zoom создан.")
    print("Всего файлов:", len(FILES))
    print("Папка проекта:", ROOT.resolve())
    print()
    print("Следующий шаг: загрузить содержимое папки Zoom на GitHub.")

if __name__ == "__main__":
    create_project()
