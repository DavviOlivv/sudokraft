"""Testes unitarios para o resolvedor (naive vs MRV), casos de borda e metricas."""

from __future__ import annotations

import pytest

from sudokraft.board import Board
from sudokraft.solver import Strategy, compare, count_solutions, solve

EASY_PUZZLE = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
EASY_SOLUTION = "534678912672195348198342567859761423426853791713924856961537284287419635345286179"
MEDIUM_PUZZLE = "000000907000420180000705026100904000050000040000507009920108000034059000507000000"
HARD_PUZZLE = "500000048080670000091500200000000000706000800050000076000800001047020003800900004"

# Tabuleiro valido pelas regras iniciais, mas sem solucao possivel:
# A celula (0,0) precisa ser preenchida, porem 1..9 ja estao bloqueados pela linha/col/box.
UNSOLVABLE_VALID_PUZZLE = (
    "023456000700000000890000000100000000000000000000000000000000000000000000000000000"
)


@pytest.mark.parametrize("strategy", [Strategy.NAIVE, Strategy.MRV])
def test_solve_valid_puzzle_matches_expected_solution(strategy: Strategy) -> None:
    board = Board.from_string(EASY_PUZZLE)
    result = solve(board, strategy=strategy)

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
def test_solve_valid_but_unsolvable_board(strategy: Strategy) -> None:
    board = Board.from_string(UNSOLVABLE_VALID_PUZZLE)
    assert board.is_valid()

    result = solve(board, strategy=strategy)
    assert result.solved is False
    assert result.solution is None
    assert count_solutions(board, limit=2) == 0


def test_multiple_solutions_detection() -> None:
    # Remover as duas ultimas pistas da solucao gera varias solucoes possiveis ou testamos
    # um tabuleiro quase vazio que certamente tem multiplas solucoes.
    sparse = Board.from_string(EASY_PUZZLE)
    for r in range(3):
        for c in range(9):
            sparse.set(r, c, 0)

    assert count_solutions(sparse, limit=2) == 2

    # Tabuleiro vazio tambem possui multiplas solucoes e ainda assim e resolvido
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
