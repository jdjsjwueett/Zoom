# Zoom — Minecraft 1.21.11 Fabric

Java 21 · Fabric Loader 0.18.4 · Fabric API 0.141.4+1.21.11

## Build
GitHub Actions runs `gradle build --no-daemon`; the JAR is uploaded as the `Zoom-1.21.11` artifact.

## Required navigation mod
Zoom delegates pathfinding to Baritone. Install a Baritone Fabric build explicitly marked for Minecraft 1.21.11 in the same instance. Without Baritone, `#goto` commands cannot navigate.

## Configuration
After first launch, edit `.minecraft/config/zoom.json` while the game is closed. Example:

```json
{
  "activeCity": 0,
  "chestWaitAfterZeroSeconds": 1,
  "waitAfterLootSeconds": 30,
  "homeWaitSeconds": 5,
  "homeCommand": "home",
  "clanHomeCommand": "clan home",
  "autoStore": true,
  "storageChest": "100,64,200",
  "cities": [
    {"name":"Город 1", "chests":["10,64,20","15,64,25"]},
    {"name":"Город 2", "chests":["-30,70,80"]}
  ]
}
```

Chest timer labels must be visible entity custom names in `MM:SS` format and appear close to their configured chest. The timer reader associates each label with the nearest configured chest. The storage chest coordinate is required for automatic depositing.

## Important limitations
- This is a first implementation and has **not yet been verified in a live FunTime session**. Server-specific GUI layouts, timer labels, invisibility mechanics and anti-cheat rules can differ.
- The current implementation does not automatically obtain invisibility; that depends on the server's own mechanics. The configured `/home` wait is only a delay.
- Test in a private/test world first. Stop the automation with F7 → Stop.
