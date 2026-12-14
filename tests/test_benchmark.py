"""Testes da suite interna de benchmark."""

from __future__ import annotations

from sudokraft.benchmark import DEFAULT_BENCHMARK_SUITE, run_benchmark
from sudokraft.board import Board
from sudokraft.solver import count_solutions


def test_default_benchmark_suite_has_unique_solutions() -> None:
    assert len(DEFAULT_BENCHMARK_SUITE) == 9
    for case in DEFAULT_BENCHMARK_SUITE:
        board = Board.from_string(case.puzzle)
        assert board.is_valid(), f"Caso invalido: {case.name}"
        assert count_solutions(board, limit=2) == 1, f"Solucao nao unica em: {case.name}"


def test_run_benchmark_solves_all_cases() -> None:
    entries = run_benchmark()
    assert len(entries) == len(DEFAULT_BENCHMARK_SUITE)

    for entry in entries:
        assert entry.comparison.naive.solved is True
        assert entry.comparison.mrv.solved is True
        assert entry.comparison.naive.solution == entry.comparison.mrv.solution
