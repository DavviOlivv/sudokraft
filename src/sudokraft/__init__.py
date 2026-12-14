"""Motor puro de Sudoku 9x9: representação, resolução, geração e benchmark."""

from sudokraft.benchmark import (
    DEFAULT_BENCHMARK_SUITE,
    BenchmarkCase,
    BenchmarkEntry,
    BenchmarkSummary,
    run_benchmark,
    summarize_benchmark,
)
from sudokraft.board import Board, InvalidBoardError
from sudokraft.generator import Difficulty, GeneratedPuzzle, generate
from sudokraft.solver import (
    ComparisonResult,
    SolveResult,
    Strategy,
    compare,
    count_solutions,
    solve,
)

__all__ = [
    "DEFAULT_BENCHMARK_SUITE",
    "BenchmarkCase",
    "BenchmarkEntry",
    "BenchmarkSummary",
    "Board",
    "ComparisonResult",
    "Difficulty",
    "GeneratedPuzzle",
    "InvalidBoardError",
    "SolveResult",
    "Strategy",
    "compare",
    "count_solutions",
    "generate",
    "run_benchmark",
    "solve",
    "summarize_benchmark",
]
