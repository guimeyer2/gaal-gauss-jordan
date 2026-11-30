# 🧮 Método de Gauss-Jordan — Trabalho de GAAL

Resolve sistemas lineares **A·x = B** pelo método de Gauss-Jordan.

- **Entrada:** matriz `A` (m×n) e matriz `B` (m×1)
- **Saída:** o sistema linear (SL), sua classificação (**SPD**, **SPI** ou **SI**) e o **conjunto solução**
- **Extra:** passo a passo de todas as operações elementares, com o pivô destacado

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python desktop.py                # abre o programa numa janela própria
```

Alternativa: `streamlit run app.py` abre a mesma interface no navegador.

Também dá para rodar só no terminal: `python gauss_jordan.py` · Testes: `pytest`

## Estrutura

| Arquivo | O que faz |
|---|---|
| `gauss_jordan.py` | O algoritmo em si (sem interface). **É o arquivo para estudar.** |
| `app.py` | Interface gráfica em Streamlit |
| `desktop.py` | Abre a interface numa janela nativa (pywebview) |
| `test_gauss_jordan.py` | Testes com um exemplo de cada tipo de sistema |

## Como o algoritmo funciona

1. Monta a **matriz aumentada** `[A | B]`.
2. Para cada coluna, procura um **pivô** (elemento ≠ 0) da linha atual para baixo.
   - Se não achar, a coluna é de uma **variável livre** e passamos para a próxima.
3. Se o pivô estiver em outra linha, **troca as linhas** (`Li ↔ Lj`).
4. **Divide a linha** pelo pivô, para ele virar 1 (`Li ← Li ÷ p`).
5. **Zera todos os outros elementos da coluna**, acima e abaixo (`Lk ← Lk − c·Li`).
   É isso que diferencia Gauss-Jordan de Gauss: em Gauss só zeramos abaixo e depois fazemos retrosubstituição;
   em Gauss-Jordan chegamos à **forma escalonada reduzida** e a resposta sai direto.
6. Classifica o sistema pelo **posto** (Teorema de Rouché-Capelli):
   - linha `[0 0 … 0 | c]` com `c ≠ 0` → **SI** (Impossível), `S = ∅`
   - `posto(A) = posto([A|B]) = n` → **SPD** (Determinado), solução única
   - `posto(A) = posto([A|B]) < n` → **SPI** (Indeterminado), infinitas soluções com `n − posto` variáveis livres

Usamos `Fraction` do Python para trabalhar com **frações exatas** (sem erro de arredondamento).

## Subir para o GitHub

```bash
gh repo create gaal-gauss-jordan --public --source=. --push
```
(ou crie o repositório no site e rode `git remote add origin <url>` + `git push -u origin main`)
