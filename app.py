import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Dashboard de Ações 2025",
    page_icon="📈",
    layout="wide",
)

TICKERS = {
    "Petrobras (PETR4)": "PETR4.SA",
    "Itaú (ITUB4)": "ITUB4.SA",
    "Vale (VALE3)": "VALE3.SA",
}

COLORS = {
    "Petrobras (PETR4)": "#009c3b",
    "Itaú (ITUB4)": "#003087",
    "Vale (VALE3)": "#005baa",
}


@st.cache_data(show_spinner="Baixando dados do Yahoo Finance...")
def load_data(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True)
    close = raw["Close"]
    close.index = pd.to_datetime(close.index)
    close = close.dropna(how="all")
    return close


# ── Sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.title("Filtros")

selected_names = st.sidebar.multiselect(
    "Ações exibidas",
    options=list(TICKERS.keys()),
    default=list(TICKERS.keys()),
)

date_start = st.sidebar.date_input("Data inicial", value=pd.Timestamp("2025-01-02"))
date_end = st.sidebar.date_input("Data final", value=pd.Timestamp("2025-12-31"))

if not selected_names:
    st.warning("Selecione ao menos uma ação na sidebar.")
    st.stop()

selected_tickers = [TICKERS[n] for n in selected_names]

# ── Carregar dados ────────────────────────────────────────────────────────────
df = load_data(list(TICKERS.values()), "2025-01-01", "2026-01-01")

# Filtrar período escolhido
df = df.loc[str(date_start): str(date_end), selected_tickers]

if df.empty:
    st.error("Nenhum dado encontrado para o período selecionado.")
    st.stop()

# Mapear ticker → nome legível
ticker_to_name = {v: k for k, v in TICKERS.items()}

# ── Título ────────────────────────────────────────────────────────────────────
st.title("📈 Dashboard de Ações — 2025")
st.caption("Dados: Yahoo Finance (B3) · PETR4.SA · ITUB4.SA · VALE3.SA")
st.divider()

# ── Seção A: Cards de métricas ────────────────────────────────────────────────
st.subheader("Resumo de Performance")
cols = st.columns(len(selected_tickers))

for col, ticker in zip(cols, selected_tickers):
    name = ticker_to_name[ticker]
    series = df[ticker].dropna()
    if series.empty:
        col.warning(f"Sem dados para {name}")
        continue

    price_ini = series.iloc[0]
    price_end = series.iloc[-1]
    ret_total = (price_end / price_ini - 1) * 100
    price_max = series.max()
    price_min = series.min()
    daily_ret = series.pct_change().dropna()
    volatility = daily_ret.std() * np.sqrt(252) * 100

    ret_color = "normal" if ret_total >= 0 else "inverse"

    with col:
        st.markdown(f"#### {name}")
        st.metric("Retorno total", f"{ret_total:+.2f}%", delta_color=ret_color)
        st.metric("Preço inicial", f"R$ {price_ini:.2f}")
        st.metric("Preço final", f"R$ {price_end:.2f}")
        st.metric("Máxima", f"R$ {price_max:.2f}")
        st.metric("Mínima", f"R$ {price_min:.2f}")
        st.metric("Volatilidade anual", f"{volatility:.1f}%")

st.divider()

# ── Seção B: Cotação histórica ────────────────────────────────────────────────
st.subheader("Cotação Histórica (R$)")

fig_hist = go.Figure()
for ticker in selected_tickers:
    name = ticker_to_name[ticker]
    series = df[ticker].dropna()
    fig_hist.add_trace(
        go.Scatter(
            x=series.index,
            y=series.values,
            name=name,
            line=dict(color=COLORS[name], width=2),
            hovertemplate="%{x|%d/%m/%Y}<br>R$ %{y:.2f}<extra>" + name + "</extra>",
        )
    )

fig_hist.update_layout(
    xaxis_title="Data",
    yaxis_title="Preço (R$)",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    height=420,
    margin=dict(l=0, r=0, t=10, b=0),
)
st.plotly_chart(fig_hist, use_container_width=True)

st.divider()

# ── Seção C: Performance comparativa (base 100) ───────────────────────────────
st.subheader("Performance Comparativa (base 100 em 01/01/2025)")
st.caption("Normalizado pelo primeiro pregão disponível do período selecionado.")

fig_perf = go.Figure()

# Linha de referência
fig_perf.add_hline(
    y=100,
    line_dash="dash",
    line_color="gray",
    annotation_text="Base 100",
    annotation_position="left",
)

for ticker in selected_tickers:
    name = ticker_to_name[ticker]
    series = df[ticker].dropna()
    if series.empty:
        continue
    normalized = series / series.iloc[0] * 100
    fig_perf.add_trace(
        go.Scatter(
            x=normalized.index,
            y=normalized.values,
            name=name,
            line=dict(color=COLORS[name], width=2),
            hovertemplate="%{x|%d/%m/%Y}<br>%{y:.1f}<extra>" + name + "</extra>",
        )
    )

fig_perf.update_layout(
    xaxis_title="Data",
    yaxis_title="Performance (base 100)",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    height=420,
    margin=dict(l=0, r=0, t=10, b=0),
)
st.plotly_chart(fig_perf, use_container_width=True)
