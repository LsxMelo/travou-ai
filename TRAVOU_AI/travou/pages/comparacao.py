"""
travou/pages/comparacao.py — página "Comparação IA x Palavras-chave": divergências, simulação e métricas
"""
from __future__ import annotations

import html
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from travou import engine as e
from travou import sessao as s
from travou import theme as t


def _barras(resumo: dict) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=["Possíveis falhas"], y=[resumo["falha_keyword"]], name="Palavras-chave", marker_color=t.COR["amarelo"], text=resumo["falha_keyword"], textposition="outside"))
    fig.add_trace(go.Bar(x=["Possíveis falhas"], y=[resumo["falha_ia"]], name="IA", marker_color=t.COR["limao"], text=resumo["falha_ia"], textposition="outside"))
    fig.update_layout(**t.estilo_plotly(), height=300, barmode="group", title=dict(text="Quantidade de mensagens apontadas como falha", font=dict(size=14, color=t.COR["cinza"]), x=0, xanchor="left"))
    fig.update_yaxes(gridcolor=t.COR["borda"], zeroline=False)
    fig.update_xaxes(showgrid=False)
    return fig


def _barras_divergencia(comp: pd.DataFrame) -> go.Figure:
    ordem = ["ambos", "só palavras-chave", "só IA", "nenhum"]
    cont = comp["tipo"].value_counts().reindex(ordem, fill_value=0)
    cores = [t.COR["limao"], t.COR["amarelo"], t.COR["azul"], t.COR["cinza"]]
    fig = go.Figure(go.Bar(x=cont.index, y=cont.values, marker_color=cores, text=cont.values, textposition="outside"))
    fig.update_layout(**t.estilo_plotly(), height=300, showlegend=False, title=dict(text="Concordância entre os métodos", font=dict(size=14, color=t.COR["cinza"]), x=0, xanchor="left"))
    fig.update_yaxes(gridcolor=t.COR["borda"], zeroline=False)
    fig.update_xaxes(showgrid=False)
    return fig


def _lista(comp: pd.DataFrame, ids: list, titulo: str, cor: str) -> None:
    st.markdown(f"<div class='card' style='border-top:3px solid {cor}'><div class='titulo'>{titulo}</div>", unsafe_allow_html=True)
    itens = comp[comp["id"].isin(ids)]
    if itens.empty:
        st.markdown("<div class='vazio' style='padding:14px'>Nenhuma mensagem.</div>", unsafe_allow_html=True)
    for _, r in itens.iterrows():
        st.markdown(f"<p style='margin:4px 0;font-size:14px'><b>{html.escape(r['id'])}</b> · {html.escape(r['mensagem'])}</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def _simulacao_tabela(comp: pd.DataFrame) -> pd.DataFrame:
    ev = e.montar_eventos(e.cronograma_controlado(), comp)
    linhas = []
    for m in ("IA", "PK"):
        tl, alertas = e.simular(ev, m)
        sup = tl[tl["evento"].str.startswith("alerta suprimido")]["segundo"].tolist()
        linhas.append({
            "Método": e.METODOS[m],
            "Alertas (s)": ", ".join(str(a.disparo) for a in alertas) or "nenhum",
            "Espectadores": ", ".join(f"{a.disparo}s: {''.join(a.espectadores)}" for a in alertas) or "—",
            "Relatos contados": int(tl["conta_falha"].sum()),
            "Suprimidos (incidente ativo)": ", ".join(map(str, sup)) or "—",
            "Recuperações registradas (s)": ", ".join(map(str, tl.loc[tl["recuperacao"], "segundo"].tolist())) or "nenhuma",
        })
    return pd.DataFrame(linhas)


def _heatmap(matriz: pd.DataFrame, titulo: str) -> None:
    fig = go.Figure(go.Heatmap(z=matriz.values, x=matriz.columns, y=matriz.index, colorscale=[[0, "#151C2C"], [1, "#C8FF00"]],
                               text=matriz.values, texttemplate="%{text}", textfont=dict(color="#FFFFFF"), showscale=False))
    fig.update_layout(**t.estilo_plotly(), height=320, title=dict(text=titulo, font=dict(size=14, color=t.COR["cinza"]), x=0, xanchor="left"))
    fig.update_xaxes(side="top", tickfont=dict(size=11))
    fig.update_yaxes(tickfont=dict(size=11))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, theme=None)


def render() -> None:
    comp = s.comp_atual()
    resumo = e.resumo_comparacao(comp)
    gab = e.carregar_gabarito()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(t.kpi("Falhas · palavras-chave", resumo["falha_keyword"], t.COR["amarelo"], "palavras iniciadas por trav / congel"), unsafe_allow_html=True)
    with c2:
        st.markdown(t.kpi("Falhas · IA", resumo["falha_ia"], t.COR["limao"], "categoria FALHA"), unsafe_allow_html=True)
    with c3:
        st.markdown(t.kpi("Divergência", f"{resumo['divergencia_pct']}%", t.COR["vermelho"], f"{resumo['divergentes']} de {resumo['total']} mensagens"), unsafe_allow_html=True)
    with c4:
        st.markdown(t.kpi("Só palavras-chave / Só IA", f"{len(resumo['so_keyword'])} / {len(resumo['so_ia'])}", t.COR["azul"], "falsos positivos e falsos negativos em potencial"), unsafe_allow_html=True)

    esq, dir_ = st.columns(2, gap="large")
    with esq:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.plotly_chart(_barras(resumo), width="stretch", config={"displayModeBar": False}, theme=None)
        st.markdown("</div>", unsafe_allow_html=True)
    with dir_:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.plotly_chart(_barras_divergencia(comp), width="stretch", config={"displayModeBar": False}, theme=None)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    a, b = st.columns(2, gap="large")
    with a:
        _lista(comp, resumo["so_keyword"], "Palavras-chave identificam falha e a IA não", t.COR["amarelo"])
    with b:
        _lista(comp, resumo["so_ia"], "IA identifica falha e as palavras-chave não", t.COR["azul"])

    st.markdown("<div style='height:14px'></div><h3>Simulação do cenário controlado · quando cada método dispara</h3>", unsafe_allow_html=True)
    st.dataframe(_simulacao_tabela(comp), width="stretch", hide_index=True)

    st.markdown("<div style='height:14px'></div><h3>Métricas de acerto</h3>", unsafe_allow_html=True)
    if e.gabarito_humano_valido(gab):
        mt = e.metricas_com_gabarito(comp, gab)
        tabela = pd.DataFrame({"IA": mt["ia"], "Palavras-chave": mt["keyword"]}).drop(index="n", errors="ignore")
        st.dataframe(tabela, width="stretch")
        _heatmap(mt["matriz_ia"], "Matriz de confusão · IA x gabarito humano")
    else:
        st.info("Métricas (acurácia, precisão, recall, F1, FP, FN e matriz de confusão) só são calculadas quando as 30 mensagens tiverem validação humana. Conclua a página **Validação humana**.")

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    rel = {"resumo": resumo, "simulacao": _simulacao_tabela(comp).to_dict(orient="records"),
           "metricas": None if not e.gabarito_humano_valido(gab) else "ver relatorio.md apos validacao humana"}
    d1, d2 = st.columns(2)
    with d1:
        st.download_button("↓ Relatório de comparação (JSON)", json.dumps(rel, ensure_ascii=False, indent=2).encode("utf-8"), "relatorio_comparacao.json", "application/json", width="stretch")
    with d2:
        st.download_button("↓ Tabela comparativa (CSV)", comp.to_csv(index=False).encode("utf-8"), "comparacao.csv", "text/csv", width="stretch")
