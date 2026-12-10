import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from systems.inventory import Inventory
from systems.artifact_restoration import ArtifactRestoration


class ArtifactRestorationTests(unittest.TestCase):
    def test_artifact_unlocks_exit_when_deposited(self):
        inventory = Inventory()
        inventory.add("mother_artifact", name="Artefacto-Mãe")
        restoration = ArtifactRestoration()

        self.assertTrue(restoration.deposit_at_center(inventory))
        self.assertTrue(restoration.restored)
        self.assertTrue(restoration.can_enter_exit())
        self.assertFalse(inventory.has("mother_artifact"))

    def test_cannot_unlock_exit_without_artifact(self):
        restoration = ArtifactRestoration()
        self.assertFalse(restoration.deposit_at_center(Inventory()))
        self.assertFalse(restoration.can_enter_exit())

    def test_artifact_can_only_be_deposited_once(self):
        inventory = Inventory()
        inventory.add("mother_artifact")
        restoration = ArtifactRestoration()
        self.assertTrue(restoration.deposit_at_center(inventory))
        self.assertFalse(restoration.deposit_at_center(inventory))


if __name__ == "__main__":
    unittest.main()
