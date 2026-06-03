class SurvivalStats:
    def __init__(self):
        self.hunger = 100.0
        self.energy = 100.0
        self.sanity = 100.0

    def tick(self, delta_time):
        self.hunger = max(0, self.hunger - 0.5 * delta_time)
        self.energy = max(0, self.energy - 0.2 * delta_time)

        # Sanity drops faster if hunger or energy are low
        sanity_decay = 0.1
        if self.hunger < 20: sanity_decay += 0.5
        if self.energy < 20: sanity_decay += 0.5

        self.sanity = max(0, self.sanity - sanity_decay * delta_time)

    def get_stats(self):
        return {
            'hunger': self.hunger,
            'energy': self.energy,
            'sanity': self.sanity
        }
