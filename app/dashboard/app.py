"""Dashboard Streamlit para análise de coleta de resíduos.

Identidade visual inspirada no site dbm.com.br (Stack Sans, verde #02DE81,
preto #212121, botões "pill", tipografia leve e muito espaçamento).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from app.dashboard.data import RAIZ, carregar_base

# ---------------------------------------------------------------- identidade
VERDE = "#02DE81"
PRETO = "#212121"
CINZA = "#F2F2F2"

st.set_page_config(
    page_title="dbm · Monitor de Resíduos",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@200;300;400;500;600;800&display=swap');

    :root {{
        --verde: {VERDE};
        --preto: {PRETO};
        --cinza: {CINZA};
    }}

    html, body, [class*="css"], .stApp {{
        font-family: 'Poppins', 'Segoe UI', 'Helvetica Neue', sans-serif;
        color: {PRETO};
        background: #FFFFFF;
    }}

    /* cabeçalho estilo dbm */
    .dbm-header {{
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 8px 0 4px 0;
        border-bottom: 1px solid #E9E9E9;
        margin-bottom: 8px;
    }}
    .dbm-header .logo {{
        font-weight: 800;
        font-size: 34px;
        letter-spacing: -1px;
        color: {PRETO};
        line-height: 1;
    }}
    .dbm-header .logo span {{ color: {VERDE}; }}
    .dbm-header .divider {{
        width: 1px; height: 30px; background: #D8D8D8;
    }}
    .dbm-header .subtitle {{
        font-weight: 300;
        font-size: 16px;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        color: #666;
    }}

    /* títulos finos e grandes */
    h1, h2, h3 {{
        font-family: 'Poppins', sans-serif;
        font-weight: 300;
        color: {PRETO};
        letter-spacing: -0.5px;
    }}
    h1 {{ font-size: 2.1rem; }}
    h2 {{ font-size: 1.5rem; font-weight: 400; }}
    h3 {{ font-size: 1.15rem; font-weight: 400; }}

    /* cards de métrica estilo dbm */
    div[data-testid="stMetric"] {{
        background: {CINZA};
        border: none;
        border-radius: 20px;
        padding: 18px 22px;
        box-shadow: none;
    }}
    div[data-testid="stMetric"] label {{
        font-family: 'Poppins', sans-serif;
        font-weight: 300;
        font-size: 13px;
        letter-spacing: 0.4px;
        text-transform: uppercase;
        color: #666;
    }}
    div[data-testid="stMetricValue"] {{
        font-family: 'Poppins', sans-serif;
        font-weight: 200;
        font-size: 2rem;
        color: {PRETO};
    }}
    div[data-testid="stMetricValue"] * {{ color: {PRETO}; }}
    div[data-testid="stMetricDelta"] * {{ color: {VERDE}; }}

    /* botões pill */
    .stButton > button, .stDownloadButton > button {{
        background: {VERDE};
        color: {PRETO};
        border: none;
        border-radius: 100px;
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        padding: 8px 22px;
        transition: all .15s ease;
    }}
    .stButton > button:hover, .stDownloadButton > button:hover {{
        background: {PRETO};
        color: {VERDE};
        border: none;
    }}

    /* sidebar */
    [data-testid="stSidebar"] {{
        background: #FFFFFF;
        border-right: 1px solid #E9E9E9;
    }}
    [data-testid="stSidebar"] * {{ color: {PRETO}; }}
    [data-testid="stSidebar"] hr {{ border-color: #E9E9E9; }}

    /* abas / radio */
    [data-testid="stSidebar"] label, .stRadio label {{ color: #444; }}

    /* tabelas */
    [data-testid="stDataFrame"] {{ border-radius: 14px; border: 1px solid #ECECEC; }}

    /* caixas de alerta com cantos arredondados */
    .stAlert {{ border-radius: 16px; }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="dbm-header">
        <div class="logo">dbm<span>.</span></div>
        <div class="divider"></div>
        <div class="subtitle">Monitor de Resíduos Sólidos Urbanos</div>
    </div>
    """,
    unsafe_allow_html=True,
)

df = carregar_base()
if df.empty:
    st.error(
        "Base de dados não encontrada. Execute `python -m app.main` para gerá-la "
        "em data/output/residuos.parquet."
    )
    st.stop()

