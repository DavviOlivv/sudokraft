"""Suite interna de benchmark comparando backtracking simples e MRV."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from sudokraft.board import Board
from sudokraft.generator import Difficulty
from sudokraft.solver import ComparisonResult, compare


@dataclass(frozen=True, slots=True)
class BenchmarkCase:
    """Caso individual da suite de benchmark."""

    name: str
    difficulty: Difficulty
    puzzle: str


@dataclass(frozen=True, slots=True)
class BenchmarkEntry:
    """Resultado comparativo de um caso da suite de benchmark."""

    case: BenchmarkCase
    comparison: ComparisonResult


DEFAULT_BENCHMARK_SUITE: tuple[BenchmarkCase, ...] = (
    BenchmarkCase(
        name="easy-1",
        difficulty=Difficulty.EASY,
        puzzle="530070000600195000098000060800060003400803001700020006060000280000419005000080079",
    ),
    BenchmarkCase(
        name="easy-2",
        difficulty=Difficulty.EASY,
        puzzle="003020600900305001001806400008102900700000008006708200002609500800203009005010300",
    ),
    BenchmarkCase(
        name="easy-3",
        difficulty=Difficulty.EASY,
        puzzle="200080300060070084030500209000105408000000000402706000301007040720040060004010003",
    ),
    BenchmarkCase(
        name="medium-1",
        difficulty=Difficulty.MEDIUM,
        puzzle="000000907000420180000705026100904000050000040000507009920108000034059000507000000",
    ),
    BenchmarkCase(
        name="medium-2",
        difficulty=Difficulty.MEDIUM,
        puzzle="030050040008010500460000012070502080000603000040109030250000098001020600080060020",
    ),
    BenchmarkCase(
        name="medium-3",
        difficulty=Difficulty.MEDIUM,
        puzzle="607190504000000009000400006025300078000000002000010403050083041700640005100900607",
    ),
    BenchmarkCase(
        name="hard-1",
        difficulty=Difficulty.HARD,
        puzzle="500000048080670000091500200000000000706000800050000076000800001047020003800900004",
    ),
    BenchmarkCase(
        name="hard-2",
        difficulty=Difficulty.HARD,
        puzzle="607190504000000009000400000025300070000000002000010003050083040700640000100000607",
    ),
    BenchmarkCase(
        name="hard-3",
        difficulty=Difficulty.HARD,
        puzzle="000350000600047000700000430004005310000000007000290840020080000500000061109000500",
    ),
)


def run_benchmark(
    cases: Sequence[BenchmarkCase] = DEFAULT_BENCHMARK_SUITE,
) -> list[BenchmarkEntry]:
    """Executa a suite de benchmark comparando backtracking simples e MRV."""
    entries: list[BenchmarkEntry] = []
    for case in cases:
        board = Board.from_string(case.puzzle)
        comparison = compare(board)
        entries.append(BenchmarkEntry(case=case, comparison=comparison))
    return entries
