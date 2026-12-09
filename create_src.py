
from pathlib import Path

ROOT = Path("src/client/java/dev/zoom")

FILES = {
    "ZoomClient.java": r'''
package dev.zoom;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

public class ZoomClient implements ClientModInitializer {
    public static KeyBinding MENU_KEY;

    @Override
    public void onInitializeClient() {
        MENU_KEY = KeyBindingHelper.registerKeyBinding(
            new KeyBinding(
                "key.zoom.menu",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_RIGHT_SHIFT,
                KeyBinding.Category.MISC
            )
        );

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (MENU_KEY.wasPressed()) {
                if (client.currentScreen == null) {
                    client.setScreen(new ZoomMenu());
                }
            }
        });
    }
}
''',

    "ZoomMenu.java": r'''
package dev.zoom;

import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

public class ZoomMenu extends Screen {
    public ZoomMenu() {
        super(Text.literal("ZOOM CLIENT"));
    }

    @Override
    protected void init() {
        int center = width / 2;

        addDrawableChild(ButtonWidget.builder(
            Text.literal("Fullbright: " + (ZoomSettings.fullbright ? "ON" : "OFF")),
            button -> {
                ZoomSettings.fullbright = !ZoomSettings.fullbright;
                button.setMessage(Text.literal(
                    "Fullbright: " + (ZoomSettings.fullbright ? "ON" : "OFF")
                ));
            }
        ).dimensions(center - 100, 90, 200, 20).build());

        addDrawableChild(ButtonWidget.builder(
            Text.literal("FPS Optimization: " + (ZoomSettings.optimization ? "ON" : "OFF")),
            button -> {
                ZoomSettings.optimization = !ZoomSettings.optimization;
                button.setMessage(Text.literal(
                    "FPS Optimization: " + (ZoomSettings.optimization ? "ON" : "OFF")
                ));
            }
        ).dimensions(center - 100, 120, 200, 20).build());

        addDrawableChild(ButtonWidget.builder(
            Text.literal("Close"),
            button -> close()
        ).dimensions(center - 100, 160, 200, 20).build());
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        renderBackground(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(
            textRenderer, "ZOOM CLIENT", width / 2, 45, 0xFF55AAFF
        );
        super.render(context, mouseX, mouseY, delta);
    }
}
''',

    "ZoomSettings.java": r'''
package dev.zoom;

public class ZoomSettings {
    public static boolean fullbright = false;
    public static boolean optimization = false;
}
''',

    "ZoomModule.java": r'''
package dev.zoom;

public abstract class ZoomModule {
    private final String name;
    private boolean enabled;

    protected ZoomModule(String name) {
        this.name = name;
    }

    public String getName() {
        return name;
    }

    public boolean isEnabled() {
        return enabled;
    }

    public void toggle() {
        enabled = !enabled;
        if (enabled) onEnable();
        else onDisable();
    }

    protected void onEnable() {}
    protected void onDisable() {}
}
''',

    "ZoomKeybinds.java": r'''
package dev.zoom;

public class ZoomKeybinds {
    public static void initialize() {
        // Key bindings are registered in ZoomClient.
    }
}
''',

    "ZoomConfig.java": r'''
package dev.zoom;

public class ZoomConfig {
    public static final String CONFIG_NAME = "zoom.json";
}
''',

    "modules/Module.java": r'''
package dev.zoom.modules;

public abstract class Module {
    private final String name;
    private boolean enabled;

    public Module(String name) {
        this.name = name;
    }

    public String getName() {
        return name;
    }

    public boolean isEnabled() {
        return enabled;
    }

    public void setEnabled(boolean enabled) {
        this.enabled = enabled;
    }
}
''',

    "modules/ModuleManager.java": r'''
package dev.zoom.modules;

import java.util.ArrayList;
import java.util.List;

public class ModuleManager {
    private static final List<Module> MODULES = new ArrayList<>();

    public static void register(Module module) {
        MODULES.add(module);
    }

    public static List<Module> getModules() {
        return List.copyOf(MODULES);
    }
}
''',

    "modules/render/Fullbright.java": r'''
package dev.zoom.modules.render;

import dev.zoom.modules.Module;

public class Fullbright extends Module {
    public Fullbright() {
        super("Fullbright");
    }
}
''',

    "modules/render/ESP.java": r'''
package dev.zoom.modules.render;

import dev.zoom.modules.Module;

public class ESP extends Module {
    public ESP() {
        super("ESP");
    }
}
''',

    "modules/render/ZoomFeature.java": r'''
package dev.zoom.modules.render;

import dev.zoom.modules.Module;

public class ZoomFeature extends Module {
    public ZoomFeature() {
        super("Zoom");
    }
}
'''
}

for filename, content in FILES.items():
    path = ROOT / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print("Created:", path)

print("\nZOOM SRC CREATED!")
