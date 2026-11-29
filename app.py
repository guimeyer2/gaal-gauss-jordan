"""
Interface gráfica (Streamlit) para o método de Gauss-Jordan.
Rodar com:  streamlit run app.py
"""

import pandas as pd
import streamlit as st

from gauss_jordan import gauss_jordan, conjunto_solucao, fmt

st.set_page_config(page_title="Gauss-Jordan | GAAL", page_icon="🧮", layout="wide")

st.markdown("""
<style>
.big-title {font-size: 2.4rem; font-weight: 800; margin-bottom: 0;}
.subtitle {color: #888; margin-top: 0;}
.card {padding: 1.1rem 1.4rem; border-radius: 14px; margin: .6rem 0; font-size: 1.15rem;}
.spd {background: rgba(46,160,67,.15); border-left: 6px solid #2ea043;}
.spi {background: rgba(210,153,34,.15); border-left: 6px solid #d29922;}
.si  {background: rgba(248,81,73,.15); border-left: 6px solid #f85149;}
.sol {font-family: 'Courier New', monospace; font-size: 1.3rem; font-weight: 700;}
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="big-title">🧮 Método de Gauss-Jordan</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Resolução de sistemas lineares A·x = B — Geometria Analítica e Álgebra Linear</p>',
            unsafe_allow_html=True)

EXEMPLOS = {
    "Personalizado": None,
    "SPD (solução única)": ([[2, 1, -1], [-3, -1, 2], [-2, 1, 2]], [8, -11, -3]),
    "SPI (infinitas soluções)": ([[1, 2, -1], [2, 4, -2], [1, 1, 1]], [3, 6, 2]),
    "SI (sem solução)": ([[1, 1], [2, 2]], [3, 7]),
    "Retangular 2x4": ([[1, 2, 0, 3], [0, 0, 1, -1]], [5, 2]),
}

# ---------------- Barra lateral: dimensões ----------------
with st.sidebar:
    st.header("⚙️ Configuração")
    exemplo = st.selectbox("Carregar exemplo", list(EXEMPLOS))
    if EXEMPLOS[exemplo]:
        A0, B0 = EXEMPLOS[exemplo]
        m, n = len(A0), len(A0[0])
    else:
        m = st.number_input("m (equações / linhas)", 1, 8, 3)
        n = st.number_input("n (incógnitas / colunas)", 1, 8, 3)
        A0 = [[0] * n for _ in range(m)]
        B0 = [0] * m
    mostrar_passos = st.toggle("Mostrar passo a passo", value=True)
    st.caption("Aceita inteiros, decimais (1.5) e frações (3/4).")

# ---------------- Entrada das matrizes ----------------
colA, colB = st.columns([n, 1.3])
with colA:
    st.subheader(f"Matriz A ({m}×{n})")
    dfA = pd.DataFrame([[str(v) for v in l] for l in A0], columns=[f"x{j+1}" for j in range(n)],
                       index=[f"L{i+1}" for i in range(m)])
    A_edit = st.data_editor(dfA, key=f"A_{exemplo}_{m}_{n}", use_container_width=True)
with colB:
    st.subheader(f"B ({m}×1)")
    dfB = pd.DataFrame({"b": [str(v) for v in B0]}, index=[f"L{i+1}" for i in range(m)])
    B_edit = st.data_editor(dfB, key=f"B_{exemplo}_{m}", use_container_width=True)


def tabela(M, pivo=None):
    """Transforma a matriz aumentada em DataFrame estilizado, destacando o pivô."""
    cols = [f"x{j+1}" for j in range(n)] + ["| b"]
    df = pd.DataFrame([[fmt(v) for v in l] for l in M], columns=cols, index=[f"L{i+1}" for i in range(len(M))])

    def estilo(_):
        s = pd.DataFrame("", index=df.index, columns=df.columns)
        s["| b"] = "background-color: rgba(100,140,255,.12); font-weight:600"
        if pivo:
            s.iloc[pivo[0], pivo[1]] = "background-color: #2f81f7; color: white; font-weight: 800"
        return s
    return df.style.apply(estilo, axis=None)


def sistema_latex(A, B):
    linhas = []
    for i in range(len(A)):
        termos = []
        for j, a in enumerate(A[i]):
            if a == 0:
                continue
            s = "-" if a < 0 else ("+" if termos else "")
            c = "" if abs(a) == 1 else fmt(abs(a))
            termos.append(f"{s} {c}x_{{{j+1}}}")
        linhas.append(("".join(termos) or "0") + f" = {fmt(B[i])}")
    return r"\begin{cases}" + r" \\ ".join(linhas) + r"\end{cases}"


# ---------------- Resolver ----------------
if st.button("▶ Resolver", type="primary", use_container_width=True):
    try:
        from gauss_jordan import para_fracao
        A = [[para_fracao(v) for v in linha] for linha in A_edit.values.tolist()]
        B = [para_fracao(v) for v in B_edit["b"].tolist()]
        res = gauss_jordan(A, B)
    except Exception as e:
        st.error(f"Entrada inválida: {e}")
        st.stop()

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("📝 Sistema linear")
        st.latex(sistema_latex(A, B))
    with c2:
        st.subheader("📊 Classificação")
        st.markdown(f'<div class="card {res.classificacao.lower()}"><b>{res.classificacao}</b> — {res.descricao}</div>',
                    unsafe_allow_html=True)
        st.caption(f"posto(A) = {res.posto_a}  ·  posto([A|B]) = {res.posto_ab}  ·  n = {n}")

    st.subheader("✅ Conjunto solução")
    st.markdown(f'<div class="card {res.classificacao.lower()} sol">{conjunto_solucao(res, n)}</div>',
                unsafe_allow_html=True)

    if mostrar_passos:
        st.subheader(f"🔎 Passo a passo ({len(res.passos)} etapas)")
        st.caption("O pivô usado em cada operação está destacado em azul.")
        for i, p in enumerate(res.passos):
            with st.expander(f"Passo {i}: {p.descricao}", expanded=(i == 0 or i == len(res.passos) - 1)):
                st.dataframe(tabela(p.matriz, p.pivo), use_container_width=True)
