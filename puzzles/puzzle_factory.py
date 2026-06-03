from puzzles.logic_puzzle import LogicPuzzle

class PuzzleFactory:
    @staticmethod
    def create_puzzle(puzzle_type, puzzle_id):
        if puzzle_type == 'logic':
            return LogicPuzzle(puzzle_id)
        # Add other puzzle types here (spatial, memory, word)
        else:
            raise ValueError(f"Unknown puzzle type: {puzzle_type}")