df_coletas = df[df["unidade_medida"] == "EQ"].copy()
df_massa = df[df["unidade_medida"] == "KG"].dropna(subset=["quantidade"]).copy()
df_valores = df.dropna(subset=["valor_total"]).copy()

with st.sidebar:
    st.markdown("#### Filtros")
    periodos = sorted(df["ano_mes"].dropna().unique().tolist())
    sel_periodo = st.multiselect("Período (mês)", periodos, default=periodos)
    residuos = sorted(df["tipo_residuo"].dropna().unique().tolist())
    sel_residuo = st.multiselect("Tipo de resíduo", residuos, default=residuos)
    destinos = sorted(df["destinacao"].dropna().unique().tolist())
    sel_destino = st.multiselect("Destinação", destinos, default=destinos)
    transportadores = (
        sorted(df["transportador"].dropna().unique().tolist()) or ["Todos"]
    )
    sel_transp = st.selectbox("Transportador", ["Todos"] + transportadores)

    def aplicar_filtros(d):
        if sel_periodo:
            d = d[d["ano_mes"].isin(sel_periodo)]
        if sel_residuo:
            d = d[d["tipo_residuo"].isin(sel_residuo)]
        if sel_destino:
            d = d[d["destinacao"].isin(sel_destino)]
        if sel_transp != "Todos":
            d = d[d["transportador"] == sel_transp]
        return d

    df = aplicar_filtros(df)
    df_coletas = aplicar_filtros(df_coletas)
    df_massa = aplicar_filtros(df_massa)
    df_valores = aplicar_filtros(df_valores)

    st.divider()
    st.caption("Fonte: PDFs de certificado de destinação de resíduos")

    pagina = st.radio(
        "Navegação",
        ["Visão Geral", "Resíduos", "Coletas", "Qualidade dos Dados"],
    )

total_massa = float(df_massa["quantidade"].sum()) if not df_massa.empty else 0.0
total_coletas = int(df_coletas["quantidade"].sum()) if not df_coletas.empty else 0
num_registros = int(len(df))
total_valor = float(df_valores["valor_total"].sum()) if not df_valores.empty else 0.0

if pagina == "Visão Geral":
    st.subheader("Visão Geral")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total coletado (kg)", f"{total_massa:,.1f}")
    c2.metric("Coletas de equipamentos", f"{total_coletas:,}")
    c3.metric("Registros", f"{num_registros:,}")
    c4.metric("Valor total (R$)", f"{total_valor:,.2f}")

    st.markdown("##### Evolução das coletas (por mês)")
    evol = (
        df_massa.groupby("ano_mes")["quantidade"]
        .sum()
        .reset_index()
        .sort_values("ano_mes")
    )
    if not evol.empty:
        fig = px.line(
            evol, x="ano_mes", y="quantidade", markers=True,
            color_discrete_sequence=[VERDE],
        )
        fig.update_layout(
            xaxis_title="Mês", yaxis_title="Quilogramas", height=350,
            font=dict(family="Poppins, sans-serif", color=PRETO),
            plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig, width="stretch")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("##### Resíduos por tipo (kg)")
        por_tipo = df_massa.groupby("tipo_residuo")["quantidade"].sum().reset_index()
        if not por_tipo.empty:
            fig = px.bar(
                por_tipo, x="tipo_residuo", y="quantidade",
                color_discrete_sequence=[VERDE], color="tipo_residuo",
            )
            fig.update_layout(
                showlegend=False, height=320,
                font=dict(family="Poppins, sans-serif", color=PRETO),
                plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
            )
            st.plotly_chart(fig, width="stretch")
    with col_b:
        st.markdown("##### Destinação")
        por_dest = df_massa.groupby("destinacao")["quantidade"].sum().reset_index()
        if not por_dest.empty:
            fig = px.pie(
                por_dest, names="destinacao", values="quantidade",
                color_discrete_sequence=[VERDE, PRETO, "#7ED9A7", "#555555", "#B7B7B7"],
            )
            fig.update_layout(
                height=320,
                font=dict(family="Poppins, sans-serif", color=PRETO),
                paper_bgcolor="#FFFFFF",
            )
            st.plotly_chart(fig, width="stretch")

