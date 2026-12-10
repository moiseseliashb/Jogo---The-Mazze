import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from world.regions import RegionRegistry


class RegionRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = RegionRegistry(width=20, height=15)

    def test_register_and_lookup_region(self):
        region = self.registry.register(
            "zone_of_light", {(2, 3), (2, 4)},
            region_type="light", light_unlimited=True,
        )
        self.assertEqual(region.name, "zone_of_light")
        self.assertIs(self.registry.get_at(2, 4), region)
        self.assertIsNone(self.registry.get_at(10, 10))

    def test_rejects_overlapping_regions(self):
        self.registry.register("first", {(1, 1), (1, 2)})
        with self.assertRaises(ValueError):
            self.registry.register("second", {(1, 2), (1, 3)})

    def test_rejects_cells_outside_world(self):
        with self.assertRaises(ValueError):
            self.registry.register("invalid", {(20, 1)})

    def test_unregister_frees_cells(self):
        self.registry.register("temporary", {(4, 4)})
        self.assertTrue(self.registry.unregister("temporary"))
        self.registry.register("replacement", {(4, 4)})
        self.assertEqual(self.registry.get_at(4, 4).name, "replacement")


if __name__ == "__main__":
    unittest.main()
