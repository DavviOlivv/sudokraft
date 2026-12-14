"""Testes da suíte interna de benchmark."""

from sudokraft.benchmark import DEFAULT_BENCHMARK_SUITE, run_benchmark, summarize_benchmark
from sudokraft.board import Board
from sudokraft.solver import count_solutions


def test_default_benchmark_suite_has_unique_solutions() -> None:
    assert len(DEFAULT_BENCHMARK_SUITE) == 9
    for case in DEFAULT_BENCHMARK_SUITE:
        board = Board.from_string(case.puzzle)
        assert board.is_valid(), f"Caso inválido: {case.name}"
        assert count_solutions(board, limit=2) == 1, f"Solução não única em: {case.name}"


def test_run_and_summarize_benchmark() -> None:
    entries = run_benchmark()
    assert len(entries) == len(DEFAULT_BENCHMARK_SUITE)

    for entry in entries:
        assert entry.comparison.naive.solved is True
        assert entry.comparison.mrv.solved is True
        assert entry.comparison.naive.solution == entry.comparison.mrv.solution

    summary = summarize_benchmark(entries)
    assert summary.total_naive_ms > 0.0
    assert summary.total_mrv_ms > 0.0
    assert summary.total_mrv_backtracks < summary.total_naive_backtracks
    assert summary.total_mrv_steps < summary.total_naive_steps
    assert summary.speedup is not None and summary.speedup > 1.0
    assert summary.backtrack_reduction_pct is not None and summary.backtrack_reduction_pct > 90.0


def test_empty_benchmark_summary() -> None:
    assert run_benchmark([]) == []
    empty_summary = summarize_benchmark([])
    assert empty_summary.total_naive_ms == 0.0
    assert empty_summary.total_mrv_ms == 0.0
    assert empty_summary.speedup is None
    assert empty_summary.backtrack_reduction_pct is None
