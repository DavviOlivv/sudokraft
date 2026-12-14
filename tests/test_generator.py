"""Testes unitários para o gerador de tabuleiros com solução única."""

import pytest

from sudokraft.generator import Difficulty, generate
from sudokraft.solver import Strategy, count_solutions, solve


@pytest.mark.parametrize("seed", [0, 42, 123])
@pytest.mark.parametrize(
    ("difficulty", "min_clues", "max_clues"),
    [
        (Difficulty.EASY, 40, 40),
        (Difficulty.MEDIUM, 31, 31),
        (Difficulty.HARD, 25, 29),
    ],
)
def test_generated_puzzle_has_unique_solution_and_expected_clues(
    difficulty: Difficulty,
    min_clues: int,
    max_clues: int,
    seed: int,
) -> None:
    generated = generate(difficulty, seed=seed)

    assert generated.difficulty == difficulty
    assert generated.puzzle.is_valid()
    assert generated.solution.is_solved()
    assert generated.clues == generated.puzzle.clue_count()
    assert min_clues <= generated.clues <= max_clues
    assert generated.clues + generated.removed == 81

    # Garantia de solução única
    assert count_solutions(generated.puzzle, limit=2) == 1

    solved = solve(generated.puzzle, strategy=Strategy.MRV)
    assert solved.solved is True
    assert solved.solution == generated.solution


def test_difficulty_clue_ordering_and_seed_reproducibility() -> None:
    easy = generate(Difficulty.EASY, seed=42)
    medium = generate(Difficulty.MEDIUM, seed=42)
    hard = generate(Difficulty.HARD, seed=42)

    assert easy.clues > medium.clues > hard.clues

    # Mesma semente produz exatamente o mesmo tabuleiro
    medium_repeat = generate(Difficulty.MEDIUM, seed=42)
    assert medium.puzzle == medium_repeat.puzzle
    assert medium.solution == medium_repeat.solution
