import os
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="Dashboard | Vendas de Pisos Cerâmicos",
    page_icon="📊",
    layout="wide",
)

# -----------------------------
# Dados
# -----------------------------
FALLBACK_DATA = pd.DataFrame(
    {
        "Cliente": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"],
        "Média mensal de compras (m²)": [
            30000, 18000, 42000, 12000, 35000,
            15000, 28000, 10000, 32000, 20000
        ],
        "Crescimento últimos 6 meses": [
            0.05, 0.28, -0.08, 0.35, 0.02,
            0.22, -0.12, 0.40, 0.08, 0.18
        ],
        "Frequência de compra": [6, 6, 5, 6, 6, 5, 4, 6, 6, 5],
        "Leitura gerencial": [
            "Alto volume, crescimento moderado",
            "Volume relevante e forte crescimento",
            "Maior volume, porém em queda",
            "Menor volume e forte crescimento",
            "Alto volume e estabilidade",
            "Volume menor e crescimento relevante",
            "Volume relevante, queda e menor frequência",
            "Menor volume e maior crescimento",
            "Alto volume e crescimento positivo",
            "Volume intermediário e crescimento",
        ],
        "Prioridade sugerida": [
            "Proteger", "Desenvolver", "Investigar", "Desenvolver", "Proteger",
            "Desenvolver", "Investigar", "Desenvolver", "Proteger", "Desenvolver"
        ],
    }
)


@st.cache_data
def carregar_dados():
    arquivo = "analise_vendas_pisos_ceramicos.xlsx"

    if os.path.exists(arquivo):
        try:
            bruto = pd.read_excel(arquivo, sheet_name="Base de Dados", header=None)

            # A linha que contém "Cliente" é o cabeçalho real.
            header_idx = bruto.index[
                bruto.apply(
                    lambda row: row.astype(str).str.strip().eq("Cliente").any(),
                    axis=1
                )
            ]

            if len(header_idx) > 0:
                idx = header_idx[0]
                df = bruto.iloc[idx + 1:].copy()
                df.columns = bruto.iloc[idx].tolist()
                df = df.dropna(how="all")

                colunas_necessarias = [
                    "Cliente",
                    "Média mensal de compras (m²)",
                    "Crescimento últimos 6 meses",
                    "Frequência de compra",
                    "Leitura gerencial",
                    "Prioridade sugerida",
                ]

                if all(c in df.columns for c in colunas_necessarias):
                    df = df[colunas_necessarias].copy()
                    df["Média mensal de compras (m²)"] = pd.to_numeric(
                        df["Média mensal de compras (m²)"], errors="coerce"
                    )
                    df["Crescimento últimos 6 meses"] = pd.to_numeric(
                        df["Crescimento últimos 6 meses"], errors="coerce"
                    )
                    df["Frequência de compra"] = pd.to_numeric(
                        df["Frequência de compra"], errors="coerce"
                    )
                    df = df.dropna(subset=["Cliente", "Média mensal de compras (m²)"])
                    return df, True
        except Exception:
            pass

    return FALLBACK_DATA.copy(), False


df, usando_excel = carregar_dados()

