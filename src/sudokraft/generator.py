"""Gerador de tabuleiros de Sudoku 9x9 com solucao unica garantida."""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import StrEnum

from sudokraft.board import CELL_COUNT, GRID_SIZE, Board
from sudokraft.solver import count_solutions, generate_solved_board


class Difficulty(StrEnum):
    """Niveis de dificuldade baseados na quantidade alvo de pistas removidas."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


_REMOVAL_TARGETS: dict[Difficulty, int] = {
    Difficulty.EASY: 41,  # ~40 pistas restantes
    Difficulty.MEDIUM: 50,  # ~31 pistas restantes
    Difficulty.HARD: 56,  # ~25 pistas restantes
}


@dataclass(frozen=True, slots=True)
class GeneratedPuzzle:
    """Resultado da geracao de um puzzle com sua solucao unica e metadados."""

    puzzle: Board
    solution: Board
    difficulty: Difficulty
    clues: int
    removed: int


def generate(
    difficulty: Difficulty = Difficulty.MEDIUM,
    *,
    seed: int | None = None,
) -> GeneratedPuzzle:
    """Gera um tabuleiro valido de Sudoku garantindo solucao unica."""
    rng = random.Random(seed)
    solution = generate_solved_board(rng)
    puzzle = solution.copy()

    target_removals = _REMOVAL_TARGETS[difficulty]
    positions = list(range(CELL_COUNT))
    rng.shuffle(positions)

    removed = 0
    for idx in positions:
        if removed >= target_removals:
            break

        row, col = divmod(idx, GRID_SIZE)
        saved = puzzle.get(row, col)
        puzzle.set(row, col, 0)

        if count_solutions(puzzle, limit=2) == 1:
            removed += 1
        else:
            puzzle.set(row, col, saved)

    return GeneratedPuzzle(
        puzzle=puzzle,
        solution=solution,
        difficulty=difficulty,
        clues=puzzle.clue_count(),
        removed=removed,
    )
