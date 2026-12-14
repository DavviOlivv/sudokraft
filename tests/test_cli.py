"""Testes de integracao para a interface CLI."""

from __future__ import annotations

import pytest

from sudokraft.cli import main

SAMPLE_PUZZLE = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"


def test_cli_solve_default_and_compare(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["solve", SAMPLE_PUZZLE])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Estrategia:  mrv" in captured.out
    assert "Resolvido:   Sim" in captured.out

    exit_compare = main(["solve", SAMPLE_PUZZLE, "--compare"])
    captured_compare = capsys.readouterr()

    assert exit_compare == 0
    assert "Comparacao de Desempenho (Naive vs. MRV)" in captured_compare.out
    assert "Speedup" in captured_compare.out


def test_cli_solve_invalid_and_unsolvable(capsys: pytest.CaptureFixture[str]) -> None:
    bad_code = main(["solve", "123"])
    bad_err = capsys.readouterr().err
    assert bad_code == 1
    assert "Erro:" in bad_err

    conflict_puzzle = "55" + "0" * 79
    conflict_code = main(["solve", conflict_puzzle])
    conflict_err = capsys.readouterr().err
    assert conflict_code == 1
    assert "conflitos" in conflict_err


def test_cli_generate_and_benchmark(capsys: pytest.CaptureFixture[str]) -> None:
    gen_code = main(["generate", "--difficulty", "hard", "--seed", "42"])
    gen_out = capsys.readouterr().out
    assert gen_code == 0
    assert "Dificuldade: hard" in gen_out
    assert "String 81:" in gen_out

    bench_code = main(["benchmark"])
    bench_out = capsys.readouterr().out
    assert bench_code == 0
    assert "easy-1" in bench_out
    assert "hard-3" in bench_out
    assert "TOTAL" in bench_out
