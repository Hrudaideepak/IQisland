from puzzles.base_puzzle import BasePuzzle

class LogicPuzzle(BasePuzzle):
    def __init__(self, puzzle_id):
        super().__init__(puzzle_id)
        self.grid_size = 0
        self.solution = []
        self.hints = []

    def load(self, data):
        self.data = data
        self.grid_size = data.get('grid_size', 0)
        self.solution = data.get('solution', [])
        self.hints = data.get('hints', [])

    def get_user_init_state(self):
        # Return an empty grid of the correct size
        return [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]

    def check_solution(self, user_input):
        return user_input == self.solution

    def get_hint(self):
        if self.hints:
            return self.hints.pop(0)
        return "No more hints available."

    def get_reward(self):
        return self.data.get('reward', {'energy': 10})
