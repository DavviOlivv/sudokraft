"""Resolvedor de Sudoku 9x9 com Backtracking simples e heurística MRV."""

import random
import time
from dataclasses import dataclass
from enum import StrEnum

from sudokraft.board import ALL_DIGITS_MASK, CELL_COUNT, GRID_SIZE, Board, box_index

_ROW_OF: tuple[int, ...] = tuple(idx // GRID_SIZE for idx in range(CELL_COUNT))
_COL_OF: tuple[int, ...] = tuple(idx % GRID_SIZE for idx in range(CELL_COUNT))
_BOX_OF: tuple[int, ...] = tuple(box_index(_ROW_OF[idx], _COL_OF[idx]) for idx in range(CELL_COUNT))


class Strategy(StrEnum):
    """Estratégia de busca utilizada pelo resolvedor."""

    NAIVE = "naive"
    MRV = "mrv"


@dataclass(frozen=True, slots=True)
class SolveResult:
    """Resultado e métricas de execução de uma tentativa de resolução."""

    strategy: Strategy
    solved: bool
    solution: Board | None
    elapsed_ms: float
    steps: int
    backtracks: int


@dataclass(frozen=True, slots=True)
class ComparisonResult:
    """Comparação de desempenho entre backtracking simples e MRV."""

    naive: SolveResult
    mrv: SolveResult

    @property
    def speedup(self) -> float | None:
        """Razão de tempo (naive / mrv). Retorna None se não resolvido ou se MRV levou 0 ms."""
        if not (self.naive.solved and self.mrv.solved) or self.mrv.elapsed_ms <= 0.0:
            return None
        return self.naive.elapsed_ms / self.mrv.elapsed_ms

    @property
    def backtrack_reduction_pct(self) -> float | None:
        """Redução percentual de retrocessos do MRV em relação ao método simples."""
        if not (self.naive.solved and self.mrv.solved) or self.naive.backtracks == 0:
            return None
        return ((self.naive.backtracks - self.mrv.backtracks) / self.naive.backtracks) * 100.0

    @property
    def step_reduction_pct(self) -> float | None:
        """Redução percentual de passos recursivos do MRV em relação ao método simples."""
        if not (self.naive.solved and self.mrv.solved) or self.naive.steps == 0:
            return None
        return ((self.naive.steps - self.mrv.steps) / self.naive.steps) * 100.0


@dataclass(slots=True)
class _SearchState:
    cells: list[int]
    row_masks: list[int]
    col_masks: list[int]
    box_masks: list[int]
    empties: list[int]
    steps: int = 0
    backtracks: int = 0


def _build_state(board: Board) -> _SearchState | None:
    cells = [0] * CELL_COUNT
    row_masks = [0] * GRID_SIZE
    col_masks = [0] * GRID_SIZE
    box_masks = [0] * GRID_SIZE
    empties: list[int] = []

    rows = board.rows()
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            idx = r * GRID_SIZE + c
            val = rows[r][c]
            cells[idx] = val
            if val == 0:
                empties.append(idx)
                continue

            bit = 1 << (val - 1)
            b = _BOX_OF[idx]
            if (row_masks[r] & bit) or (col_masks[c] & bit) or (box_masks[b] & bit):
                return None
            row_masks[r] |= bit
            col_masks[c] |= bit
            box_masks[b] |= bit

    return _SearchState(
        cells=cells,
        row_masks=row_masks,
        col_masks=col_masks,
        box_masks=box_masks,
        empties=empties,
    )


def _state_to_board(state: _SearchState) -> Board:
    grid = [state.cells[i : i + GRID_SIZE] for i in range(0, CELL_COUNT, GRID_SIZE)]
    return Board(grid)


def _candidate_mask(state: _SearchState, idx: int) -> int:
    used = (
        state.row_masks[_ROW_OF[idx]]
        | state.col_masks[_COL_OF[idx]]
        | state.box_masks[_BOX_OF[idx]]
    )
    return ALL_DIGITS_MASK & ~used


def _mask_to_bits(mask: int) -> list[int]:
    bits: list[int] = []
    while mask:
        lsb = mask & -mask
        bits.append(lsb)
        mask ^= lsb
    return bits


def _solve_naive(state: _SearchState, pos: int) -> bool:
    state.steps += 1
    if pos == len(state.empties):
        return True

    idx = state.empties[pos]
    r = _ROW_OF[idx]
    c = _COL_OF[idx]
    b = _BOX_OF[idx]
    mask = _candidate_mask(state, idx)

    while mask:
        lsb = mask & -mask
        mask ^= lsb

        state.cells[idx] = lsb.bit_length()
        state.row_masks[r] |= lsb
        state.col_masks[c] |= lsb
        state.box_masks[b] |= lsb

        if _solve_naive(state, pos + 1):
            return True

        state.cells[idx] = 0
        state.row_masks[r] ^= lsb
        state.col_masks[c] ^= lsb
        state.box_masks[b] ^= lsb
        state.backtracks += 1

    return False


def _select_mrv_index(state: _SearchState, pos: int) -> tuple[int, int]:
    """Encontra o índice em state.empties[pos:] com menor quantidade de candidatos."""
    empties = state.empties
    best_i = pos
    best_mask = 0
    best_count = GRID_SIZE + 1

    for i in range(pos, len(empties)):
        mask = _candidate_mask(state, empties[i])
        count = mask.bit_count()
        if count == 0:
            return i, 0
        if count < best_count:
            best_i = i
            best_mask = mask
            best_count = count
            if count == 1:
                break

    return best_i, best_mask


def _solve_mrv(state: _SearchState, pos: int) -> bool:
    state.steps += 1
    if pos == len(state.empties):
        return True

    best_i, mask = _select_mrv_index(state, pos)
    if mask == 0:
        return False

    empties = state.empties
    empties[pos], empties[best_i] = empties[best_i], empties[pos]

    idx = empties[pos]
    r = _ROW_OF[idx]
    c = _COL_OF[idx]
    b = _BOX_OF[idx]

    while mask:
        lsb = mask & -mask
        mask ^= lsb

        state.cells[idx] = lsb.bit_length()
        state.row_masks[r] |= lsb
        state.col_masks[c] |= lsb
        state.box_masks[b] |= lsb

        if _solve_mrv(state, pos + 1):
            return True

        state.cells[idx] = 0
        state.row_masks[r] ^= lsb
        state.col_masks[c] ^= lsb
        state.box_masks[b] ^= lsb
        state.backtracks += 1

    empties[pos], empties[best_i] = empties[best_i], empties[pos]
    return False


def _count_mrv(state: _SearchState, pos: int, limit: int, found: int) -> int:
    if pos == len(state.empties):
        return found + 1

    best_i, mask = _select_mrv_index(state, pos)
    if mask == 0:
        return found

    empties = state.empties
    empties[pos], empties[best_i] = empties[best_i], empties[pos]

    idx = empties[pos]
    r = _ROW_OF[idx]
    c = _COL_OF[idx]
    b = _BOX_OF[idx]

    while mask and found < limit:
        lsb = mask & -mask
        mask ^= lsb

        state.row_masks[r] |= lsb
        state.col_masks[c] |= lsb
        state.box_masks[b] |= lsb

        found = _count_mrv(state, pos + 1, limit, found)

        state.row_masks[r] ^= lsb
        state.col_masks[c] ^= lsb
        state.box_masks[b] ^= lsb

    empties[pos], empties[best_i] = empties[best_i], empties[pos]
    return found


def _fill_mrv_random(state: _SearchState, pos: int, rng: random.Random) -> bool:
    if pos == len(state.empties):
        return True

    best_i, mask = _select_mrv_index(state, pos)
    if mask == 0:
        return False

    empties = state.empties
    empties[pos], empties[best_i] = empties[best_i], empties[pos]

    idx = empties[pos]
    r = _ROW_OF[idx]
    c = _COL_OF[idx]
    b = _BOX_OF[idx]

    bits = _mask_to_bits(mask)
    rng.shuffle(bits)

    for bit in bits:
        state.cells[idx] = bit.bit_length()
        state.row_masks[r] |= bit
        state.col_masks[c] |= bit
        state.box_masks[b] |= bit

        if _fill_mrv_random(state, pos + 1, rng):
            return True

        state.cells[idx] = 0
        state.row_masks[r] ^= bit
        state.col_masks[c] ^= bit
        state.box_masks[b] ^= bit

    empties[pos], empties[best_i] = empties[best_i], empties[pos]
    return False


def solve(board: Board, strategy: Strategy = Strategy.MRV) -> SolveResult:
    """Resolve um tabuleiro de Sudoku e retorna a solução com métricas de execução."""
    start = time.perf_counter()
    state = _build_state(board)

    if state is None:
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return SolveResult(
            strategy=strategy,
            solved=False,
            solution=None,
            elapsed_ms=elapsed_ms,
            steps=0,
            backtracks=0,
        )

    solved = _solve_naive(state, 0) if strategy == Strategy.NAIVE else _solve_mrv(state, 0)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    return SolveResult(
        strategy=strategy,
        solved=solved,
        solution=_state_to_board(state) if solved else None,
        elapsed_ms=elapsed_ms,
        steps=state.steps,
        backtracks=state.backtracks,
    )


def compare(board: Board) -> ComparisonResult:
    """Resolve o tabuleiro com ambas as estratégias para comparação de desempenho."""
    return ComparisonResult(
        naive=solve(board, strategy=Strategy.NAIVE),
        mrv=solve(board, strategy=Strategy.MRV),
    )


def count_solutions(board: Board, limit: int = 2) -> int:
    """Conta quantas soluções o tabuleiro possui até o limite informado."""
    if limit < 1:
        raise ValueError(f"limit deve ser >= 1, recebeu {limit}")

    state = _build_state(board)
    if state is None:
        return 0
    return _count_mrv(state, 0, limit, 0)


def generate_solved_board(rng: random.Random) -> Board:
    """Gera um tabuleiro 9x9 completo e válido com ordem aleatória."""
    state = _build_state(Board.empty())
    if state is None or not _fill_mrv_random(state, 0, rng):
        raise RuntimeError("Falha inesperada ao gerar tabuleiro completo")
    return _state_to_board(state)
