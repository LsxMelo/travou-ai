"""
travou/pages/analise.py — página "Análise de dados": distribuição das categorias e evolução dos relatos técnicos
"""
from __future__ import annotations

import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from travou import engine as e
from travou import sessao as s
from travou import theme as t


def _donut(comp: pd.DataFrame) -> None:
    cont = comp["ia"].value_counts().reindex(e.CATEGORIAS, fill_value=0)
    fig = go.Figure(
        go.Pie(
            labels=cont.index, values=cont.values, hole=0.62, sort=False,
            marker=dict(colors=[e.CORES[c] for c in cont.index], line=dict(color=t.COR["card"], width=3)),
            textinfo="value", textfont=dict(color="#090D16", size=15, weight=800),
            hovertemplate="<b>%{label}</b><br>%{value} mensagens (%{percent})<extra></extra>",
        )
    )
    layout = t.estilo_plotly()
    layout.update(height=330, showlegend=True,
                  legend=dict(orientation="h", y=-0.12, bgcolor="rgba(0,0,0,0)", font=dict(size=12)),
                  title=dict(text="Distribuição das categorias (IA)", font=dict(size=14, color=t.COR["cinza"]), x=0, xanchor="left"))
    fig.update_layout(**layout)
    fig.add_annotation(text=f"<b>{len(comp)}</b><br>mensagens", x=0.5, y=0.5, showarrow=False, font=dict(size=20, color=t.COR["branco"]))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, theme=None)


def _evolucao(comp: pd.DataFrame) -> None:
    """Reprodução das 30 mensagens (uma a cada 5 s): relatos técnicos acumulados."""
    cron = e.cronograma_30(comp)
    ev = e.montar_eventos(cron, comp)
    ev["falha"] = ev["ia"].eq("FALHA")
    ev["acum"] = ev["falha"].cumsum()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ev["segundo"], y=ev["acum"], mode="lines", line_shape="hv", fill="tozeroy",
                             line=dict(color=t.COR["vermelho"], width=3), fillcolor="rgba(255,71,87,.15)", name="relatos de falha (acum.)"))
    falhas = ev[ev["falha"]]
    fig.add_trace(go.Scatter(x=falhas["segundo"], y=falhas["acum"], mode="markers", marker=dict(size=10, color=t.COR["vermelho"]),
                             customdata=falhas[["id", "mensagem"]].astype(str).values,
                             hovertemplate="<b>T+%{x}s</b><br>msg %{customdata[0]}: %{customdata[1]}<extra></extra>", name="evento"))
    fig.update_layout(**t.estilo_plotly(), height=330, title=dict(text="Evolução dos relatos técnicos · reprodução das 30 mensagens", font=dict(size=14, color=t.COR["cinza"]), x=0, xanchor="left"))
    fig.update_yaxes(gridcolor=t.COR["borda"], zeroline=False, title=dict(text="relatos acumulados", font=dict(size=11, color=t.COR["cinza"])))
    fig.update_xaxes(gridcolor=t.COR["borda"], zeroline=False, title=dict(text="segundos simulados", font=dict(size=11, color=t.COR["cinza"])))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, theme=None)


def render() -> None:
    comp = s.comp_atual()
    st.markdown(t.kpi("Total de mensagens analisadas", len(comp), t.COR["branco"], "base sintética do projeto"), unsafe_allow_html=True)
    cols = st.columns(4)
    for col, cat in zip(cols, e.CATEGORIAS):
        with col:
            n = int((comp["ia"] == cat).sum())
            st.markdown(t.kpi(cat.capitalize(), n, e.CORES[cat], f"{100 * n / len(comp):.0f}% da base"), unsafe_allow_html=True)

    esq, dir_ = st.columns(2, gap="large")
    with esq:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        _donut(comp)
        st.markdown("</div>", unsafe_allow_html=True)
    with dir_:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        _evolucao(comp)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div><h3>Mensagens e classificações da IA</h3>", unsafe_allow_html=True)
    cats = st.multiselect("Filtrar por categoria", e.CATEGORIAS, default=e.CATEGORIAS)
    filtro = comp[comp["ia"].isin(cats)]
    st.caption(f"{len(filtro)} mensagens exibidas · classificação produzida por IA, ainda sem validação humana")
    for _, r in filtro.iterrows():
        cat = r["ia"]
        pk = f"<span class='hora' style='color:{t.COR['cinza']};font-size:12px'>palavras-chave: {html.escape(', '.join(r['palavras_chave']) or '—')}</span>" if r["keyword"] else ""
        st.markdown(
            f'<div class="chat-msg" style="--c:{e.CORES[cat]}"><div class="avatar">{html.escape(r["id"])}</div>'
            f'<div><div class="linha1"><span class="hora">msg {html.escape(r["id"])}</span>{t.chip(cat, e.CORES)}{pk}</div>'
            f'<div class="texto">{html.escape(r["mensagem"])}</div>'
            f'<div class="just">↳ {html.escape(r["justificativa_ia"])}</div></div></div>',
            unsafe_allow_html=True,
        )
    st.download_button("↓ Baixar classificações (CSV)", comp.to_csv(index=False).encode("utf-8"), "classificacoes_ia.csv", "text/csv")
