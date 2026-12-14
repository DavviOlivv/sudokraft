"""Testes de integração para a interface CLI."""

import pytest

from sudokraft.cli import main

SAMPLE_PUZZLE = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
UNSOLVABLE_PUZZLE = (
    "530070000600195000098000060800060003400803001700020006060000280000419005200080079"
)


def test_cli_solve_strategies_and_compare(capsys: pytest.CaptureFixture[str]) -> None:
    exit_mrv = main(["solve", SAMPLE_PUZZLE])
    out_mrv = capsys.readouterr().out
    assert exit_mrv == 0
    assert "Estratégia:  mrv" in out_mrv
    assert "Resolvido:   Sim" in out_mrv

    exit_naive = main(["solve", SAMPLE_PUZZLE, "--strategy", "naive"])
    out_naive = capsys.readouterr().out
    assert exit_naive == 0
    assert "Estratégia:  naive" in out_naive
    assert "Resolvido:   Sim" in out_naive

    exit_compare = main(["solve", SAMPLE_PUZZLE, "--compare"])
    out_compare = capsys.readouterr().out
    assert exit_compare == 0
    assert "Comparação de Desempenho (Naive vs. MRV)" in out_compare
    assert "Speedup" in out_compare


def test_cli_solve_rejects_mutually_exclusive_flags() -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["solve", SAMPLE_PUZZLE, "--compare", "--strategy", "naive"])
    assert exc_info.value.code == 2


def test_cli_solve_invalid_conflict_and_unsolvable(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["solve", "123"]) == 1
    assert "Erro:" in capsys.readouterr().err

    assert main(["solve", "55" + "0" * 79]) == 1
    assert "conflitos" in capsys.readouterr().err

    assert main(["solve", UNSOLVABLE_PUZZLE]) == 1
    assert "não possui solução" in capsys.readouterr().err

    assert main(["solve", UNSOLVABLE_PUZZLE, "--compare"]) == 1
    assert "não possui solução" in capsys.readouterr().err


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
