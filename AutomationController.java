package dev.zoom.automation;
import dev.zoom.baritone.BaritoneBridge;
import dev.zoom.config.ZoomConfig;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.screen.ingame.GenericContainerScreen;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.slot.SlotActionType;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import java.util.Comparator;

public final class AutomationController {
    private enum State { IDLE, PATH_TO_CHEST, WAIT_TIMER, OPEN_CHEST, LOOT_CHEST, WAIT_AFTER_LOOT, HOME, PATH_TO_STORAGE, OPEN_STORAGE, DEPOSIT, RETURN_CITY, PAUSED }
    private static State state = State.IDLE;
    private static BlockPos target;
    private static int tickCounter, actionTicks, slotCursor, routeCooldown;
    private static boolean waitingForScreen;
    private static String note = "Ожидание";
    private AutomationController() {}

    public static void start() {
        ZoomConfig.data.enabled = true; ZoomConfig.save();
        state = State.IDLE; target = null; actionTicks = slotCursor = 0;
        waitingForScreen = false; note = "Автоматизация включена";
    }
    public static void stop(MinecraftClient c) {
        ZoomConfig.data.enabled = false; ZoomConfig.save(); BaritoneBridge.stop(c);
        state = State.IDLE; target = null; waitingForScreen = false; note = "Остановлено";
    }
    public static String status() { return state.name() + " — " + note; }

    public static void tick(MinecraftClient c) {
        if (!ZoomConfig.data.enabled || c == null || c.player == null || c.world == null || c.interactionManager == null) return;
        if (++tickCounter < 5) return;
        tickCounter = 0;
        if (actionTicks > 0) actionTicks--;
        if (routeCooldown > 0) routeCooldown--;

        if (ZoomConfig.data.pauseWithoutInvisibility && !c.player.hasStatusEffect(StatusEffects.INVISIBILITY)) {
            if (state != State.IDLE && state != State.PAUSED) { BaritoneBridge.stop(c); state = State.PAUSED; note = "Ожидание эффекта невидимости"; }
            return;
        } else if (state == State.PAUSED) { state = State.IDLE; note = "Невидимость обнаружена"; }

        switch (state) {
            case IDLE -> chooseChest(c);
            case PATH_TO_CHEST -> {
                if (target == null) { state = State.IDLE; break; }
                if (c.player.getBlockPos().getSquaredDistance(target) <= 9) {
                    BaritoneBridge.stop(c); state = State.WAIT_TIMER; note = "У сундука, проверяю таймер";
                } else if (actionTicks == 0) {
                    if (BaritoneBridge.goTo(c, target)) actionTicks = 40;
                    else { state = State.IDLE; note = "Нет подключения для навигации"; }
                }
            }
            case WAIT_TIMER -> {
                if (target == null) { state = State.IDLE; break; }
                int sec = ChestTimerReader.readNear(c, target, ZoomConfig.data.timerAssociationRadius);
                if (sec == 0) { state = State.OPEN_CHEST; actionTicks = 0; note = "Таймер закончился"; }
                else note = sec < 0 ? "Голограмма таймера не найдена" : "До открытия: " + String.format("%02d:%02d", sec/60, sec%60);
            }
            case OPEN_CHEST -> openChest(c, target, true);
            case LOOT_CHEST -> loot(c, false);
            case WAIT_AFTER_LOOT -> { if (actionTicks == 0) state = State.HOME; }
            case HOME -> {
                sendCommand(c, ZoomConfig.data.homeCommand);
                state = ZoomConfig.data.storageChest.isBlank() ? State.RETURN_CITY : State.PATH_TO_STORAGE;
                actionTicks = ZoomConfig.data.teleportWaitSeconds * 4;
                note = "Команда /home отправлена";
            }
            case PATH_TO_STORAGE -> {
                if (actionTicks > 0) break;
                BlockPos storage = ZoomConfig.storagePosition();
                if (storage == null) { state = State.RETURN_CITY; break; }
                if (c.player.getBlockPos().getSquaredDistance(storage) <= 9) {
                    BaritoneBridge.stop(c); state = State.OPEN_STORAGE; actionTicks = 0;
                } else if (routeCooldown == 0) { BaritoneBridge.goTo(c, storage); routeCooldown = 40; }
            }
            case OPEN_STORAGE -> openChest(c, ZoomConfig.storagePosition(), false);
            case DEPOSIT -> loot(c, true);
            case RETURN_CITY -> {
                if (actionTicks > 0) break;
                sendCommand(c, ZoomConfig.data.clanHomeCommand);
                target = null; state = State.IDLE; actionTicks = ZoomConfig.data.teleportWaitSeconds * 4;
                note = "Команда /clan home отправлена";
            }
            case PAUSED -> { }
        }
    }

