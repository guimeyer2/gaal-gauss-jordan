from fractions import Fraction as F
from gauss_jordan import gauss_jordan, conjunto_solucao


def test_spd():
    r = gauss_jordan([[2, 1, -1], [-3, -1, 2], [-2, 1, 2]], [8, -11, -3])
    assert r.classificacao == "SPD"
    assert r.solucao == [2, 3, -1]


def test_spd_fracao():
    r = gauss_jordan([[3, 0], [0, 2]], [1, 1])
    assert r.solucao == [F(1, 3), F(1, 2)]


def test_spi():
    r = gauss_jordan([[1, 2, -1], [2, 4, -2], [1, 1, 1]], [3, 6, 2])
    assert r.classificacao == "SPI"
    assert r.livres == [2]


def test_si():
    r = gauss_jordan([[1, 1], [2, 2]], [3, 7])
    assert r.classificacao == "SI"
    assert conjunto_solucao(r, 2) == "S = ∅"


def test_retangular():
    r = gauss_jordan([[1, 2, 0, 3], [0, 0, 1, -1]], [5, 2])
    assert r.classificacao == "SPI"
    assert r.livres == [1, 3]
