package dev.zoom.automation;

import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.Entity;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class ChestTimerReader {
    private static final Pattern TIMER = Pattern.compile("(?<!\\d)(\\d{1,2}):(\\d{2})(?!\\d)");
    private ChestTimerReader() {}

    public static int readNear(MinecraftClient client, BlockPos chest, int radius) {
        if (client.world == null) return -1;
        Box area = new Box(chest).expand(radius);
        int best = -1; double bestDistance = Double.MAX_VALUE;
        for (Entity entity : client.world.getEntitiesByClass(Entity.class, area, e -> true)) {
            Text label = entity.getCustomName();
            if (label == null) label = entity.getName();
            int seconds = parse(label.getString());
            if (seconds < 0) continue;
            double d = entity.squaredDistanceTo(chest.getX() + .5, chest.getY() + .5, chest.getZ() + .5);
            if (d < bestDistance) { bestDistance = d; best = seconds; }
        }
        return best;
    }
    public static int parse(String value) {
        if (value == null) return -1;
        Matcher m = TIMER.matcher(value);
        if (!m.find()) return -1;
        try { int mm = Integer.parseInt(m.group(1)), ss = Integer.parseInt(m.group(2)); return ss <= 59 ? mm * 60 + ss : -1; }
        catch (NumberFormatException e) { return -1; }
    }
}
