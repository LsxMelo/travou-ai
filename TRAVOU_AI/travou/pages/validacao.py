"""
travou/pages/validacao.py — página "Validação humana": classificação manual das 30 mensagens, uma por vez,
sem revelar a resposta da IA; ao final, métricas comparando humano x IA x palavras-chave.
"""
from __future__ import annotations

import html
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from travou import engine as e
from travou import sessao as s
from travou import theme as t

ARQUIVO = e.DADOS / "validacao_humana.csv"
ACOES = {"FALHA": "Falha", "JOGO": "Jogo", "NORMALIZADO": "Normalizado", "INCONCLUSIVO": "Inconclusivo"}


def _humanas() -> dict:
    if "humanas" not in st.session_state:
        st.session_state.humanas = {}
        if ARQUIVO.exists():
            df = e.ler_csv(ARQUIVO)
            for _, r in df.iterrows():
                st.session_state.humanas[r["id"]] = {"humana": r["humana"], "justificativa": r.get("justificativa", "")}
    return st.session_state.humanas


def _salvar(comp: pd.DataFrame) -> None:
    hum = _humanas()
    df = comp[["id", "mensagem"]].copy()
    df["humana"] = df["id"].map(lambda i: hum.get(i, {}).get("humana", ""))
    df["justificativa"] = df["id"].map(lambda i: hum.get(i, {}).get("justificativa", ""))
    e.salvar_csv(df, ARQUIVO)
    # espelha no gabarito.csv (colunas humanas), mantendo a coluna 'ia' intacta
    gab = e.carregar_gabarito()
    gab = gab.drop(columns=["humana", "justificativa"]).merge(df[["id", "humana", "justificativa"]], on="id", how="left")
    e.salvar_csv(gab[["id", "mensagem", "humana", "justificativa", "ia"]], e.DADOS / "gabarito.csv")


def _heatmap(matriz: pd.DataFrame, titulo: str) -> None:
    fig = go.Figure(go.Heatmap(z=matriz.values, x=matriz.columns, y=matriz.index, colorscale=[[0, "#151C2C"], [1, "#C8FF00"]],
                               text=matriz.values, texttemplate="%{text}", textfont=dict(color="#FFFFFF"), showscale=False))
    fig.update_layout(**t.estilo_plotly(), height=320, title=dict(text=titulo, font=dict(size=14, color=t.COR["cinza"]), x=0, xanchor="left"))
    fig.update_xaxes(side="top", tickfont=dict(size=11))
    fig.update_yaxes(tickfont=dict(size=11))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, theme=None)


def _metricas_finais(comp: pd.DataFrame) -> None:
    st.success("As 30 mensagens foram validadas por um humano. Métricas calculadas em relação a esse gabarito:")
    gab = e.carregar_gabarito()
    if not e.gabarito_humano_valido(gab):
        st.error("O gabarito humano salvo está incompleto — revise a lista acima.")
        return
    mt = e.metricas_com_gabarito(comp, gab)
    tabela = pd.DataFrame({"IA (FALHA?)": mt["ia"], "Palavras-chave (FALHA?)": mt["keyword"]})
    nomes = {"acuracia": "Acurácia", "precisao": "Precisão", "recall": "Recall", "f1": "F1-Score", "vp": "Verdadeiros positivos",
             "fp": "Falsos positivos", "fn": "Falsos negativos", "vn": "Verdadeiros negativos"}
    st.dataframe(tabela.rename(index=nomes), width="stretch")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        _heatmap(mt["matriz_ia"], "Matriz de confusão · humano x IA (4 categorias)")
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        dif = comp.merge(gab[["id", "humana"]], on="id")
        dif = dif[dif["humana"] != dif["ia"]]
        st.markdown(f"<div class='titulo'>Divergências humano x IA: {len(dif)} de {len(comp)}</div>", unsafe_allow_html=True)
        if dif.empty:
            st.markdown("<div class='vazio' style='padding:14px'>Nenhuma divergência.</div>", unsafe_allow_html=True)
        for _, r in dif.iterrows():
            st.markdown(
                f"<p style='font-size:13px;margin:4px 0'><b>{html.escape(r['id'])}</b> {html.escape(r['mensagem'])}<br>"
                f"<span style='color:{e.CORES.get(r['humana'], '#fff')}'>humana: {html.escape(r['humana'])}</span> · "
                f"<span style='color:{e.CORES.get(r['ia'], '#fff')}'>IA: {html.escape(r['ia'])}</span></p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


def render() -> None:
    comp = s.comp_atual()
    hum = _humanas()
    ids = comp["id"].tolist()
    respondidos = [i for i in ids if i in hum]
    st.progress(len(respondidos) / len(ids), text=f"Validação humana: {len(respondidos)} de {len(ids)} mensagens classificadas")

    if len(respondidos) == len(ids):
        _metricas_finais(comp)
        st.download_button("↓ Baixar validação humana (CSV)", ARQUIVO.read_bytes() if ARQUIVO.exists() else b"", "validacao_humana.csv", "text/csv")
        if st.button("↺ Limpar validação e recomeçar"):
            st.session_state.humanas = {}
            if ARQUIVO.exists():
                ARQUIVO.unlink()
            gab = e.carregar_gabarito()
            gab["humana"] = ""
            gab["justificativa"] = ""
            e.salvar_csv(gab, e.DADOS / "gabarito.csv")
            st.rerun()
        return

    pendentes = [i for i in ids if i not in hum]
    opcoes = {f"msg {i}" + (" ✓" if i in hum else ""): i for i in ids}
    escolha = st.selectbox("Ir para a mensagem", list(opcoes.keys()), index=list(opcoes.values()).index(pendentes[0]))
    id_atual = opcoes[escolha]
    texto = comp.loc[comp["id"] == id_atual, "mensagem"].iloc[0]

    st.markdown(
        f"<div class='card' style='padding:26px 28px;margin-top:8px'><div class='titulo'>Mensagem {html.escape(id_atual)} · classifique sem ver a resposta da IA</div>"
        f"<div style='font-size:24px;font-weight:700;line-height:1.3;margin:8px 0 18px 0'>“{html.escape(texto)}”</div></div>",
        unsafe_allow_html=True,
    )
    cols = st.columns(4)
    clicou = None
    for col, (cat, rot) in zip(cols, ACOES.items()):
        with col:
            if st.button(rot, key=f"btn_{id_atual}_{cat}", width="stretch",
                         type="primary" if hum.get(id_atual, {}).get("humana") == cat else "secondary"):
                clicou = cat
    just = st.text_input("Justificativa (opcional)", value=hum.get(id_atual, {}).get("justificativa", ""), key=f"just_{id_atual}",
                         placeholder="Por que você classificou assim?")
    if st.button("Salvar justificativa", key=f"save_{id_atual}") and id_atual in hum:
        hum[id_atual]["justificativa"] = just
        _salvar(comp)
        st.toast("Justificativa atualizada.", icon="✎")
        st.rerun()
    if clicou:
        hum[id_atual] = {"humana": clicou, "justificativa": just}
        _salvar(comp)
        st.rerun()

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.caption("As respostas ficam salvas em dados/validacao_humana.csv e preenchem a coluna 'humana' do gabarito. A coluna 'ia' nunca é alterada por esta página.")

