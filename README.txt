Zoom source replacement for Minecraft 1.21.11 Fabric / Java 21

Copy the src directory into the repository root, replacing the existing src directory.

Configuration: .minecraft/config/zoom.json
- cities[].chests: chest coordinates as "x,y,z"
- storageChest: storage chest coordinates as "x,y,z"
- scanRadius: search radius
- timerAssociationRadius: hologram association radius

F7 opens the menu. Start/Stop buttons control the controller.

IMPORTANT: this is an initial implementation, not verified in-game or compiled in this environment.
The server's timer hologram entity type, text visibility range, chest interaction rules,
teleport cooldowns, home/storage permissions, and container layout must be tested on the server.
Baritone must be separately installed and compatible with Minecraft 1.21.11.
The current GUI is intentionally minimal; coordinates are configured in zoom.json.
