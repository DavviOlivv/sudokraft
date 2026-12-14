"""Testes unitarios para o gerador de tabuleiros com solucao unica."""

from __future__ import annotations

import pytest

from sudokraft.generator import Difficulty, generate
from sudokraft.solver import Strategy, count_solutions, solve


@pytest.mark.parametrize("difficulty", [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD])
def test_generated_puzzle_has_unique_solution_and_matches_solver(difficulty: Difficulty) -> None:
    generated = generate(difficulty, seed=123)

    assert generated.difficulty == difficulty
    assert generated.puzzle.is_valid()
    assert generated.solution.is_solved()
    assert generated.clues == generated.puzzle.clue_count()
    assert generated.clues + generated.removed == 81

    # Garantia de solucao unica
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
