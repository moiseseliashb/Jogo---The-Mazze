import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from systems.inventory import Inventory
from world.checkpoints import CheckpointManager
from systems.interactions import InteractionSystem


class Vec:
    def __init__(self, x, y):
        self.x, self.y = x, y
    def update(self, x, y):
        self.x, self.y = x, y
    def distance_to(self, other):
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


class PlayerStub:
    def __init__(self):
        self.position = Vec(10, 20)
        self.light = type("LightStub", (), {"energy": 75.0})()


class Target:
    position = Vec(12, 20)
    interaction_radius = 5
    interaction_prompt = "Recolher [E]"
    def interact(self, player, inventory):
        return inventory.add("light_box", name="Caixa da Luz")


class PlayerSystemsTests(unittest.TestCase):
    def test_inventory_add_remove_and_capacity(self):
        inventory = Inventory(capacity=1)
        self.assertTrue(inventory.add("light_box"))
        self.assertFalse(inventory.add("light_box"))
        self.assertFalse(inventory.add("mother_artifact"))
        self.assertIsNotNone(inventory.remove("light_box"))
        self.assertFalse(inventory.has("light_box"))

    def test_checkpoint_restores_position_and_light(self):
        player = PlayerStub()
        checkpoints = CheckpointManager()
        checkpoints.save(player, "start")
        player.position.update(90, 100)
        player.light.energy = 2
        self.assertTrue(checkpoints.restore(player))
        self.assertEqual((player.position.x, player.position.y), (10, 20))
        self.assertEqual(player.light.energy, 75)

    def test_interaction_selects_nearest_and_invokes_target(self):
        player = PlayerStub()
        target = Target()
        system = InteractionSystem()
        self.assertIs(system.find_target(player.position, [target]), target)
        self.assertEqual(system.prompt, "Recolher [E]")
        inventory = Inventory()
        self.assertTrue(system.interact(player, inventory))
        self.assertTrue(inventory.has("light_box"))

    def test_interaction_has_no_target_out_of_range(self):
        player = PlayerStub()
        target = Target()
        target.position = Vec(100, 100)
        system = InteractionSystem()
        self.assertIsNone(system.find_target(player.position, [target]))
        self.assertIsNone(system.prompt)


if __name__ == "__main__":
    unittest.main()
