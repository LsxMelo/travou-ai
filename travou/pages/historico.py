"""
travou/pages/historico.py — página "Histórico de alertas": registro dos alertas gerados nas simulações
"""
from __future__ import annotations

import html

import streamlit as st

from travou import engine as e
from travou import sessao as s
from travou import theme as t


def render() -> None:
    df = s.tabela_historico()
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(t.kpi("Alertas registrados", 0 if df.empty else len(df), t.COR["vermelho"], "todas as simulações"), unsafe_allow_html=True)
    with c2:
        ativos = 0 if df.empty else int((df["status"].astype(str) == "ATIVO").sum())
        st.markdown(t.kpi("Aguardando operador", ativos, t.COR["amarelo"], "status ATIVO"), unsafe_allow_html=True)
    with c3:
        enc = 0 if df.empty else int(df["status"].astype(str).isin(["RESOLVIDO", "NAO_REPRODUZIDO"]).sum())
        st.markdown(t.kpi("Encerrados por operador", enc, t.COR["limao"], "resolvido ou não reproduzido"), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div><div class='card'><div class='titulo'>Alertas por simulação</div>", unsafe_allow_html=True)
    if df.empty:
        st.markdown("<div class='vazio' style='padding:22px'>Nenhum alerta registrado ainda.<br>Rode a simulação em <b>Monitoramento ao vivo</b> — os alertas aparecem aqui automaticamente.</div>", unsafe_allow_html=True)
    else:
        for _, r in df.sort_values("disparo", key=lambda c: c.astype(int)).iterrows():
            st.markdown(
                f"<p style='font-size:14px;margin:6px 0'><b>T+{html.escape(str(r['disparo']))}s</b> · "
                f"{html.escape(str(r['metodo']))} · cenário {html.escape(str(r['cenario']))} · "
                f"{html.escape(str(r['n_espectadores']))} espectadores · "
                f"<span style='color:{t.COR['vermelho'] if r['status'] == 'ATIVO' else t.COR['limao']};font-weight:800'>{html.escape(str(r['status']))}</span><br>"
                f"<span style='color:{t.COR['cinza']};font-size:12px'>{html.escape(str(r['evidencia']))}</span></p><hr style='border-color:{t.COR['borda']};margin:6px 0'>",
                unsafe_allow_html=True,
            )
        st.download_button("↓ Baixar histórico de alertas (CSV)", df.to_csv(index=False).encode("utf-8"), "historico_alertas.csv", "text/csv")
    st.markdown("</div>", unsafe_allow_html=True)
    st.caption("O histórico persiste em dados/historico_alertas.csv. A decisão final sobre cada incidente é sempre do operador humano.")
