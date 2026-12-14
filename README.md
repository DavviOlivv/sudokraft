# sudokraft

Resolvedor e gerador de Sudoku 9x9 em **Python 3.12+** com Backtracking, heurística **MRV** (*Minimum Remaining Values* / poda de candidatos) e medição comparativa de desempenho — construído **100% com a biblioteca padrão do Python** (zero dependências externas em runtime).

---

## Destaques

- **Núcleo puro desacoplado da CLI**: toda a lógica de representação, validação, resolução, geração e benchmark reside em `src/sudokraft/`, retornando dataclasses tipadas sem nenhum `print` ou efeito colateral de terminal.
- **Comparação direta de algoritmos**: confronta Backtracking simples (ordem fixa) contra Backtracking com heurística MRV + poda antecipada (*dead-end pruning*) e *naked singles*.
- **Operações em $O(1)$ com bitmasks**: restrições de linhas, colunas e subgrades 3x3 são mantidas como máscaras de 9 bits (`int.bit_count()`).
- **Gerador com unicidade garantida**: gera puzzles nos níveis `easy`, `medium` e `hard` removendo pistas apenas quando a solução continua sendo comprovadamente única (`count_solutions(..., limit=2) == 1`).
- **Qualidade estrita**: validado com `ruff`, `mypy --strict` e suíte de testes em `pytest`.

---

## Como Funciona o Backtracking com MRV

### 1. Backtracking Simples (`naive`)
Seleciona sempre a **primeira célula vazia** em ordem de leitura (linha por linha) e testa dígitos válidos de `1` a `9`. Quando uma escolha leva a um beco sem saída mais adiante, desfaz a atribuição (**retrocesso / backtrack**) e tenta o próximo dígito. Como escolhe células com muitos candidatos logo no início, o fator de ramificação cresce rapidamente.

### 2. Backtracking com Heurística MRV (`mrv`)
A cada passo recursivo, inspeciona as células vazias restantes e escolhe aquela com o **menor número de candidatos válidos**:

1. **Poda imediata (*dead-end pruning*)**: se qualquer célula vazia possuir `0` candidatos válidos, o ramo atual já é impossível — a busca aborta na hora sem explorar outras células.
2. ***Naked single* (1 candidato)**: ao encontrar uma célula com apenas `1` candidato possível, a varredura para imediatamente e preenche essa célula determinística.
3. **Menor fator de ramificação**: mesmo quando não há *naked singles*, escolher primeiro células com 2 candidatos em vez de 7 ou 8 reduz exponencialmente a árvore de busca.

Internamente, o estado das linhas, colunas e subgrades 3x3 usa inteiros de 9 bits, permitindo calcular os candidatos de qualquer célula com apenas uma operação bitwise (`~(row_mask | col_mask | box_mask) & 0x1FF`).

---

## Arquitetura e Estrutura de Pastas

```text
sudokraft/
├── pyproject.toml              # Configuração uv, entrypoint CLI, ruff, mypy (strict) e pytest
├── README.md
├── src/
│   └── sudokraft/
│       ├── __init__.py         # API pública
│       ├── __main__.py         # Execução via `python -m sudokraft`
│       ├── board.py            # Tabuleiro 9x9, validação de regras e strings de 81 caracteres
│       ├── solver.py           # Resolvedor naive vs. MRV, SolveResult, ComparisonResult e contagem
│       ├── generator.py        # Gerador com unicidade garantida (easy, medium, hard)
│       ├── benchmark.py        # Suíte interna com 9 tabuleiros curados e agregação de métricas
│       ├── formatting.py       # Renderização ASCII de tabuleiros e tabelas
│       └── cli.py              # CLI em argparse (solve, generate, benchmark)
└── tests/
    ├── test_board.py
    ├── test_solver.py
    ├── test_generator.py
    ├── test_benchmark.py
    └── test_cli.py
```

---

## Instalação e Configuração

