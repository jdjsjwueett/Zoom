package dev.zoom.gui;

import dev.zoom.automation.AutomationController;
import dev.zoom.config.ZoomConfig;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

public final class ZoomScreen extends Screen {
    public ZoomScreen() { super(Text.literal("Zoom")); }
    @Override protected void init() {
        int x = width / 2 - 100, y = height / 2 - 45;
        addDrawableChild(ButtonWidget.builder(Text.literal("Запустить"), b -> { AutomationController.start(); close(); }).dimensions(x, y, 200, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Остановить"), b -> { AutomationController.stop(client); close(); }).dimensions(x, y + 25, 200, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Сохранить настройки"), b -> { ZoomConfig.save(); close(); }).dimensions(x, y + 50, 200, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Закрыть"), b -> close()).dimensions(x, y + 75, 200, 20).build());
    }
    @Override public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        renderBackground(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(textRenderer, "ZOOM  |  " + AutomationController.status(), width / 2, height / 2 - 75, 0xFFFFFF);
        super.render(context, mouseX, mouseY, delta);
    }
}
