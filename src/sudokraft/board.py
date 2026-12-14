"""Representação e validação de tabuleiros de Sudoku 9x9."""

from collections.abc import Sequence
from typing import Literal, Self

GRID_SIZE = 9
BOX_SIZE = 3
CELL_COUNT = GRID_SIZE * GRID_SIZE
ALL_DIGITS_MASK = 0x1FF

_VALID_INPUT_CHARS = frozenset("0123456789.")

type CellCoord = tuple[int, int]
type Grid = Sequence[Sequence[int]]
type FrozenGrid = tuple[tuple[int, ...], ...]
type EmptyChar = Literal["0", "."]


class InvalidBoardError(ValueError):
    """Erro lançado quando um tabuleiro ou string de entrada é inválido."""


def box_index(row: int, col: int) -> int:
    """Retorna o índice da subgrade 3x3 (0 a 8) para a coordenada dada."""
    return (row // BOX_SIZE) * BOX_SIZE + (col // BOX_SIZE)


def _validate_coord(row: int, col: int) -> None:
    if not (0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE):
        raise IndexError(f"Coordenada fora dos limites 9x9: ({row}, {col})")


def _validate_value(value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or not (0 <= value <= GRID_SIZE):
        raise InvalidBoardError(f"Valor de célula inválido: {value!r} (esperado inteiro de 0 a 9)")


class Board:
    """Representa um tabuleiro de Sudoku 9x9 com 0 indicando células vazias."""

    __slots__ = ("_grid",)

    def __init__(self, grid: Grid) -> None:
        if len(grid) != GRID_SIZE:
            raise InvalidBoardError(f"Tabuleiro deve ter {GRID_SIZE} linhas, recebeu {len(grid)}")

        normalized: list[list[int]] = []
        for row_idx, row in enumerate(grid):
            if len(row) != GRID_SIZE:
                raise InvalidBoardError(
                    f"Linha {row_idx} deve ter {GRID_SIZE} colunas, recebeu {len(row)}"
                )
            normalized_row: list[int] = []
            for value in row:
                _validate_value(value)
                normalized_row.append(value)
            normalized.append(normalized_row)

        self._grid: list[list[int]] = normalized

    @classmethod
    def empty(cls) -> Self:
        """Cria um tabuleiro 9x9 totalmente vazio."""
        return cls([[0] * GRID_SIZE for _ in range(GRID_SIZE)])

    @classmethod
    def from_string(cls, raw: str) -> Self:
        """Constrói um tabuleiro a partir de uma string de 81 caracteres ('0' ou '.' para vazio)."""
        cleaned = raw.strip()
        if len(cleaned) != CELL_COUNT:
            raise InvalidBoardError(
                f"String de tabuleiro deve ter exatamente {CELL_COUNT} caracteres, "
                f"recebeu {len(cleaned)}"
            )

        invalid_chars = sorted({ch for ch in cleaned if ch not in _VALID_INPUT_CHARS})
        if invalid_chars:
            raise InvalidBoardError(
                f"Caracteres inválidos na string de tabuleiro: {', '.join(invalid_chars)}"
            )

        values = [0 if ch == "." else int(ch) for ch in cleaned]
        grid = [values[i : i + GRID_SIZE] for i in range(0, CELL_COUNT, GRID_SIZE)]
        return cls(grid)

    def to_string(self, empty_char: EmptyChar = "0") -> str:
        """Exporta o tabuleiro para uma string de 81 caracteres."""
        if empty_char not in {"0", "."}:
            raise ValueError(f"empty_char inválido: {empty_char!r} (use '0' ou '.')")

        return "".join(empty_char if val == 0 else str(val) for row in self._grid for val in row)

    def copy(self) -> Self:
        """Retorna uma cópia independente do tabuleiro."""
        return type(self)(self._grid)

    def get(self, row: int, col: int) -> int:
        """Retorna o valor da célula (0 para vazia, 1..9 para preenchida)."""
        _validate_coord(row, col)
        return self._grid[row][col]

    def set(self, row: int, col: int, value: int) -> None:
        """Define o valor de uma célula (0 para limpar, 1..9 para preencher)."""
        _validate_coord(row, col)
        _validate_value(value)
        self._grid[row][col] = value

    def rows(self) -> FrozenGrid:
        """Retorna uma visão imutável das 9 linhas do tabuleiro."""
        return tuple(tuple(row) for row in self._grid)

    def clue_count(self) -> int:
        """Retorna a quantidade de células preenchidas no tabuleiro."""
        return sum(1 for row in self._grid for val in row if val != 0)

    def empty_cells(self) -> list[CellCoord]:
        """Lista as coordenadas (linha, coluna) de todas as células vazias."""
        return [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE) if self._grid[r][c] == 0]

    def is_valid(self) -> bool:
        """Verifica se não há dígitos repetidos em nenhuma linha, coluna ou subgrade 3x3."""
        row_masks = [0] * GRID_SIZE
        col_masks = [0] * GRID_SIZE
        box_masks = [0] * GRID_SIZE

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                val = self._grid[r][c]
                if val == 0:
                    continue
                bit = 1 << (val - 1)
                b = box_index(r, c)
                if (row_masks[r] & bit) or (col_masks[c] & bit) or (box_masks[b] & bit):
                    return False
                row_masks[r] |= bit
                col_masks[c] |= bit
                box_masks[b] |= bit

        return True

    def is_complete(self) -> bool:
        """Retorna True se todas as 81 células estiverem preenchidas."""
        return all(val != 0 for row in self._grid for val in row)

    def is_solved(self) -> bool:
        """Retorna True se o tabuleiro estiver completo e obedecer todas as regras."""
        return self.is_complete() and self.is_valid()

    def candidates(self, row: int, col: int) -> tuple[int, ...]:
        """Retorna os dígitos válidos (1..9) para uma célula vazia, ou () se já preenchida."""
        _validate_coord(row, col)
        if self._grid[row][col] != 0:
            return ()

        used = 0
        for c in range(GRID_SIZE):
            val = self._grid[row][c]
            if val != 0:
                used |= 1 << (val - 1)

        for r in range(GRID_SIZE):
            val = self._grid[r][col]
            if val != 0:
                used |= 1 << (val - 1)

        box_row_start = (row // BOX_SIZE) * BOX_SIZE
        box_col_start = (col // BOX_SIZE) * BOX_SIZE
        for r in range(box_row_start, box_row_start + BOX_SIZE):
            for c in range(box_col_start, box_col_start + BOX_SIZE):
                val = self._grid[r][c]
                if val != 0:
                    used |= 1 << (val - 1)

        available = ALL_DIGITS_MASK & ~used
        return tuple(d for d in range(1, GRID_SIZE + 1) if available & (1 << (d - 1)))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Board):
            return NotImplemented
        return self._grid == other._grid

    def __repr__(self) -> str:
        return f"Board.from_string({self.to_string()!r})"
