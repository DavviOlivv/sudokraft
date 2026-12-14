"""Suíte interna de benchmark comparando backtracking simples e MRV."""

from collections.abc import Sequence
from dataclasses import dataclass

from sudokraft.board import Board
from sudokraft.generator import Difficulty
from sudokraft.solver import ComparisonResult, compare


@dataclass(frozen=True, slots=True)
class BenchmarkCase:
    """Caso individual da suíte de benchmark."""

    name: str
    difficulty: Difficulty
    puzzle: str


@dataclass(frozen=True, slots=True)
class BenchmarkEntry:
    """Resultado comparativo de um caso da suíte de benchmark."""

    case: BenchmarkCase
    comparison: ComparisonResult


@dataclass(frozen=True, slots=True)
class BenchmarkSummary:
    """Totais agregados da execução de uma suíte de benchmark."""

    total_naive_ms: float
    total_mrv_ms: float
    total_naive_backtracks: int
    total_mrv_backtracks: int
    total_naive_steps: int
    total_mrv_steps: int

    @property
    def speedup(self) -> float | None:
        """Speedup agregado (tempo naive / tempo MRV)."""
        if self.total_mrv_ms <= 0.0:
            return None
        return self.total_naive_ms / self.total_mrv_ms

    @property
    def backtrack_reduction_pct(self) -> float | None:
        """Redução percentual agregada de retrocessos do MRV sobre o naive."""
        if self.total_naive_backtracks == 0:
            return None
        return (
            (self.total_naive_backtracks - self.total_mrv_backtracks) / self.total_naive_backtracks
        ) * 100.0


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
    """Executa a suíte de benchmark comparando backtracking simples e MRV."""
    return [
        BenchmarkEntry(case=case, comparison=compare(Board.from_string(case.puzzle)))
        for case in cases
    ]


def summarize_benchmark(entries: Sequence[BenchmarkEntry]) -> BenchmarkSummary:
    """Agrega os totais de tempo, passos e retrocessos de uma execução de benchmark."""
    return BenchmarkSummary(
        total_naive_ms=sum(entry.comparison.naive.elapsed_ms for entry in entries),
        total_mrv_ms=sum(entry.comparison.mrv.elapsed_ms for entry in entries),
        total_naive_backtracks=sum(entry.comparison.naive.backtracks for entry in entries),
        total_mrv_backtracks=sum(entry.comparison.mrv.backtracks for entry in entries),
        total_naive_steps=sum(entry.comparison.naive.steps for entry in entries),
        total_mrv_steps=sum(entry.comparison.mrv.steps for entry in entries),
    )
