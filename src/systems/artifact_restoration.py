"""Estado de deposição do Artefacto-Mãe e desbloqueio da porta final.

A estrutura em espiral e a porta no extremo direito são criadas pelo layout
do mundo; este sistema controla apenas a deposição e o desbloqueio.
"""


class ArtifactRestoration:
    ARTIFACT_ID = "mother_artifact"

    def __init__(self):
        self.restored = False
        self.exit_unlocked = False

    def deposit_at_center(self, inventory):
        """Deposita o Artefacto-Mãe; só pode acontecer uma vez."""
        if self.restored or not inventory.has(self.ARTIFACT_ID):
            return False
        inventory.remove(self.ARTIFACT_ID)
        self.restored = True
        self.exit_unlocked = True
        return True

    def can_enter_exit(self):
        return self.exit_unlocked