    private static void chooseChest(MinecraftClient c) {
        var candidate = ZoomConfig.chestPositions().stream()
            .filter(p -> p.getSquaredDistance(c.player.getBlockPos()) <= (double)ZoomConfig.data.scanRadius*ZoomConfig.data.scanRadius)
            .map(p -> new Candidate(p, ChestTimerReader.readNear(c, p, ZoomConfig.data.timerAssociationRadius)))
            .filter(v -> v.seconds >= 0).min(Comparator.comparingInt(v -> v.seconds));
        if (candidate.isEmpty()) { note = "Нет сундука с распознанным таймером в настройках города"; return; }
        target = candidate.get().pos;
        if (BaritoneBridge.goTo(c, target)) { state = State.PATH_TO_CHEST; actionTicks = 40; note = "Иду к сундуку " + target.toShortString(); }
        else note = "Baritone/подключение недоступно";
    }
    private record Candidate(BlockPos pos, int seconds) {}

    private static void openChest(MinecraftClient c, BlockPos pos, boolean lootChest) {
        if (pos == null) { state = lootChest ? State.IDLE : State.RETURN_CITY; note = "Не задана позиция сундука"; return; }
        if (c.currentScreen instanceof GenericContainerScreen) {
            slotCursor = 0; waitingForScreen = false;
            state = lootChest ? State.LOOT_CHEST : State.DEPOSIT; return;
        }
        if (waitingForScreen) {
            if (++actionTicks > 20) { waitingForScreen = false; actionTicks = 0; state = lootChest ? State.IDLE : State.RETURN_CITY; note = "Сервер не открыл сундук"; }
            return;
        }
        BlockHitResult hit = new BlockHitResult(Vec3d.ofCenter(pos), Direction.UP, pos, false);
        c.interactionManager.interactBlock(c.player, Hand.MAIN_HAND, hit);
        waitingForScreen = true; actionTicks = 0;
    }

    private static void loot(MinecraftClient c, boolean deposit) {
        if (!(c.currentScreen instanceof GenericContainerScreen)) {
            state = deposit ? State.RETURN_CITY : State.WAIT_AFTER_LOOT;
            actionTicks = deposit ? ZoomConfig.data.teleportWaitSeconds*4 : ZoomConfig.data.waitAfterLootSeconds*4;
            return;
        }
        var handler = c.player.currentScreenHandler;
        int containerSlots = Math.max(0, handler.slots.size()-36);
        int start = deposit ? containerSlots : 0, end = deposit ? handler.slots.size() : containerSlots;
        while (slotCursor < end-start) {
            int slot = start + slotCursor++;
            ItemStack stack = handler.getSlot(slot).getStack();
            if (!stack.isEmpty()) {
                c.interactionManager.clickSlot(handler.syncId, slot, 0, SlotActionType.QUICK_MOVE, c.player);
                return;
            }
        }
        c.player.closeHandledScreen(); slotCursor = 0;
        if (deposit) { state = State.RETURN_CITY; actionTicks = ZoomConfig.data.teleportWaitSeconds*4; note = "Склад обработан"; }
        else { state = State.WAIT_AFTER_LOOT; actionTicks = ZoomConfig.data.waitAfterLootSeconds*4; note = "Предметы перемещены в инвентарь"; }
    }
    private static void sendCommand(MinecraftClient c, String command) {
        if (command == null || command.isBlank() || c.getNetworkHandler() == null) return;
        c.getNetworkHandler().sendChatCommand(command.startsWith("/") ? command.substring(1) : command);
    }
}
