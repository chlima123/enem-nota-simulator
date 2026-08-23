# Enem Nota Simulator 🎯

Simulador de nota do ENEM que projeta **faixas de nota por número de acertos** (usando TRI) e calcula a **nota final ponderada** para os cursos da UFPE.

## Funcionalidades

- **Selecione um curso da UFPE** (Recife, Caruaru, Vitória, Sertânia) — carrega automaticamente os pesos oficiais de cada prova e as notas mínimas (ponto de corte).
- **Informe a nota da redação** e **os acertos** em cada área objetiva (Linguagens, Humanas, Matemática, Natureza).
- O app devolve:
  - As **notas TRI** (mínima / p25 / mediana / p75 / máxima) de cada área para o nº de acertos informado;
  - A **nota final ponderada** por cenário (pior, realista p25, mediana, p75, melhor);
  - **Verificação das notas mínimas** (ponto de corte) de cada curso;
  - **Análise** com orientações de priorização por peso.

## Fonte dos dados

- **Microdados ENEM 2025** (INEP) — distribuição real de notas TRI por nº de acertos, para ~4,8 milhões de participantes.
- **UFPE SiSU 2026** — Resolução CEPE nº 12/2025, de 19/08/2025, alterada pela nº 18/2025, de 01/12/2025 (pesos e notas mínimas por curso).

## Como rodar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy no Streamlit Community Cloud

1. Publique este repositório no GitHub.
2. No [share.streamlit.io](https://share.streamlit.io), clique em **New app**.
3. Repositório: `chlima123/enem-nota-simulator` · Branch: `main` · Arquivo: `app.py`.
4. **Deploy**.

> ⚠️ A projeção é baseada em edições passadas. O ENEM recalibra os itens a cada edição, então a nota real pode diferir. Trate os resultados como **faixa histórica**, não como promessa.
