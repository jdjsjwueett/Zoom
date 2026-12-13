package dev.zoom.automation;

import dev.zoom.ZoomClient;
import dev.zoom.baritone.BaritoneBridge;
import dev.zoom.config.ZoomConfig;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.screen.ingame.GenericContainerScreen;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.slot.SlotActionType;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import java.util.Comparator;

public final class AutomationController {
    private enum State { IDLE, PATH_TO_CHEST, WAIT_TIMER, OPEN_CHEST, LOOT_CHEST, WAIT_AFTER_LOOT, HOME, PATH_TO_STORAGE, OPEN_STORAGE, DEPOSIT, RETURN_CITY }
    private static State state = State.IDLE;
    private static BlockPos target;
    private static int ticks;
    private static int waitTicks;
    private static int slotCursor;
    private static boolean announced;
    private AutomationController() {}

    public static void start() { ZoomConfig.data.enabled = true; ZoomConfig.save(); state = State.IDLE; announced = false; }
    public static void stop(MinecraftClient c) { ZoomConfig.data.enabled = false; ZoomConfig.save(); BaritoneBridge.stop(c); state = State.IDLE; target = null; }
    public static String status() { return state.name(); }

    public static void tick(MinecraftClient c) {
        if (!ZoomConfig.data.enabled || c.player == null || c.world == null || c.interactionManager == null) return;
        if (++ticks < 5) return; ticks = 0;
        switch (state) {
            case IDLE -> chooseChest(c);
            case PATH_TO_CHEST -> { if (target == null) { state = State.IDLE; break; } if (c.player.getBlockPos().getSquaredDistance(target) <= 9) { BaritoneBridge.stop(c); state = State.WAIT_TIMER; } }
            case WAIT_TIMER -> {
                if (target == null) { state = State.IDLE; break; }
                int time = ChestTimerReader.readNear(c, target, ZoomConfig.data.timerAssociationRadius);
                if (time == 0) { waitTicks = 4; state = State.OPEN_CHEST; }
                else if (time < 0) { state = State.IDLE; }
            }
            case OPEN_CHEST -> openChest(c, target, true);
            case LOOT_CHEST -> loot(c, false);
            case WAIT_AFTER_LOOT -> { if (--waitTicks <= 0) state = State.HOME; }
            case HOME -> { sendCommand(c, ZoomConfig.data.homeCommand); state = ZoomConfig.data.storageChest.isBlank() ? State.RETURN_CITY : State.PATH_TO_STORAGE; }
            case PATH_TO_STORAGE -> { BlockPos p = ZoomConfig.storagePosition(); if (p == null) { state = State.RETURN_CITY; break; } if (c.player.getBlockPos().getSquaredDistance(p) <= 9) { BaritoneBridge.stop(c); state = State.OPEN_STORAGE; } else if (waitTicks-- <= 0) { BaritoneBridge.goTo(c, p); waitTicks = 40; } }
            case OPEN_STORAGE -> openChest(c, ZoomConfig.storagePosition(), false);
            case DEPOSIT -> loot(c, true);
            case RETURN_CITY -> { sendCommand(c, ZoomConfig.data.clanHomeCommand); target = null; state = State.IDLE; }
        }
    }

    private static void chooseChest(MinecraftClient c) {
        var candidates = ZoomConfig.chestPositions().stream()
            .filter(p -> p.getSquaredDistance(c.player.getBlockPos()) <= ZoomConfig.data.scanRadius * ZoomConfig.data.scanRadius)
            .map(p -> new Candidate(p, ChestTimerReader.readNear(c, p, ZoomConfig.data.timerAssociationRadius)))
            .filter(x -> x.seconds >= 0)
            .min(Comparator.comparingInt(x -> x.seconds));
        if (candidates.isEmpty()) return;
        target = candidates.get().pos;
        if (!BaritoneBridge.available(c)) return;
        BaritoneBridge.goTo(c, target); state = State.PATH_TO_CHEST;
    }
    private record Candidate(BlockPos pos, int seconds) {}

    private static void openChest(MinecraftClient c, BlockPos p, boolean lootChest) {
        if (p == null) { state = State.IDLE; return; }
        if (c.currentScreen instanceof GenericContainerScreen) { slotCursor = 0; state = lootChest ? State.LOOT_CHEST : State.DEPOSIT; return; }
        Vec3d hitPos = Vec3d.ofCenter(p);
        BlockHitResult hit = new BlockHitResult(hitPos, Direction.UP, p, false);
        c.interactionManager.interactBlock(c.player, Hand.MAIN_HAND, hit);
        waitTicks++;
        if (waitTicks > 20) { waitTicks = 0; state = lootChest ? State.IDLE : State.RETURN_CITY; }
    }

    private static void loot(MinecraftClient c, boolean deposit) {
        if (!(c.currentScreen instanceof GenericContainerScreen)) {
            state = deposit ? State.RETURN_CITY : State.WAIT_AFTER_LOOT;
            waitTicks = ZoomConfig.data.waitAfterLootSeconds * 4;
            return;
        }
        var handler = c.player.currentScreenHandler;
        int containerSlots = handler.slots.size() - 36;
        int start = deposit ? containerSlots : 0;
        int end = deposit ? handler.slots.size() : containerSlots;
        while (slotCursor < end - start) {
            int slot = start + slotCursor++;
            ItemStack stack = handler.getSlot(slot).getStack();
            if (!stack.isEmpty()) {
                c.interactionManager.clickSlot(handler.syncId, slot, 0, SlotActionType.QUICK_MOVE, c.player);
                return;
            }
        }
        c.player.closeHandledScreen();
        if (deposit) state = State.RETURN_CITY;
        else { waitTicks = ZoomConfig.data.waitAfterLootSeconds * 4; state = State.WAIT_AFTER_LOOT; }
        slotCursor = 0;
    }
    private static void sendCommand(MinecraftClient c, String command) {
        if (command != null && !command.isBlank()) c.getNetworkHandler().sendChatCommand(command.startsWith("/") ? command.substring(1) : command);
    }
}