# -----------------------------
# Estilo
# -----------------------------
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1250px;
        }

        .main-title {
            font-size: 2.25rem;
            font-weight: 800;
            margin-bottom: 0.25rem;
        }

        .subtitle {
            color: #5a5a5a;
            margin-bottom: 1.6rem;
        }

        .analytic-title {
            font-size: 1.35rem;
            font-weight: 750;
            line-height: 1.35;
            margin-top: 0.8rem;
            margin-bottom: 0.7rem;
        }

        .decision-box {
            border-left: 5px solid #303030;
            background: #f4f4f4;
            padding: 1rem 1.2rem;
            border-radius: 0.35rem;
            margin-top: 0.8rem;
            font-size: 1.02rem;
        }

        .small-note {
            color: #6b6b6b;
            font-size: 0.88rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Cabeçalho
# -----------------------------
st.markdown(
    '<div class="main-title">Dashboard de Vendas | Pisos Cerâmicos</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">Análise gerencial da carteira para priorização do esforço comercial</div>',
    unsafe_allow_html=True,
)

# -----------------------------
# KPIs
# -----------------------------
total_clientes = len(df)
crescimento_negativo = int((df["Crescimento últimos 6 meses"] < 0).sum())
crescimento_20 = int((df["Crescimento últimos 6 meses"] >= 0.20).sum())
volume_total = int(df["Média mensal de compras (m²)"].sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Clientes analisados", f"{total_clientes}")
c2.metric("Volume médio mensal", f"{volume_total:,.0f} m²".replace(",", "."))
c3.metric("Clientes em queda", f"{crescimento_negativo}")
c4.metric("Crescimento ≥ 20%", f"{crescimento_20}")

st.divider()

# -----------------------------
# Entrega mínima: 1 gráfico
# -----------------------------
st.markdown(
    '<div class="analytic-title">'
    'Clientes de maior volume exigem estratégias diferentes: C lidera a carteira, '
    'mas está em queda, enquanto B, D e H combinam crescimento forte com recorrência.'
    '</div>',
    unsafe_allow_html=True,
)

grafico = df.copy()
grafico["Crescimento (%)"] = grafico["Crescimento últimos 6 meses"] * 100
grafico["Volume formatado"] = grafico["Média mensal de compras (m²)"].map(
    lambda x: f"{x:,.0f} m²".replace(",", ".")
)
grafico["Crescimento formatado"] = grafico["Crescimento (%)"].map(
    lambda x: f"{x:+.0f}%"
)
grafico = grafico.sort_values("Média mensal de compras (m²)", ascending=True)

fig = px.bar(
    grafico,
    x="Média mensal de compras (m²)",
    y="Cliente",
    orientation="h",
    text="Volume formatado",
    color="Prioridade sugerida",
    hover_data={
        "Média mensal de compras (m²)": ":,.0f",
        "Crescimento (%)": ":.0f",
        "Frequência de compra": True,
        "Leitura gerencial": True,
        "Prioridade sugerida": True,
        "Volume formatado": False,
        "Crescimento formatado": False,
    },
    labels={
        "Média mensal de compras (m²)": "Volume médio mensal (m²)",
        "Cliente": "Cliente",
        "Prioridade sugerida": "Prioridade",
        "Crescimento (%)": "Crescimento 6 meses (%)",
        "Frequência de compra": "Frequência",
    },
)

fig.update_traces(
    textposition="outside",
    cliponaxis=False,
)

fig.update_layout(
    height=560,
    margin=dict(l=30, r=120, t=20, b=40),
    legend_title_text="Prioridade comercial",
    xaxis_title="Volume médio mensal de compras (m²)",
    yaxis_title="Cliente",
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Frase de decisão
# -----------------------------
st.markdown(
    """
    <div class="decision-box">
        <strong>Decisão:</strong> proteger os clientes de maior volume, investigar as causas da queda de C e G
        e priorizar o desenvolvimento de B, D e H, buscando ampliar mix, formatos e frequência de pedidos.
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Apoio à interpretação
# -----------------------------
with st.expander("Ver leitura gerencial por cliente"):
    tabela = df.copy()
    tabela["Crescimento últimos 6 meses"] = (
        tabela["Crescimento últimos 6 meses"] * 100
    ).map(lambda x: f"{x:+.0f}%")
    tabela["Média mensal de compras (m²)"] = tabela[
        "Média mensal de compras (m²)"
    ].map(lambda x: f"{x:,.0f}".replace(",", "."))
    st.dataframe(tabela, use_container_width=True, hide_index=True)

st.caption(
    "Base fictícia criada exclusivamente para exercício acadêmico. "
    + (
        "Dados carregados da planilha analise_vendas_pisos_ceramicos.xlsx."
        if usando_excel
        else "O aplicativo está usando a base incorporada ao próprio app.py."
    )
)
