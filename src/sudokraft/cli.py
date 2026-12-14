"""Interface de linha de comando (CLI) do sudokraft."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from sudokraft.benchmark import run_benchmark
from sudokraft.board import Board, InvalidBoardError
from sudokraft.formatting import (
    format_benchmark,
    format_comparison,
    format_generated_puzzle,
    format_solve_result,
)
from sudokraft.generator import Difficulty, generate
from sudokraft.solver import Strategy, compare, solve


def build_parser() -> argparse.ArgumentParser:
    """Constroi o parser principal e seus subcomandos."""
    parser = argparse.ArgumentParser(
        prog="sudokraft",
        description="Resolvedor e gerador de Sudoku 9x9 com Backtracking, MRV e benchmark.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    solve_parser = subparsers.add_parser(
        "solve",
        help="Resolve um tabuleiro a partir de uma string de 81 caracteres.",
    )
    solve_parser.add_argument(
        "puzzle",
        help="String de 81 caracteres usando '0' ou '.' para celulas vazias.",
    )
    solve_parser.add_argument(
        "--compare",
        action="store_true",
        help="Compara backtracking simples (naive) contra heuristica MRV.",
    )
    solve_parser.add_argument(
        "--strategy",
        choices=[s.value for s in Strategy],
        default=Strategy.MRV.value,
        help="Estrategia usada quando --compare nao e informado (padrao: mrv).",
    )

    generate_parser = subparsers.add_parser(
        "generate",
        help="Gera um novo tabuleiro valido com solucao unica garantida.",
    )
    generate_parser.add_argument(
        "--difficulty",
        choices=[d.value for d in Difficulty],
        default=Difficulty.MEDIUM.value,
        help="Nivel de dificuldade (padrao: medium).",
    )
    generate_parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Semente aleatoria opcional para gerar o mesmo puzzle de forma reprodutivel.",
    )

    subparsers.add_parser(
        "benchmark",
        help="Executa a suite interna comparando backtracking simples e MRV.",
    )

    return parser


def _handle_solve(puzzle_raw: str, *, compare_mode: bool, strategy_name: str) -> int:
    try:
        board = Board.from_string(puzzle_raw)
    except InvalidBoardError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    if not board.is_valid():
        print("Erro: o tabuleiro inicial contem conflitos nas regras do Sudoku.", file=sys.stderr)
        return 1

    if compare_mode:
        comparison = compare(board)
        if not comparison.mrv.solved:
            print("Erro: o tabuleiro nao possui solucao.", file=sys.stderr)
            return 1
        print(format_comparison(comparison))
        return 0

    result = solve(board, strategy=Strategy(strategy_name))
    if not result.solved:
        print("Erro: o tabuleiro nao possui solucao.", file=sys.stderr)
        return 1

    print(format_solve_result(result))
    return 0


def _handle_generate(*, difficulty_name: str, seed: int | None) -> int:
    generated = generate(Difficulty(difficulty_name), seed=seed)
    print(format_generated_puzzle(generated))
    return 0


def _handle_benchmark() -> int:
    entries = run_benchmark()
    print(format_benchmark(entries))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada da CLI do sudokraft."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "solve":
        return _handle_solve(
            args.puzzle,
            compare_mode=bool(args.compare),
            strategy_name=str(args.strategy),
        )
    if args.command == "generate":
        return _handle_generate(
            difficulty_name=str(args.difficulty),
            seed=args.seed,
        )
    if args.command == "benchmark":
        return _handle_benchmark()

    parser.error(f"Comando desconhecido: {args.command}")