Requer **Python 3.12+** e [`uv`](https://docs.astral.sh/uv/).

```bash
# Clonar o repositório e sincronizar o ambiente virtual (inclui pytest, ruff e mypy)
uv sync
```

---

## Exemplos de Uso (CLI)

### 1. Resolver um tabuleiro (`solve`)

Aceita uma string de 81 caracteres usando `0` ou `.` para células vazias:

```bash
uv run sudokraft solve 500000048080670000091500200000000000706000800050000076000800001047020003800900004 --compare
```

Saída:

```text
+-------+-------+-------+
| 5 7 3 | 2 1 9 | 6 4 8 |
| 2 8 4 | 6 7 3 | 1 5 9 |
| 6 9 1 | 5 8 4 | 2 3 7 |
+-------+-------+-------+
| 4 2 9 | 7 6 8 | 3 1 5 |
| 7 3 6 | 4 5 1 | 8 9 2 |
| 1 5 8 | 3 9 2 | 4 7 6 |
+-------+-------+-------+
| 3 6 5 | 8 4 7 | 9 2 1 |
| 9 4 7 | 1 2 6 | 5 8 3 |
| 8 1 2 | 9 3 5 | 7 6 4 |
+-------+-------+-------+

Comparação de Desempenho (Naive vs. MRV)
----------------------------------------------------------
Métrica              |          Naive |            MRV
----------------------------------------------------------
Tempo (ms)           |        160.174 |          0.845
Passos recursivos    |         326737 |            376
Retrocessos          |         326680 |            319
----------------------------------------------------------
Speedup (tempo):        189.64x
Redução de passos:      99.9%
Redução de retrocessos: 99.9%
```

Também é possível resolver usando uma única estratégia (`mrv` por padrão, ou `naive`; `--compare` e `--strategy` são mutuamente exclusivos):

```bash
uv run sudokraft solve 530070000600195000098000060800060003400803001700020006060000280000419005000080079 --strategy mrv
```

### 2. Gerar um novo tabuleiro (`generate`)

Gera um tabuleiro válido com solução única garantida (`easy`: ~40 pistas, `medium`: ~31 pistas, `hard`: ~25 pistas) e suporta `--seed` para reprodutibilidade:

```bash
uv run sudokraft generate --difficulty medium --seed 42
```

Saída:

```text
+-------+-------+-------+
| . 9 . | . . . | 6 5 7 |
| . 6 5 | . . 4 | . . 1 |
| 1 2 7 | 5 . . | . . . |
+-------+-------+-------+
| 2 . 6 | . 4 3 | . 7 . |
| . . . | . . 5 | . . . |
| . 1 . | 6 8 . | . . . |
+-------+-------+-------+
| 8 . . | . . 6 | . . . |
| 6 . 1 | 7 5 . | 9 3 . |
| . . . | 8 . . | 4 . . |
+-------+-------+-------+

Dificuldade: medium
Pistas:      31/81 (removidas: 50)
String 81:   090000657065004001127500000206043070000005000010680000800006000601750930000800400
```

### 3. Executar a suíte de benchmark (`benchmark`)

```bash
uv run sudokraft benchmark
```

---

## Tabela de Benchmark

Resultado obtido via `uv run sudokraft benchmark` (Python 3.15.3 em Linux x86_64):

| Caso | Dificuldade | Naive (ms) | MRV (ms) | Retrocessos Naive | Retrocessos MRV | Speedup | Redução de Retrocessos |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `easy-1` | `easy` | 2.184 | 0.103 | 4,157 | 0 | 21.28x | 100.0% |
| `easy-2` | `easy` | 0.124 | 0.192 | 151 | 0 | 0.64x | 100.0% |
| `easy-3` | `easy` | 0.138 | 0.112 | 243 | 10 | 1.23x | 95.9% |
| `medium-1` | `medium` | 8.758 | 0.351 | 18,969 | 134 | 24.96x | 99.3% |
| `medium-2` | `medium` | 0.769 | 0.175 | 1,631 | 47 | 4.40x | 97.1% |
| `medium-3` | `medium` | 13.772 | 0.559 | 28,604 | 211 | 24.62x | 99.3% |
| `hard-1` | `hard` | 158.870 | 0.847 | 326,680 | 319 | 187.50x | 99.9% |
| `hard-2` | `hard` | 104.328 | 0.237 | 216,200 | 53 | 440.36x | 100.0% |
| `hard-3` | `hard` | 152.338 | 0.710 | 323,841 | 200 | 214.55x | 99.9% |
| **TOTAL** | — | **441.282** | **3.287** | **920,476** | **974** | **134.26x** | **99.9%** |

> Nota: Em tabuleiros muito fáceis (`easy-2`), o custo fixo da varredura MRV pode empatar com a busca linear no tempo total, mas mesmo assim elimina 100% dos retrocessos. À medida que a dificuldade cresce, a heurística MRV reduz centenas de milhares de retrocessos para algumas dezenas ou centenas, alcançando ganhos superiores a **400x**.

---

## Desenvolvimento e Verificação

```bash
# Lint e formatação
uv run ruff check .
uv run ruff format --check .

# Checagem estrita de tipos
uv run mypy src

# Testes automatizados
uv run pytest -v
```
