"""Funções puras de formatação em texto para tabuleiros, métricas e benchmarks."""

from collections.abc import Sequence

from sudokraft.benchmark import BenchmarkEntry, summarize_benchmark
from sudokraft.board import BOX_SIZE, GRID_SIZE, Board
from sudokraft.generator import GeneratedPuzzle
from sudokraft.solver import ComparisonResult, SolveResult

_HORIZONTAL_BORDER = "+-------+-------+-------+"


def format_board(board: Board) -> str:
    """Renderiza o tabuleiro 9x9 com divisões 3x3 e '.' para células vazias."""
    lines: list[str] = [_HORIZONTAL_BORDER]
    rows = board.rows()

    for r_idx, row in enumerate(rows):
        groups = [
            " ".join("." if val == 0 else str(val) for val in row[box_col : box_col + BOX_SIZE])
            for box_col in range(0, GRID_SIZE, BOX_SIZE)
        ]
        lines.append(f"| {' | '.join(groups)} |")
        if (r_idx + 1) % BOX_SIZE == 0:
            lines.append(_HORIZONTAL_BORDER)

    return "\n".join(lines)


def format_solve_result(result: SolveResult) -> str:
    """Formata o resultado de uma execução do resolvedor e suas métricas."""
    lines: list[str] = []
    if result.solution is not None:
        lines.append(format_board(result.solution))
        lines.append("")

    status = "Sim" if result.solved else "Não"
    lines.extend(
        [
            f"Estratégia:  {result.strategy.value}",
            f"Resolvido:   {status}",
            f"Tempo:       {result.elapsed_ms:.3f} ms",
            f"Passos:      {result.steps}",
            f"Retrocessos: {result.backtracks}",
        ]
    )
    return "\n".join(lines)


def _format_ratio(value: float | None, suffix: str) -> str:
    if value is None:
        return "n/a"
    return f"{value:.2f}{suffix}"


def _format_pct(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value:.1f}%"


def format_comparison(comparison: ComparisonResult) -> str:
    """Formata o tabuleiro resolvido (se houver) e a comparação Naive vs. MRV."""
    lines: list[str] = []
    solution = comparison.mrv.solution or comparison.naive.solution
    if solution is not None:
        lines.append(format_board(solution))
        lines.append("")

    naive = comparison.naive
    mrv = comparison.mrv

    lines.extend(
        [
            "Comparação de Desempenho (Naive vs. MRV)",
            "-" * 58,
            f"{'Métrica':<20} | {'Naive':>14} | {'MRV':>14}",
            "-" * 58,
            f"{'Tempo (ms)':<20} | {naive.elapsed_ms:>14.3f} | {mrv.elapsed_ms:>14.3f}",
            f"{'Passos recursivos':<20} | {naive.steps:>14} | {mrv.steps:>14}",
            f"{'Retrocessos':<20} | {naive.backtracks:>14} | {mrv.backtracks:>14}",
            "-" * 58,
            f"Speedup (tempo):        {_format_ratio(comparison.speedup, 'x')}",
            f"Redução de passos:      {_format_pct(comparison.step_reduction_pct)}",
            f"Redução de retrocessos: {_format_pct(comparison.backtrack_reduction_pct)}",
        ]
    )
    return "\n".join(lines)


def format_generated_puzzle(generated: GeneratedPuzzle) -> str:
    """Formata um puzzle gerado com seus metadados e string de 81 caracteres."""
    return "\n".join(
        [
            format_board(generated.puzzle),
            "",
            f"Dificuldade: {generated.difficulty.value}",
            f"Pistas:      {generated.clues}/81 (removidas: {generated.removed})",
            f"String 81:   {generated.puzzle.to_string()}",
        ]
    )


def format_benchmark(entries: Sequence[BenchmarkEntry]) -> str:
    """Formata a tabela completa de resultados da suíte de benchmark."""
    header = (
        f"{'Caso':<10} | {'Dific.':<6} | {'Naive ms':>9} | {'MRV ms':>9} | "
        f"{'Naive BT':>10} | {'MRV BT':>8} | {'Speedup':>8} | {'Red. BT':>8}"
    )
    sep = "-" * len(header)
    lines: list[str] = [sep, header, sep]

    for entry in entries:
        comp = entry.comparison
        naive = comp.naive
        mrv = comp.mrv
        lines.append(
            f"{entry.case.name:<10} | "
            f"{entry.case.difficulty.value:<6} | "
            f"{naive.elapsed_ms:>9.3f} | "
            f"{mrv.elapsed_ms:>9.3f} | "
            f"{naive.backtracks:>10} | "
            f"{mrv.backtracks:>8} | "
            f"{_format_ratio(comp.speedup, 'x'):>8} | "
            f"{_format_pct(comp.backtrack_reduction_pct):>8}"
        )

    summary = summarize_benchmark(entries)
    lines.extend(
        [
            sep,
            f"{'TOTAL':<10} | {'-':<6} | {summary.total_naive_ms:>9.3f} | "
            f"{summary.total_mrv_ms:>9.3f} | {summary.total_naive_backtracks:>10} | "
            f"{summary.total_mrv_backtracks:>8} | "
            f"{_format_ratio(summary.speedup, 'x'):>8} | "
            f"{_format_pct(summary.backtrack_reduction_pct):>8}",
            sep,
        ]
    )
    return "\n".join(lines)
