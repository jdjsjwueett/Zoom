package dev.zoom.baritone;

import net.minecraft.client.MinecraftClient;
import net.minecraft.util.math.BlockPos;

public final class BaritoneBridge {
    private BaritoneBridge() {}
    public static boolean available(MinecraftClient c) { return c.player != null && c.getNetworkHandler() != null; }
    public static void goTo(MinecraftClient c, BlockPos p) {
        if (available(c)) c.getNetworkHandler().sendChatMessage("#goto " + p.getX() + " " + p.getZ());
    }
    public static void stop(MinecraftClient c) {
        if (available(c)) c.getNetworkHandler().sendChatMessage("#stop");
    }
}
