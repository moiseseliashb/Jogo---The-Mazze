import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from systems.inventory import Inventory
from systems.quest_recovery import QuestItemRecovery


class FakeArtifact:
    def __init__(self):
        self.reset_position = None

    def reset_after_death(self, player_position):
        self.reset_position = player_position


class FakeLightBox:
    def __init__(self):
        self.reset = False

    def reset_after_death(self):
        self.reset = True


class QuestRecoveryTests(unittest.TestCase):
    def test_death_removes_both_quest_items_and_returns_world_objects(self):
        inventory = Inventory()
        inventory.add("light_box")
        inventory.add("mother_artifact")
        inventory.add("ordinary_item")
        artifact = FakeArtifact()
        light_box = FakeLightBox()
        position = (120, 240)

        removed = QuestItemRecovery().recover_after_death(
            inventory, artifact, light_box, position
        )

        self.assertEqual(set(removed), {"light_box", "mother_artifact"})
        self.assertFalse(inventory.has("light_box"))
        self.assertFalse(inventory.has("mother_artifact"))
        self.assertTrue(inventory.has("ordinary_item"))
        self.assertEqual(artifact.reset_position, position)
        self.assertTrue(light_box.reset)

    def test_missing_light_box_is_supported(self):
        inventory = Inventory()
        inventory.add("mother_artifact")
        artifact = FakeArtifact()
        removed = QuestItemRecovery().recover_after_death(
            inventory, artifact, None, (0, 0)
        )
        self.assertEqual(removed, ("mother_artifact",))


if __name__ == "__main__":
    unittest.main()