elif pagina == "Resíduos":
    st.subheader("Resíduos")
    st.markdown("##### Ranking por tipo de resíduo (kg)")
    ranking = (
        df_massa.groupby("tipo_residuo")["quantidade"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    if not ranking.empty:
        ranking["percentual"] = (
            ranking["quantidade"] / ranking["quantidade"].sum() * 100
        ).round(1)
        st.dataframe(ranking, width="stretch", hide_index=True)
        fig = px.bar(
            ranking, x="quantidade", y="tipo_residuo", orientation="h",
            color="tipo_residuo", color_discrete_sequence=[VERDE, PRETO],
        )
        fig.update_layout(
            showlegend=False, height=350,
            font=dict(family="Poppins, sans-serif", color=PRETO),
            plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig, width="stretch")

    st.markdown("##### Evolução mensal por tipo (kg)")
    evol_tipo = (
        df_massa.groupby(["ano_mes", "tipo_residuo"])["quantidade"].sum().reset_index()
    )
    if not evol_tipo.empty:
        fig = px.line(
            evol_tipo, x="ano_mes", y="quantidade", color="tipo_residuo",
            markers=True, color_discrete_sequence=[VERDE, PRETO, "#7ED9A7", "#555555"],
        )
        fig.update_layout(
            height=380,
            font=dict(family="Poppins, sans-serif", color=PRETO),
            plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig, width="stretch")

elif pagina == "Coletas":
    st.subheader("Coletas")
    st.markdown("##### Quantidade por período (kg)")
    if not df_massa.empty:
        fig = px.bar(
            df_massa.groupby("ano_mes")["quantidade"].sum().reset_index(),
            x="ano_mes", y="quantidade",
            color_discrete_sequence=[VERDE],
        )
        fig.update_layout(
            height=320,
            font=dict(family="Poppins, sans-serif", color=PRETO),
            plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig, width="stretch")

    st.markdown("##### Coletas de equipamentos (EQ) por mês")
    if not df_coletas.empty:
        fig = px.bar(
            df_coletas.groupby("ano_mes")["quantidade"].sum().reset_index(),
            x="ano_mes", y="quantidade",
            color_discrete_sequence=[PRETO],
        )
        fig.update_layout(
            height=320,
            font=dict(family="Poppins, sans-serif", color=PRETO),
            plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig, width="stretch")

    st.markdown("##### Transportadores")
    transp = df_massa.groupby("transportador")["quantidade"].sum().reset_index()
    if not transp.empty:
        fig = px.bar(
            transp, x="transportador", y="quantidade",
            color="transportador", color_discrete_sequence=[VERDE, PRETO],
        )
        fig.update_layout(
            showlegend=False, height=300,
            font=dict(family="Poppins, sans-serif", color=PRETO),
            plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig, width="stretch")

    st.markdown("##### Tabela detalhada")
    cols = [
        "data_coleta", "tipo_residuo", "quantidade", "unidade_medida",
        "destinacao", "transportador", "numero_ticket", "numero_mtr",
        "mtr_sinir", "valor_total", "arquivo_origem",
    ]
    st.dataframe(
        df[cols].sort_values("data_coleta"),
        width="stretch",
        hide_index=True,
        height=420,
    )

else:  # Qualidade dos Dados
    st.subheader("Qualidade dos Dados")
    import json

    controle_path = RAIZ / "data" / "processed" / "controle_processamento.json"
    total_arquivos = len(list((RAIZ / "data" / "pdfs").glob("*.pdf")))
    processados = 0
    if controle_path.exists():
        processados = len(json.loads(controle_path.read_text(encoding="utf-8")))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("PDFs na pasta", total_arquivos)
    c2.metric("PDFs processados", processados)
    c3.metric("Registros válidos", int((df["observacao"].isna()).sum()))
    c4.metric("Registros para revisão", int((df["observacao"].notna()).sum()))

    erros = df[df["observacao"].notna()]
    if not erros.empty:
        st.markdown("##### Registros pendentes de revisão")
        st.dataframe(
            erros[
                ["arquivo_origem", "data_coleta", "tipo_residuo", "quantidade", "observacao"]
            ],
            width="stretch", hide_index=True,
        )
    else:
        st.success("Nenhum registro pendente de revisão.")

    st.markdown("##### Arquivos processados")
    por_arquivo = df.groupby("arquivo_origem")["id_registro"].count().reset_index()
    por_arquivo.columns = ["arquivo_origem", "registros"]
    st.dataframe(por_arquivo, width="stretch", hide_index=True)
