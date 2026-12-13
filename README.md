# Zoom — source rewrite

Minecraft Java 1.21.11 / Fabric / Java 21.

## Baritone
Install a separate Baritone Fabric build compatible with Minecraft 1.21.11.
Zoom sends the documented `#goto X Z` and `#stop` chat commands. This is a
command bridge, not a compile-time Baritone API integration.

## Configuration
After first launch, edit `.minecraft/config/zoom.json`.

Example:
```json
{
  "activeCity": 0,
  "homeCommand": "home",
  "clanHomeCommand": "clan home",
  "storageChest": "100,64,200",
  "cities": [
    {
      "name": "Город 1",
      "chests": ["120,64,220", "130,64,230"]
    }
  ]
}
```
Chest coordinates and storage chest are block coordinates.

## Build
Use Java 21 and Gradle:
`gradle build --no-daemon`

Artifact: `build/libs/Zoom-1.1.0.jar`

## Important limitations
This is an initial implementation, not verified in a live server session.
The timer reader currently reads entity custom names in MM:SS near configured
chests. Server holograms may use text-display metadata or another layout and
may require adaptation. The state machine does not know server-specific
invisibility/cooldown mechanics. Verify behavior in a private test world first.
