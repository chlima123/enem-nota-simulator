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
# área da prova objetiva -> chave de peso
AB = {"Ciências da Natureza": "nat", "Ciências Humanas": "hum",
      "Linguagens e Códigos": "ling", "Matemática": "mat"}

st.set_page_config(page_title="Simulador de Nota ENEM", page_icon="🎯", layout="centered")

st.title("🎯 Simulador de Nota ENEM — Faixas por Acertos")
st.caption("Projeção baseada nos microdados do ENEM 2025 (INEP) e pesos oficiais UFPE SiSU 2026 (Resolução CEPE 12/2025 e 18/2025).")

# ──────────────────────────────────────────────
# Seleção de curso UFPE
# ──────────────────────────────────────────────
st.sidebar.header("🎓 Curso (UFPE)")
cursos = sorted(f"{v['curso']} — {v['campus']}" for v in UFPE.values())
curso_sel = st.sidebar.selectbox("Selecione o curso", cursos, index=0)

curso_key = next(k for k, v in UFPE.items() if f"{v['curso']} — {v['campus']}" == curso_sel)
curso_info = UFPE[curso_key]
pesos = curso_info["pesos"]
minimas = curso_info["minimas"]

st.sidebar.markdown("---")
st.sidebar.markdown("#### Pesos do curso selecionado")
for ab, nome in PESO_KEYS.items():
    st.sidebar.markdown(f"**{nome}:** peso **{pesos[ab]:g}** · mín. {minimas[ab]}")
st.sidebar.caption(f"Soma dos pesos: {sum(pesos.values()):g}")

if curso_info.get("resolucao_especifica"):
    st.warning(
        "Este curso **não é selecionado pelo SiSU** pela Res. CEPE 12/2025 "
        "(art. 1º, parágrafo único): Música e Dança têm resolução específica e prova de "
        "habilidade específica. Pesos e notas mínimas abaixo são apenas referência."
    )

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
    return TRI.get(area, {}).get(str(n))

# Cenários: pior, faixa realista (p25–p75) e melhor caso
cenarios = {
    "Pior caso": "min",
    "Realista (p25)": "p25",
    "Realista (mediana)": "med",
    "Realista (p75)": "p75",
    "Melhor caso": "max",
}

def nota_final(stat):
    """Média ponderada das 5 provas no cenário `stat` (art. 5º).

    Devolve (nota, abaixo) onde `abaixo` lista as provas com nota inferior à
    mínima exigida pelo curso — o candidato é eliminado (art. 6º), então a
    nota não é exibida como válida nesse caso.
    """
    acima_minimo = nota_redacao >= minimas["red"]
    abaixo = [] if acima_minimo else ["Redação"]
    soma_num = pesos["red"] * nota_redacao
    soma_den = pesos["red"]

    for area in AREAS:
        ab = AB[area]
        f = faixa_nota(area, acertos[area])
        if not f or stat not in f or not pesos[ab]:
            return None, ["sem dados TRI para esse nº de acertos"]
        nota = f[stat]
        soma_num += pesos[ab] * nota
        soma_den += pesos[ab]
        if nota < minimas[ab]:
            abaixo.append(PESO_KEYS[ab])

    if soma_den == 0:
        return None, ["pesos zerados"]
    return soma_num / soma_den, abaixo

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

notas_cenario = {}
resultados = []
for nome, stat in cenarios.items():
    final, abaixo = nota_final(stat)
    notas_cenario[nome] = final
    if final is None:
        status = "—"
        valor = "—"
    elif abaixo:
        status = "❌ Eliminado: " + ", ".join(abaixo) + " abaixo do mínimo"
        valor = f"{final:.1f} (não vale)"
    else:
        status = "✅ Notas mínimas atingidas"
        valor = f"{final:.1f}"
    resultados.append({"Cenário": nome, "Nota final": valor, "Status": status})

st.table(pd.DataFrame(resultados))

mediana = notas_cenario.get("Realista (mediana)")
p25 = notas_cenario.get("Realista (p25)")
p75 = notas_cenario.get("Realista (p75)")

if mediana:
    st.metric("Nota realista (mediana)", f"{mediana:.1f}")
    if p25 and p75:
        st.caption(f"Faixa realista: **{p25:.1f} – {p75:.1f}** (p25–p75)")

# ──────────────────────────────────────────────
# Verificação de notas mínimas
# ──────────────────────────────────────────────
st.header("✅ Notas mínimas (ponto de corte)")
verificacao = []
for ab, nome in PESO_KEYS.items():
    mn = minimas[ab]
    if ab == "red":
        nota = nota_redacao
    else:
        area = next(a for a, k in AB.items() if k == ab)
        f = faixa_nota(area, acertos[area])
        nota = f["med"] if f else 0
    verificacao.append({"Prova": nome, "Nota (mediana)": f"{nota:.0f}", "Mínima": mn,
                        "Status": "✅ OK" if nota >= mn else "❌ Abaixo"})
st.table(pd.DataFrame(verificacao))
st.caption("Notas mínimas são eliminatórias (art. 6º): abaixo delas o candidato não é classificado, "
           "mesmo que a média ponderada seja alta.")

# ──────────────────────────────────────────────
# Análise
# ──────────────────────────────────────────────
st.header("💡 Análise")
st.markdown("""
- **A nota final é a média ponderada** das 5 provas usando os pesos do curso selecionado, desde que todas as notas mínimas sejam atingidas.
- **A faixa existe por causa da TRI**: com o mesmo número de acertos, a nota varia conforme *quais* itens foram acertados (difíceis "valem mais").
- **Priorize as áreas de maior peso** para maximizar a nota no seu curso.
""")

st.caption("Dados: INEP (microdados ENEM 2025) · UFPE Resoluções CEPE 12/2025 e 18/2025. Projeção histórica, sujeita a recalibração TRI por edição.")
