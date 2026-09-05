import { Capability, Readiness, expect, pos, test } from "@teakit/test";

test(
  "renders Minecraft and changes its world",
  {
    readiness: [Readiness.World, Readiness.Player],
    capabilities: [
      Capability.WorldBlock,
      Capability.WorldSetBlock,
      Capability.PlayerTeleport,
      Capability.ClientInput,
      Capability.ClientRenderProbes,
      Capability.ClientScreenshot,
    ],
  },
  async ({ world, player, client, artifacts }) => {
    await world.setBlock(pos(0, 279, 0), "minecraft:stone");
    for (const z of [0, 1, 2]) {
      await world.setBlock(pos(0, 280, z), "minecraft:air");
      await world.setBlock(pos(0, 281, z), "minecraft:air");
    }
    await player.teleport({ x: 0.5, y: 280, z: 0.5 });
    const block = pos(0, 280, 2);
    await world.setBlock(block, "minecraft:diamond_block");
    const placed = await world.block(block);
    expect(placed.id).toBe("minecraft:diamond_block");
    await client.lookAt(block);
    await client.waitForFrames(20);
    await artifacts.attachScreenshot(await client.screenshot("minecraft-client"));
  },
);
