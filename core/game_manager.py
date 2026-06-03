from core.survival_stats import SurvivalStats
from kivy.clock import Clock

class GameManager:
    def __init__(self, event_bus):
        self.event_bus = event_bus
        self.stats = SurvivalStats()
        self.is_paused = False

        # Start game loop
        Clock.schedule_interval(self.tick, 1.0)

    def tick(self, dt):
        if not self.is_paused:
            self.stats.tick(dt)
            self.event_bus.dispatch("STATS_UPDATED", self.stats.get_stats())

            if self.stats.hunger <= 0 or self.stats.energy <= 0 or self.stats.sanity <= 0:
                self.event_bus.dispatch("GAME_OVER")

    def pause(self):
        self.is_paused = True

    def resume(self):
        self.is_paused = False
