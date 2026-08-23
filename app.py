"""ENEM Nota Simulator — projeta faixas de nota por acertos + pesos UFPE.

Baseado nos microdados oficiais do ENEM 2025 (INEP) e nas Resoluções
CEPE nº 12/2025 e 18/2025 da UFPE (SiSU 2026).
"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent

# ──────────────────────────────────────────────
# Carrega dados
# ──────────────────────────────────────────────
@st.cache_resource
def load_tri():
    return json.loads((ROOT / "data" / "tri_2025.json").read_text(encoding="utf-8"))

@st.cache_resource
def load_ufpe():
    return json.loads((ROOT / "data" / "ufpe_pesos.json").read_text(encoding="utf-8"))

TRI = load_tri()
UFPE = load_ufpe()

AREAS = ["Ciências da Natureza", "Ciências Humanas", "Linguagens e Códigos", "Matemática"]
PESO_KEYS = {"red": "Redação", "nat": "Ciências da Natureza", "hum": "Ciências Humanas",
             "ling": "Linguagens e Códigos", "mat": "Matemática"}

st.set_page_config(page_title="Simulador de Nota ENEM", page_icon="🎯", layout="centered")

st.title("🎯 Simulador de Nota ENEM — Faixas por Acertos")
st.caption("Projeção baseada nos microdados do ENEM 2025 (INEP) e pesos oficiais UFPE SiSU 2026 (Resolução CEPE 12/2025 e 18/2025).")

# ──────────────────────────────────────────────
# Seleção de curso UFPE
# ──────────────────────────────────────────────
st.sidebar.header("🎓 Curso (UFPE)")
cursos = sorted(set(f"{v['curso']} — {v['campus']}" for v in UFPE.values()))
curso_sel = st.sidebar.selectbox("Selecione o curso", cursos, index=0)

# encontrar os pesos do curso selecionado (caso haja duplicatas por campus)
curso_key = None
for k, v in UFPE.items():
    if f"{v['curso']} — {v['campus']}" == curso_sel:
        curso_key = k
        break
curso_info = UFPE[curso_key]
pesos = curso_info["pesos"]
minimas = curso_info["minimas"]

st.sidebar.markdown("---")
st.sidebar.markdown("#### Pesos do curso selecionado")
for ab, nome in PESO_KEYS.items():
    p = pesos.get(ab, 0)
    mn = minimas.get(ab, 0)
    st.sidebar.markdown(f"**{nome}:** peso **{p:g}** · mín. {mn}")

# ──────────────────────────────────────────────
# Entrada de notas/acertos
# ──────────────────────────────────────────────
st.header("📝 Nota da Redação")
nota_redacao = st.slider("Nota da Redação (0–1000)", 0, 1000, 900, step=10)

st.header("✅ Acertos por área (0–45)")
st.caption("Cada prova objetiva do ENEM tem 45 questões.")

acertos = {}
acertos["Ciências da Natureza"] = st.slider("Ciências da Natureza (CN)", 0, 45, 32)
acertos["Ciências Humanas"] = st.slider("Ciências Humanas (CH)", 0, 45, 31)
acertos["Linguagens e Códigos"] = st.slider("Linguagens e Códigos (LC)", 0, 45, 37)
acertos["Matemática"] = st.slider("Matemática (MT)", 0, 45, 34)

# ──────────────────────────────────────────────
# Cálculo
# ──────────────────────────────────────────────
def faixa_nota(area, n):
    """Retorna dict com min/p25/med/p75/max para n acertos na área, ou None."""
    data = TRI.get(area, {})
    return data.get(str(n))

# Cenários: mediana, p25, p75, pior, melhor
cenarios = {
    "Pior caso": "min",
    "Realista (p25)": "p25",
    "Realista (mediana)": "med",
    "Realista (p75)": "p75",
    "Melhor caso": "max",
}

def nota_final(stat):
    soma_num = pesos.get("red", 0) * nota_redacao
    soma_den = pesos.get("red", 0)
    valid = True
    detalhes = {}
    for area in AREAS:
        f = faixa_nota(area, acertos[area])
        p = pesos.get("nat" if area == "Ciências da Natureza"
                      else "hum" if area == "Ciências Humanas"
                      else "ling" if area == "Linguagens e Códigos"
                      else "mat", 0)
        if f and stat in f and p:
            nota = f[stat]
            soma_num += p * nota
            soma_den += p
            detalhes[area] = nota
        else:
            valid = False
    if not valid or soma_den == 0:
        return None, detalhes
    return soma_num / soma_den, detalhes

# Tabela de notas por área
st.header("📊 Notas TRI por área")
tabela = []
for area in AREAS:
    f = faixa_nota(area, acertos[area])
    if f:
        tabela.append({
            "Área": area,
            "Acertos": acertos[area],
            "Mínima": f["min"],
            "p25": f["p25"],
            "Mediana": f["med"],
            "p75": f["p75"],
            "Máxima": f["max"],
        })
    else:
        tabela.append({"Área": area, "Acertos": acertos[area], "Mínima": "—", "p25": "—",
                       "Mediana": "—", "p75": "—", "Máxima": "—"})
st.table(pd.DataFrame(tabela))

# ──────────────────────────────────────────────
# Nota final
# ──────────────────────────────────────────────
st.header(f"🏆 Nota final — {curso_sel}")

resultados = []
for nome, stat in cenarios.items():
    final, _ = nota_final(stat)
    resultados.append({"Cenário": nome, "Nota final": f"{final:.1f}" if final else "—"})

st.table(pd.DataFrame(resultados))

# Destaque da faixa realista
_, mediana, _ = None, None, None
for nome, stat in cenarios.items():
    final, _ = nota_final(stat)
    if nome == "Realista (mediana)":
        mediana = final
    if nome == "Realista (p25)":
        _p25 = final
    if nome == "Realista (p75)":
        _p75 = final

if mediana:
    st.metric("Nota realista (mediana)", f"{mediana:.1f}")
    if "_p25" in locals() and _p75 in locals():
        st.caption(f"Faixa realista: **{_p25:.1f} – {_p75:.1f}** (p25–p75)")

# ──────────────────────────────────────────────
# Verificação de notas mínimas
# ──────────────────────────────────────────────
st.header("✅ Notas mínimas (ponto de corte)")
verificacao = []
for ab, nome in PESO_KEYS.items():
    mn = minimas.get(ab, 0)
    if ab == "red":
        nota = nota_redacao
    else:
        area = "Ciências da Natureza" if ab == "nat" else "Ciências Humanas" if ab == "hum" else "Linguagens e Códigos" if ab == "ling" else "Matemática"
        f = faixa_nota(area, acertos[area])
        nota = f["med"] if f else 0
    ok = nota >= mn
    verificacao.append({"Prova": nome, "Nota (mediana)": f"{nota:.0f}", "Mínima": mn,
                        "Status": "✅ OK" if ok else "❌ Abaixo"})
st.table(pd.DataFrame(verificacao))

# ──────────────────────────────────────────────
# Análise
# ──────────────────────────────────────────────
st.header("💡 Análise")
st.markdown("""
- **A nota final é a média ponderada** das 5 provas usando os pesos do curso selecionado, desde que todas as notas mínimas sejam atingidas.
- **A faixa existe por causa da TRI**: com o mesmo número de acertos, a nota varia conforme *quais* itens foram acertados (difíceis "valem mais").
- **Priorize as áreas de maior peso** para maximizar a nota no seu curso.
""")

st.caption("Dados: INEP (microdados ENEM 2025) · UFPE Resolução CEPE 12/2025 e 18/2025. Projeção histórica, sujeita a recalibração TRI por edição.")
