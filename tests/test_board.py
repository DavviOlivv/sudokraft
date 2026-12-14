"""Testes unitarios para representacao e validacao do tabuleiro 9x9."""

from __future__ import annotations

import pytest

from sudokraft.board import Board, InvalidBoardError, box_index

SAMPLE_PUZZLE = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
SAMPLE_SOLUTION = (
    "534678912672195348198342567859761423426853791713924856961537284287419635345286179"
)


def test_from_string_accepts_zeros_dots_and_whitespace() -> None:
    dotted = SAMPLE_PUZZLE.replace("0", ".")
    board_zero = Board.from_string(f"  {SAMPLE_PUZZLE}\n")
    board_dot = Board.from_string(dotted)

    assert board_zero == board_dot
    assert board_zero.to_string() == SAMPLE_PUZZLE
    assert board_zero.to_string(empty_char=".") == dotted
    assert board_zero.clue_count() == 30


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "123",
        "0" * 80,
        "0" * 82,
        "0" * 80 + "x",
        "0" * 80 + "-",
    ],
)
def test_from_string_rejects_malformed_inputs(raw: str) -> None:
    with pytest.raises(InvalidBoardError):
        Board.from_string(raw)


def test_board_init_validates_shape_and_values() -> None:
    with pytest.raises(InvalidBoardError):
        Board([[0] * 9 for _ in range(8)])

    with pytest.raises(InvalidBoardError):
        Board([[0] * 8] + [[0] * 9 for _ in range(8)])

    bad_grid = [[0] * 9 for _ in range(9)]
    bad_grid[0][0] = 10
    with pytest.raises(InvalidBoardError):
        Board(bad_grid)

    bool_grid = [[0] * 9 for _ in range(9)]
    bool_grid[0][0] = True  # type: ignore[assignment]
    with pytest.raises(InvalidBoardError):
        Board(bool_grid)


def test_copy_isolation_and_mutation() -> None:
    original = Board.from_string(SAMPLE_PUZZLE)
    cloned = original.copy()
    cloned.set(0, 2, 4)

    assert original.get(0, 2) == 0
    assert cloned.get(0, 2) == 4
    assert original != cloned


def test_conflict_detection_row_col_box() -> None:
    # Conflito na linha 0 (dois '5')
    row_conflict = Board.empty()
    row_conflict.set(0, 0, 5)
    row_conflict.set(0, 8, 5)
    assert not row_conflict.is_valid()

    # Conflito na coluna 0 (dois '7')
    col_conflict = Board.empty()
    col_conflict.set(0, 0, 7)
    col_conflict.set(8, 0, 7)
    assert not col_conflict.is_valid()

    # Conflito na subgrade 3x3 superior esquerda (dois '9')
    box_conflict = Board.empty()
    box_conflict.set(0, 0, 9)
    box_conflict.set(2, 2, 9)
    assert not box_conflict.is_valid()


def test_is_complete_and_is_solved() -> None:
    puzzle = Board.from_string(SAMPLE_PUZZLE)
    assert puzzle.is_valid()
    assert not puzzle.is_complete()
    assert not puzzle.is_solved()

    solved = Board.from_string(SAMPLE_SOLUTION)
    assert solved.is_valid()
    assert solved.is_complete()
    assert solved.is_solved()

    invalid_full = Board.from_string("1" + SAMPLE_SOLUTION[1:])
    assert invalid_full.is_complete()
    assert not invalid_full.is_valid()
    assert not invalid_full.is_solved()


def test_candidates_and_box_index() -> None:
    board = Board.from_string(SAMPLE_PUZZLE)
    assert board.candidates(0, 0) == ()
    assert board.candidates(0, 2) == (1, 2, 4)
    assert box_index(0, 0) == 0
    assert box_index(4, 4) == 4
    assert box_index(8, 8) == 8
