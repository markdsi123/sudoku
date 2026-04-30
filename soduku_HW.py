"""
Author: Mark Dsilva
Course: CS 2023
Assignment: Programming Assignment 2 – Sudoku Game

Description:
This program implements a command-line Sudoku game with the ability to:
- Generate puzzles with varying difficulty
- Accept and validate user moves
- Save and load game progress
- Provide feedback for valid and invalid moves

Concepts Used:
- Object-Oriented Programming
- Backtracking Algorithm
- File Handling
- Input Validation
"""

import random


class SudokuGame:
    """Stores the Sudoku boards and handles the main game logic."""

    # The value is the percent of cells that will be cleared from the solved grid.
    DIFFICULTY_MAP = {
        "easy": 0.30,
        "medium": 0.50,
        "hard": 0.70
    }

    def __init__(self, difficulty="medium", original=None, solution=None, current=None):
        """Start a new game or rebuild a saved game."""
        self.difficulty = difficulty if difficulty in self.DIFFICULTY_MAP else "medium"

        # If boards are passed in, the game is being loaded from a saved file.
        if original is not None and solution is not None and current is not None:
            self.original_puzzle = original
            self.solution_grid = solution
            self.current_grid = current
        else:
            self.solution_grid, self.original_puzzle = self.generate_sudoku()
            self.current_grid = self.copy_grid(self.original_puzzle)

    def generate_sudoku(self):
        """
        Create a full Sudoku solution, then remove numbers based on difficulty.

        Steps:
        1. Start with an empty 9x9 grid.
        2. Fill the diagonal 3x3 boxes first.
        3. Use backtracking to complete the board.
        4. Remove cells to create the puzzle.
        """
        grid = [[0 for _ in range(9)] for _ in range(9)]

        # Fill diagonal 3x3 boxes first.
        # These boxes do not conflict with each other, so this makes solving faster.
        for box_start in range(0, 9, 3):
            self.fill_box(grid, box_start, box_start)

        # Complete the remaining grid using the solver.
        self.solve_sudoku(grid)
        solution = self.copy_grid(grid)

        # Copy the full solution and remove values to create the playable puzzle.
        puzzle = self.copy_grid(solution)
        cells_to_remove = int(81 * self.DIFFICULTY_MAP[self.difficulty])

        all_cells = [(row, col) for row in range(9) for col in range(9)]
        random.shuffle(all_cells)

        for row, col in all_cells[:cells_to_remove]:
            puzzle[row][col] = 0

        return solution, puzzle

    def fill_box(self, grid, start_row, start_col):
        """Fill one 3x3 box with the numbers 1 through 9 in random order."""
        numbers = list(range(1, 10))
        random.shuffle(numbers)

        index = 0
        for row in range(start_row, start_row + 3):
            for col in range(start_col, start_col + 3):
                grid[row][col] = numbers[index]
                index += 1

    def solve_sudoku(self, grid):
        """
        Solve the Sudoku board using backtracking.

        Backtracking works by:
        1. Finding an empty cell
        2. Trying numbers 1 through 9
        3. Recursively solving the rest of the board
        4. Undoing the move if it causes a dead end
        """
        empty_cell = self.find_empty_cell(grid)

        # Base case: if there are no empty cells, the board is solved.
        if not empty_cell:
            return True

        row, col = empty_cell

        # Try numbers in random order so generated puzzles vary each time.
        for num in random.sample(range(1, 10), 9):

            # Only place the number if it follows Sudoku rules.
            if self.is_valid_move_in_grid(grid, row, col, num):
                grid[row][col] = num

                # Continue solving the rest of the board.
                if self.solve_sudoku(grid):
                    return True

                # If the number does not lead to a solution, undo it.
                grid[row][col] = 0

        return False

    def find_empty_cell(self, grid=None):
        """Return the first empty cell as (row, col), or None if the board is full."""
        if grid is None:
            grid = self.current_grid

        for row in range(9):
            for col in range(9):
                if grid[row][col] == 0:
                    return row, col

        return None

    def is_valid_move_in_grid(self, grid, row, col, num):
        """
        Check whether placing num at the selected row and column is valid.

        Sudoku rules checked:
        1. The number must not already exist in the same row.
        2. The number must not already exist in the same column.
        3. The number must not already exist in the same 3x3 box.
        """

        # Check the row.
        for check_col in range(9):
            if check_col != col and grid[row][check_col] == num:
                return False

        # Check the column.
        for check_row in range(9):
            if check_row != row and grid[check_row][col] == num:
                return False

        # Find the top-left corner of the 3x3 box.
        box_row = (row // 3) * 3
        box_col = (col // 3) * 3

        # Check the 3x3 box.
        for check_row in range(box_row, box_row + 3):
            for check_col in range(box_col, box_col + 3):
                same_cell = check_row == row and check_col == col

                if not same_cell and grid[check_row][check_col] == num:
                    return False

        return True

    def is_valid_move(self, row, col, num):
        """Validate a player's move on the current board."""
        return self.is_valid_move_in_grid(self.current_grid, row, col, num)

    def is_complete(self):
        """
        Return True only when the puzzle is fully filled and still follows Sudoku rules.
        """
        for row in range(9):
            for col in range(9):
                value = self.current_grid[row][col]

                if value == 0 or not self.is_valid_move_in_grid(self.current_grid, row, col, value):
                    return False

        return True

    def print_grid(self):
        """Print the Sudoku grid in a readable 9x9 format."""
        print("+-------+-------+-------+")

        for row in range(9):
            print("| ", end="")

            for col in range(9):
                value = self.current_grid[row][col]
                print(value if value != 0 else " ", end=" ")

                if (col + 1) % 3 == 0:
                    print("| ", end="")

            print()

            if (row + 1) % 3 == 0:
                print("+-------+-------+-------+")

    def save_progress(self, filename):
        """
        Save the current game state to a text file.

        The file includes:
        - Difficulty level
        - Original puzzle
        - Full solution
        - Current player progress
        """
        try:
            with open(filename, "w", encoding="utf-8") as file:
                file.write(f"difficulty:{self.difficulty}\n")
                self.write_grid(file, "original", self.original_puzzle)
                self.write_grid(file, "solution", self.solution_grid)
                self.write_grid(file, "current", self.current_grid)

            print("Game saved successfully.")

        except OSError as error:
            print(f"Could not save game: {error}")

    @classmethod
    def load_progress(cls, filename):
        """
        Load a saved Sudoku game from a text file.

        The method rebuilds:
        - Difficulty level
        - Original puzzle
        - Full solution
        - Current player progress

        Returns a SudokuGame object if successful.
        Returns None if loading fails.
        """
        try:
            with open(filename, "r", encoding="utf-8") as file:
                lines = [line.strip() for line in file if line.strip()]

            difficulty = lines[0].split(":", 1)[1]

            sections = {
                "original": [],
                "solution": [],
                "current": []
            }

            current_section = None

            for line in lines[1:]:
                if line in sections:
                    current_section = line
                elif current_section:
                    row_values = [int(value) for value in line.split()]
                    sections[current_section].append(row_values)

            # Make sure each saved board is still a valid 9x9 grid.
            for section_name, board in sections.items():
                if len(board) != 9 or any(len(row) != 9 for row in board):
                    raise ValueError(f"Saved {section_name} board is not 9x9.")

            return cls(
                difficulty=difficulty,
                original=sections["original"],
                solution=sections["solution"],
                current=sections["current"]
            )

        except (OSError, ValueError, IndexError) as error:
            print(f"Could not load game: {error}")
            return None

    @staticmethod
    def copy_grid(grid):
        """Make a true copy of a 2D list so boards do not share memory."""
        return [row[:] for row in grid]

    @staticmethod
    def write_grid(file, label, grid):
        """Write one Sudoku board section to the save file."""
        file.write(f"{label}\n")

        for row in grid:
            file.write(" ".join(str(value) for value in row) + "\n")


def play_sudoku():
    """
    Main game loop for user interaction.

    Handles:
    - Starting a new game
    - Loading a saved game
    - Taking user moves
    - Saving progress
    - Loading progress during the game
    - Quitting the game
    """
    print("Welcome to Sudoku!")
    print("Choose an option:")
    print("1. New Game")
    print("2. Load Game")

    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
        difficulty = input("Choose difficulty (easy, medium, hard): ").strip().lower()

        if difficulty not in SudokuGame.DIFFICULTY_MAP:
            print("Invalid difficulty. Using medium.")
            difficulty = "medium"

        game = SudokuGame(difficulty)

    elif choice == "2":
        filename = input("Enter filename to load: ").strip()
        game = SudokuGame.load_progress(filename)

        if not game:
            print("Starting a new medium game instead.")
            game = SudokuGame("medium")

    else:
        print("Invalid choice. Starting a new medium game.")
        game = SudokuGame("medium")

    while True:
        game.print_grid()

        if game.is_complete():
            print("\nPuzzle complete. Nice job!")
            break

        user_input = input("\nEnter move (row col num), 'save', 'load', or 'quit': ").strip().lower()

        if user_input == "quit":
            print("Thanks for playing!")
            break

        if user_input == "save":
            filename = input("Enter filename to save: ").strip()
            game.save_progress(filename)
            continue

        if user_input == "load":
            filename = input("Enter filename to load: ").strip()
            loaded_game = SudokuGame.load_progress(filename)

            if loaded_game:
                game = loaded_game
                print("Game loaded!")
            else:
                print("Loading failed. Continuing current game.")

            continue

        try:
            parts = user_input.split()

            if len(parts) != 3:
                raise ValueError("Enter 3 values separated by spaces.")

            # Convert user input from 1-based indexing to Python's 0-based indexing.
            row = int(parts[0]) - 1
            col = int(parts[1]) - 1
            num = int(parts[2])

            if not (0 <= row <= 8 and 0 <= col <= 8 and 1 <= num <= 9):
                raise ValueError("Row, column, and number must all be between 1 and 9.")

            # Original puzzle numbers are fixed and should not be changed.
            if game.original_puzzle[row][col] != 0:
                print("Cannot modify original puzzle numbers!")
                continue

            if not game.is_valid_move(row, col, num):
                print("Invalid move! Conflict detected.")
                continue

            game.current_grid[row][col] = num
            print("Move accepted!")

        except ValueError as error:
            print(f"Invalid input: {error}")


if __name__ == "__main__":
    play_sudoku()