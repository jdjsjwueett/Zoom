package dev.zoom.automation;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class ChestTimerReader {
    private static final Pattern TIMER = Pattern.compile("(?<!\\d)(\\d{1,3}):(\\d{2})(?!\\d)");
    private ChestTimerReader() {}
    public static int readNear(MinecraftClient client, BlockPos chest, int radius) {
        if (client == null || client.world == null || chest == null) return -1;
        Box area = new Box(chest).expand(radius, Math.max(3, radius), radius);
        int best = -1; double bestDistance = Double.MAX_VALUE;
        for (Entity entity : client.world.getEntitiesByClass(Entity.class, area, e -> true)) {
            String label = entity.getCustomName() == null ? entity.getName().getString() : entity.getCustomName().getString();
            int seconds = parse(label);
            if (seconds < 0) continue;
            double dx = entity.getX() - chest.getX() - .5, dz = entity.getZ() - chest.getZ() - .5;
            double dy = entity.getY() - chest.getY() - 1.0;
            double distance = dx*dx + dz*dz + dy*dy*.35;
            if (distance < bestDistance) { bestDistance = distance; best = seconds; }
        }
        return best;
    }
    public static int parse(String value) {
        if (value == null) return -1;
        Matcher m = TIMER.matcher(value);
        if (!m.find()) return -1;
        try { int mm = Integer.parseInt(m.group(1)), ss = Integer.parseInt(m.group(2)); return ss <= 59 ? mm*60+ss : -1; }
        catch (NumberFormatException ignored) { return -1; }
    }
}
