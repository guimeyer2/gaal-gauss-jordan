"""
Método de Gauss-Jordan para resolver sistemas lineares A·x = B.

Entrada:  A (m x n) e B (m x 1)
Saída:    classificação do sistema (SPD / SPI / SI), conjunto solução
          e o passo a passo de todas as operações elementares.

Usamos frações exatas (fractions.Fraction) para evitar erros de
arredondamento: 1/3 continua sendo 1/3, e não 0.3333333.
"""

from fractions import Fraction
from dataclasses import dataclass, field


# ----------------------------------------------------------------------
# Estruturas de dados
# ----------------------------------------------------------------------

@dataclass
class Passo:
    """Um passo do algoritmo: a operação feita e a matriz resultante."""
    descricao: str          # ex.: "L2 ← L2 − 3·L1"
    matriz: list            # cópia da matriz aumentada após a operação
    pivo: tuple = None      # (linha, coluna) do pivô em destaque, se houver


@dataclass
class Resultado:
    classificacao: str      # "SPD", "SPI" ou "SI"
    descricao: str          # texto explicando a classificação
    solucao: list = None    # SPD: valores de x1..xn
    parametrica: list = None  # SPI: expressão de cada variável
    livres: list = None     # SPI: índices das variáveis livres
    passos: list = field(default_factory=list)
    posto_a: int = 0
    posto_ab: int = 0


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------

def para_fracao(valor) -> Fraction:
    """Converte '2', '-1.5', '3/4', 2, 0.5 ... em Fraction."""
    if isinstance(valor, Fraction):
        return valor
    texto = str(valor).strip().replace(",", ".")
    if texto == "":
        return Fraction(0)
    return Fraction(texto).limit_denominator(10**9)


def fmt(x: Fraction) -> str:
    """Formata uma fração: 3 → '3', 1/2 → '1/2'."""
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def copiar(M):
    return [linha[:] for linha in M]


# ----------------------------------------------------------------------
# Algoritmo principal
# ----------------------------------------------------------------------

