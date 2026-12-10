
package dev.zoom;

import net.fabricmc.api.ClientModInitializer;

public class ZoomClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        System.out.println("[Zoom] Client initialized!");
    }
}
