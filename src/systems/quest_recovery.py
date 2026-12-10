"""Aplica a penalização de morte aos objectos essenciais da missão."""


class QuestItemRecovery:
    QUEST_ITEM_IDS = ("mother_artifact", "light_box")

    def recover_after_death(self, inventory, artifact, light_box, player_position):
        """Remove os itens da missão e devolve os objectos ao mundo."""
        removed = []
        for item_id in self.QUEST_ITEM_IDS:
            if inventory.remove(item_id) is not None:
                removed.append(item_id)

        artifact.reset_after_death(player_position)
        if light_box is not None:
            light_box.reset_after_death()
        return tuple(removed)