def gauss_jordan(A, B) -> Resultado:
    m = len(A)
    if m == 0:
        raise ValueError("A matriz A não pode ser vazia.")
    n = len(A[0])
    if any(len(linha) != n for linha in A):
        raise ValueError("Todas as linhas de A devem ter o mesmo tamanho.")
    if len(B) != m:
        raise ValueError("B deve ter o mesmo número de linhas que A (m x 1).")

    # 1) Monta a matriz aumentada [A | B]
    M = [[para_fracao(v) for v in A[i]] + [para_fracao(B[i])] for i in range(m)]
    passos = [Passo("Matriz aumentada inicial [A | B]", copiar(M))]

    linha_pivo = 0
    colunas_pivo = []

    # 2) Percorre cada coluna de A procurando um pivô
    for col in range(n):
        if linha_pivo >= m:
            break

        # 2a) Procura uma linha (da atual para baixo) com elemento ≠ 0 nesta coluna
        candidata = next((i for i in range(linha_pivo, m) if M[i][col] != 0), None)
        if candidata is None:
            continue  # coluna sem pivô → variável livre

        # 2b) Troca de linhas, se necessário
        if candidata != linha_pivo:
            M[linha_pivo], M[candidata] = M[candidata], M[linha_pivo]
            passos.append(Passo(f"L{linha_pivo+1} ↔ L{candidata+1}  (trocar linhas para obter pivô ≠ 0)",
                                copiar(M), (linha_pivo, col)))

        # 2c) Normaliza: transforma o pivô em 1
        pivo = M[linha_pivo][col]
        if pivo != 1:
            M[linha_pivo] = [v / pivo for v in M[linha_pivo]]
            passos.append(Passo(f"L{linha_pivo+1} ← L{linha_pivo+1} ÷ ({fmt(pivo)})  (tornar o pivô igual a 1)",
                                copiar(M), (linha_pivo, col)))

        # 2d) Zera todos os outros elementos da coluna (acima E abaixo) — isto é o "Jordan"
        for i in range(m):
            if i != linha_pivo and M[i][col] != 0:
                fator = M[i][col]
                M[i] = [M[i][k] - fator * M[linha_pivo][k] for k in range(n + 1)]
                sinal = "−" if fator > 0 else "+"
                passos.append(Passo(f"L{i+1} ← L{i+1} {sinal} ({fmt(abs(fator))})·L{linha_pivo+1}  (zerar a coluna {col+1})",
                                    copiar(M), (linha_pivo, col)))

        colunas_pivo.append(col)
        linha_pivo += 1

    passos.append(Passo("Forma escalonada reduzida por linhas (final)", copiar(M)))

    # 3) Análise: posto de A e posto de [A|B]
    posto_a = len(colunas_pivo)
    inconsistente = any(all(M[i][k] == 0 for k in range(n)) and M[i][n] != 0 for i in range(m))
    posto_ab = posto_a + (1 if inconsistente else 0)

    if inconsistente:
        return Resultado("SI", "Sistema Impossível: existe uma linha do tipo [0 0 … 0 | c] com c ≠ 0, "
                               "ou seja, 0 = c (absurdo). posto(A) < posto([A|B]).",
                         passos=passos, posto_a=posto_a, posto_ab=posto_ab)

    if posto_a == n:
        sol = [Fraction(0)] * n
        for r, c in enumerate(colunas_pivo):
            sol[c] = M[r][n]
        return Resultado("SPD", "Sistema Possível e Determinado: posto(A) = posto([A|B]) = n, "
                                "logo existe uma única solução.",
                         solucao=sol, passos=passos, posto_a=posto_a, posto_ab=posto_ab)

    # SPI: escreve cada variável básica em função das livres
    livres = [c for c in range(n) if c not in colunas_pivo]
    expr = [None] * n
    for c in livres:
        expr[c] = f"x{c+1}"  # variável livre: assume qualquer valor real
    for r, c in enumerate(colunas_pivo):
        termos = [fmt(M[r][n])] if M[r][n] != 0 else []
        for f in livres:
            coef = -M[r][f]
            if coef == 0:
                continue
            s = "-" if coef < 0 else "+"
            a = abs(coef)
            termo = f"x{f+1}" if a == 1 else f"{fmt(a)}·x{f+1}"
            termos.append(f"{s} {termo}" if termos else (f"-{termo}" if s == "-" else termo))
        expr[c] = " ".join(termos) if termos else "0"

    return Resultado("SPI", f"Sistema Possível e Indeterminado: posto(A) = posto([A|B]) = {posto_a} < n = {n}. "
                            f"Há {len(livres)} variável(is) livre(s), logo infinitas soluções.",
                     parametrica=expr, livres=livres, passos=passos,
                     posto_a=posto_a, posto_ab=posto_ab)


def conjunto_solucao(res: Resultado, n: int) -> str:
    """Texto do conjunto solução S."""
    if res.classificacao == "SI":
        return "S = ∅"
    if res.classificacao == "SPD":
        return "S = { (" + ", ".join(fmt(v) for v in res.solucao) + ") }"
    livres = ", ".join(f"x{c+1}" for c in res.livres)
    return "S = { (" + ", ".join(res.parametrica) + f") | {livres} ∈ ℝ }}"


# ----------------------------------------------------------------------
# Uso pelo terminal (sem interface)
# ----------------------------------------------------------------------

if __name__ == "__main__":
    A = [[2, 1, -1], [-3, -1, 2], [-2, 1, 2]]
    B = [8, -11, -3]
    r = gauss_jordan(A, B)
    for i, p in enumerate(r.passos):
        print(f"\nPasso {i}: {p.descricao}")
        for linha in p.matriz:
            print("  [" + "  ".join(f"{fmt(v):>6}" for v in linha[:-1]) + "  |" + f"{fmt(linha[-1]):>6} ]")
    print("\n" + r.classificacao, "-", r.descricao)
    print(conjunto_solucao(r, len(A[0])))
