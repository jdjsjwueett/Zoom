package dev.zoom.baritone;
import net.minecraft.client.MinecraftClient;
import net.minecraft.util.math.BlockPos;

public final class BaritoneBridge {
    private static boolean commandSent;
    private BaritoneBridge() {}
    public static boolean available(MinecraftClient c) { return c != null && c.player != null && c.getNetworkHandler() != null; }
    public static boolean goTo(MinecraftClient c, BlockPos p) {
        if (!available(c) || p == null) return false;
        c.getNetworkHandler().sendChatMessage("#goto " + p.getX() + " " + p.getY() + " " + p.getZ());
        commandSent = true; return true;
    }
    public static void stop(MinecraftClient c) {
        if (available(c) && commandSent) c.getNetworkHandler().sendChatMessage("#stop");
        commandSent = false;
    }
}
