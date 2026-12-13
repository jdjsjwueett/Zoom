# Zoom — Minecraft 1.21.11 Fabric

Requires Java 21, Fabric Loader, Fabric API, and a compatible Baritone Fabric build.

Build with `gradle build --no-daemon`; output is `build/libs/Zoom-1.1.0.jar`.

On first launch, edit `.minecraft/config/zoom.json`. Add each chest as an `x,y,z`
coordinate string in `cities[activeCity].chests`. `storageChest` is optional.
Set `homeCommand` and `clanHomeCommand` without the leading slash.

Example:
```json
{
  "enabled": false,
  "scanRadius": 64,
  "timerAssociationRadius": 5,
  "waitAfterLootSeconds": 30,
  "teleportWaitSeconds": 8,
  "pauseWithoutInvisibility": false,
  "homeCommand": "home",
  "clanHomeCommand": "clan home",
  "storageChest": "",
  "activeCity": 0,
  "cities": [{"name": "Город 1", "chests": ["120,64,220", "130,64,230"]}]
}
```

The timer parser supports text containing MM:SS, including `03:11` from the supplied
screenshot. It associates the nearest matching entity name with a configured chest.
This source does not discover the server's full chest network automatically.

Baritone navigation uses `#goto x y z` and `#stop` chat commands. The server's
teleport cooldown and PvP rules are not exposed by vanilla client state. The
configured teleport wait is only a delay, not confirmation of successful teleport.
The invisibility option checks the local potion/status effect only. Live server
behavior remains unverified and needs testing.
