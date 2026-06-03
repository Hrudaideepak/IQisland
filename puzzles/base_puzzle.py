from abc import ABC, abstractmethod

class BasePuzzle(ABC):
    def __init__(self, puzzle_id):
        self.puzzle_id = puzzle_id
        self.data = None

    @abstractmethod
    def load(self, data):
        """Load puzzle data (e.g. from JSON)"""
        pass

    @abstractmethod
    def get_user_init_state(self):
        """Return the initial state for the user to start solving"""
        pass

    @abstractmethod
    def check_solution(self, user_input):
        """Check if the user's input solves the puzzle"""
        pass

    @abstractmethod
    def get_hint(self):
        """Return a hint for the puzzle"""
        pass

    @abstractmethod
    def get_reward(self):
        """Return the reward for solving the puzzle"""
        pass
