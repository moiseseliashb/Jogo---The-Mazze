import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from systems.resource import Resource
from systems.death import DeathSystem
from world.checkpoints import CheckpointManager


class FakeVector:
    def __init__(self, x=0, y=0):
        self.x, self.y = x, y

    def update(self, x, y):
        self.x, self.y = x, y


class FakeLight:
    def __init__(self, energy=100):
        self.energy = energy


class FakePlayer:
    def __init__(self):
        self.position = FakeVector(10, 20)
        self.light = FakeLight(80)
        self.energy = Resource(100, 65)


class ResourceTests(unittest.TestCase):
    def test_resources_are_independent_and_clamped(self):
        light = Resource(100, 80)
        energy = Resource(50, 30)
        light.consume(25)
        self.assertEqual(light.value, 55)
        self.assertEqual(energy.value, 30)
        energy.restore(100)
        self.assertEqual(energy.value, 50)

    def test_negative_amount_is_rejected(self):
        with self.assertRaises(ValueError):
            Resource().consume(-1)


class DeathTests(unittest.TestCase):
    def test_death_returns_player_to_saved_checkpoint(self):
        player = FakePlayer()
        checkpoints = CheckpointManager()
        checkpoints.save(player, "start")
        player.position.update(100, 200)
        player.light.energy = 0
        player.energy.value = 5

        death = DeathSystem(respawn_delay=1)
        self.assertFalse(death.update(0.2, player, checkpoints))
        self.assertTrue(death.is_dead)
        self.assertTrue(death.update(0.8, player, checkpoints))
        self.assertFalse(death.is_dead)
        self.assertEqual((player.position.x, player.position.y), (10, 20))
        self.assertEqual(player.light.energy, 80)
        self.assertEqual(player.energy.value, 65)

    def test_death_has_fade_out_and_fade_in_phases(self):
        player = FakePlayer()
        checkpoints = CheckpointManager()
        checkpoints.save(player, "start")
        player.position.update(100, 200)
        player.light.energy = 0

        death = DeathSystem(respawn_delay=1)
        death.update(0.25, player, checkpoints)
        self.assertTrue(death.is_dead)
        self.assertEqual(death.phase, "fade_out")
        self.assertGreater(death.overlay_alpha, 0)
        self.assertLess(death.overlay_alpha, 255)

        death.update(0.25, player, checkpoints)
        self.assertEqual(death.phase, "fade_in")
        self.assertEqual((player.position.x, player.position.y), (10, 20))
        self.assertEqual(death.overlay_alpha, 255)

        death.update(0.5, player, checkpoints)
        self.assertFalse(death.is_dead)
        self.assertEqual(death.overlay_alpha, 0)

    def test_death_trigger_is_not_repeated(self):
        death = DeathSystem()
        self.assertTrue(death.trigger())
        self.assertFalse(death.trigger())


if __name__ == "__main__":
    unittest.main()
