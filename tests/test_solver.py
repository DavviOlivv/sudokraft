"""Testes unitários para o resolvedor (naive vs MRV), casos de borda e métricas."""

import pytest

from sudokraft.board import Board
from sudokraft.solver import Strategy, compare, count_solutions, solve

EASY_PUZZLE = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
EASY_SOLUTION = "534678912672195348198342567859761423426853791713924856961537284287419635345286179"
MEDIUM_PUZZLE = "000000907000420180000705026100904000050000040000507009920108000034059000507000000"
HARD_PUZZLE = "500000048080670000091500200000000000706000800050000076000800001047020003800900004"

# Tabuleiro válido inicialmente, mas cuja célula (0,0) tem 0 candidatos imediatos.
IMMEDIATE_DEAD_END_PUZZLE = (
    "023456000700000000890000000100000000000000000000000000000000000000000000000000000"
)

# Tabuleiro válido inicialmente que exige ramificação e retrocesso
# antes de provar ausência de solução.
MULTI_STEP_UNSOLVABLE_PUZZLE = (
    "530070000600195000098000060800060003400803001700020006060000280000419005200080079"
)

# Tabuleiro com exatamente 2 soluções (retângulo com dígitos intercambiáveis).
TWO_SOLUTIONS_PUZZLE = (
    "534008912672195348198342567859001423426853791713924856961537284287419635345286179"
)


@pytest.mark.parametrize("strategy", [Strategy.NAIVE, Strategy.MRV])
def test_solve_valid_puzzle_matches_expected_solution_without_mutating_input(
    strategy: Strategy,
) -> None:
    board = Board.from_string(EASY_PUZZLE)
    snapshot = board.copy()
    result = solve(board, strategy=strategy)

    assert board == snapshot
    assert result.solved is True
    assert result.strategy == strategy
    assert result.solution is not None
    assert result.solution.is_solved()
    assert result.solution.to_string() == EASY_SOLUTION
    assert result.elapsed_ms >= 0.0
    assert result.steps >= 1
    assert result.backtracks >= 0


@pytest.mark.parametrize("strategy", [Strategy.NAIVE, Strategy.MRV])
def test_solve_already_solved_board(strategy: Strategy) -> None:
    board = Board.from_string(EASY_SOLUTION)
    result = solve(board, strategy=strategy)

    assert result.solved is True
    assert result.solution == board
    assert result.steps == 1
    assert result.backtracks == 0


@pytest.mark.parametrize("strategy", [Strategy.NAIVE, Strategy.MRV])
def test_solve_invalid_board_fails_gracefully(strategy: Strategy) -> None:
    board = Board.empty()
    board.set(0, 0, 5)
    board.set(0, 1, 5)

    result = solve(board, strategy=strategy)
    assert result.solved is False
    assert result.solution is None
    assert result.steps == 0
    assert result.backtracks == 0


@pytest.mark.parametrize("strategy", [Strategy.NAIVE, Strategy.MRV])
@pytest.mark.parametrize(
    ("raw_puzzle", "min_steps"),
    [
        (IMMEDIATE_DEAD_END_PUZZLE, 1),
        (MULTI_STEP_UNSOLVABLE_PUZZLE, 10),
    ],
)
def test_solve_valid_but_unsolvable_boards(
    strategy: Strategy,
    raw_puzzle: str,
    min_steps: int,
) -> None:
    board = Board.from_string(raw_puzzle)
    assert board.is_valid()

    result = solve(board, strategy=strategy)
    assert result.solved is False
    assert result.solution is None
    assert result.steps >= min_steps
    assert count_solutions(board, limit=2) == 0


def test_comparison_metrics_are_none_when_unsolved() -> None:
    board = Board.from_string(MULTI_STEP_UNSOLVABLE_PUZZLE)
    comparison = compare(board)

    assert comparison.naive.solved is False
    assert comparison.mrv.solved is False
    assert comparison.speedup is None
    assert comparison.backtrack_reduction_pct is None
    assert comparison.step_reduction_pct is None


def test_multiple_solutions_detection() -> None:
    two_sol_board = Board.from_string(TWO_SOLUTIONS_PUZZLE)
    snapshot = two_sol_board.copy()
    assert count_solutions(two_sol_board, limit=5) == 2
    assert two_sol_board == snapshot

    sparse = Board.from_string(EASY_PUZZLE)
    for r in range(3):
        for c in range(9):
            sparse.set(r, c, 0)
    assert count_solutions(sparse, limit=2) == 2

    empty_res = solve(Board.empty(), strategy=Strategy.MRV)
    assert empty_res.solved is True
    assert empty_res.solution is not None
    assert empty_res.solution.is_solved()

    with pytest.raises(ValueError):
        count_solutions(Board.empty(), limit=0)


@pytest.mark.parametrize("raw_puzzle", [MEDIUM_PUZZLE, HARD_PUZZLE])
def test_compare_shows_mrv_advantage_and_identical_solution(raw_puzzle: str) -> None:
    board = Board.from_string(raw_puzzle)
    assert count_solutions(board, limit=2) == 1

    comparison = compare(board)
    assert comparison.naive.solved is True
    assert comparison.mrv.solved is True
    assert comparison.naive.solution == comparison.mrv.solution

    assert comparison.mrv.steps < comparison.naive.steps
    assert comparison.mrv.backtracks < comparison.naive.backtracks
    assert comparison.backtrack_reduction_pct is not None
    assert comparison.backtrack_reduction_pct > 50.0
