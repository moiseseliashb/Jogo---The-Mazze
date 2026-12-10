"""Morte com transição gradual e regresso ao último checkpoint."""


class DeathSystem:
    def __init__(self, respawn_delay=1.25):
        if respawn_delay <= 0:
            raise ValueError("A duração da transição tem de ser positiva.")
        self.respawn_delay = float(respawn_delay)
        self.fade_out_duration = self.respawn_delay * 0.5
        self.fade_in_duration = self.respawn_delay - self.fade_out_duration
        self.phase_elapsed = 0.0
        self.phase = None
        self.is_dead = False
        self._restored = False
        self.overlay_alpha = 0

    def trigger(self):
        if self.is_dead:
            return False
        self.is_dead = True
        self.phase = "fade_out"
        self.phase_elapsed = 0.0
        self._restored = False
        self.overlay_alpha = 0
        return True

    def update(self, dt, player, checkpoint_manager):
        if not self.is_dead and player.light.energy <= 0:
            self.trigger()

        if not self.is_dead:
            return False

        remaining_dt = max(0.0, float(dt))
        restored_now = False

        # Consumir o delta-time em ambas as fases permite que a transição
        # continue fluida mesmo quando um frame atravessa o ponto de renascimento.
        while remaining_dt > 0 and self.is_dead:
            if self.phase == "fade_out":
                phase_left = self.fade_out_duration - self.phase_elapsed
                step = min(remaining_dt, phase_left)
                self.phase_elapsed += step
                remaining_dt -= step
                progress = min(1.0, self.phase_elapsed / self.fade_out_duration)
                self.overlay_alpha = int(255 * progress)

                if self.phase_elapsed >= self.fade_out_duration:
                    restored_now = checkpoint_manager.restore(player)
                    self._restored = restored_now
                    self.phase = "fade_in"
                    self.phase_elapsed = 0.0

            elif self.phase == "fade_in":
                phase_left = self.fade_in_duration - self.phase_elapsed
                step = min(remaining_dt, phase_left)
                self.phase_elapsed += step
                remaining_dt -= step
                progress = min(1.0, self.phase_elapsed / self.fade_in_duration)
                self.overlay_alpha = int(255 * (1.0 - progress))

                if self.phase_elapsed >= self.fade_in_duration:
                    self.overlay_alpha = 0
                    self.phase = None
                    self.is_dead = False

            else:
                break

        return restored_now

    @property
    def message(self):
        return "A luz apagou..." if self.is_dead and self.phase == "fade_out" else None
