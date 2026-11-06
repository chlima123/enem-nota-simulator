# Enem Nota Simulator 🎯

Simulador de nota do ENEM que projeta **faixas de nota por número de acertos** (usando TRI) e calcula a **nota final ponderada** para os cursos da UFPE.

## Funcionalidades

- **Selecione um curso da UFPE** (Recife, Agreste/Caruaru, Vitória, Sertânia) — **109 cursos** com os pesos e as notas mínimas oficiais de cada prova (ponto de corte).
- **Informe a nota da redação** e **os acertos** em cada área objetiva (Linguagens, Humanas, Matemática, Natureza).
- O app devolve:
  - As **notas TRI** (mínima / p25 / mediana / p75 / máxima) de cada área para o nº de acertos informado;
  - A **nota final ponderada** por cenário (pior, realista p25, mediana, p75, melhor);
  - **Verificação das notas mínimas** (ponto de corte) de cada curso, que são **eliminatórias**: abaixo de qualquer mínimo o candidato não é classificado (art. 6º da resolução), e o app marca o cenário como "Eliminado";
  - **Análise** com orientações de priorização por peso.

## Fonte dos dados

- **Microdados ENEM 2025** (INEP) — distribuição real de notas TRI por nº de acertos, para ~4,8 milhões de participantes.
- **UFPE SiSU 2026** — Resolução CEPE nº 12/2025, de 19/08/2025, **Anexo consolidado pela Resolução nº 18/2025, de 01/12/2025** (pesos e notas mínimas por curso e campus). `data/ufpe_pesos.json` é extraído direto do Anexo da 18/2025 (fonte: `sisu.ufpe.br/leis-e-normativos.html`).

> Cursos de **Música (Canto/Instrumento/Licenciatura) e Dança** constam do Anexo, mas **não são selecionados pelo SiSU** por esta resolução (art. 1º, parágrafo único) — têm resolução específica e prova de habilidade específica. O app avisa quando um deles é selecionado.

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
