"""
travou/pages/monitor.py — página "Monitoramento ao vivo": chat simulado, controles, alertas e linha do tempo
"""
from __future__ import annotations

import html
import time

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from travou import engine as e
from travou import sessao as s
from travou import theme as t

INTERVALO_BASE = 3.0  # segundos reais por mensagem em 1x


def _controles() -> None:
    c1, c2, c3 = st.columns([2, 2, 2])
    with c1:
        st.selectbox(
            "Cenário", ["controlado", "todos"], key="cenario", on_change=s.reiniciar,
            format_func=lambda x: "Cenário controlado de alertas" if x == "controlado" else "Reprodução das 30 mensagens",
        )
    with c2:
        st.selectbox(
            "Método de detecção", ["IA", "PK"], key="metodo", on_change=s.reiniciar,
            format_func=lambda x: "Inteligência artificial" if x == "IA" else "Palavras-chave (trav / congel)",
        )
    with c3:
        st.radio("Velocidade", [1, 2, 5], key="velocidade", horizontal=True, format_func=lambda v: f"{v}x")

    b1, b2, b3, b4, b5, _ = st.columns([1.3, 1, 1, 1.3, 1, 0.4])
    n = len(s.eventos_atuais(s.comp_atual()))
    with b1:
        if st.button("▶ Iniciar transmissão", type="primary", width="stretch"):
            st.session_state.idx = 0 if st.session_state.idx >= n else st.session_state.idx
            st.session_state.rodando = True
            st.session_state.iniciado = True
            st.rerun()
    with b2:
        if st.button("‖ Pausar", width="stretch"):
            st.session_state.rodando = False
            st.rerun()
    with b3:
        if st.button("▶ Continuar", width="stretch"):
            if st.session_state.idx >= n:
                st.session_state.idx = 0
            st.session_state.rodando = True
            st.session_state.iniciado = True
            st.rerun()
    with b4:
        if st.button("▶| Avançar mensagem", width="stretch"):
            st.session_state.rodando = False
            st.session_state.idx = min(st.session_state.idx + 1, n)
            st.session_state.iniciado = True
            st.rerun()
    with b5:
        if st.button("↺ Reiniciar", width="stretch"):
            s.reiniciar()
            st.rerun()


def _relogio(seg: int) -> str:
    return f"{seg // 60:02d}:{seg % 60:02d}"


def _kpi_row(visiveis: pd.DataFrame, tl: pd.DataFrame, alertas: list) -> None:
    metodo = st.session_state.metodo
    cats = visiveis["ia"].value_counts()
    distintos = tl.loc[tl["conta_falha"], "autor"].nunique() if not tl.empty else 0
    cols = st.columns(7)
    dados = [
        ("Mensagens analisadas", len(visiveis), t.COR["branco"], f"de {len(s.eventos_atuais(s.comp_atual()))} no cenário"),
        ("Relatos de falha", int(cats.get("FALHA", 0)), t.COR["vermelho"], "categoria da IA"),
        ("Comentários de jogo", int(cats.get("JOGO", 0)), t.COR["limao"], "categoria da IA"),
        ("Normalizações", int(cats.get("NORMALIZADO", 0)), t.COR["azul"], "categoria da IA"),
        ("Inconclusivas", int(cats.get("INCONCLUSIVO", 0)), t.COR["amarelo"], "categoria da IA"),
        ("Alertas gerados", len(alertas), t.COR["vermelho"], f"método: {e.METODOS[metodo]}"),
        ("Espectadores c/ relato", int(distintos), t.COR["limao"], f"segundo {e.METODOS[metodo]}"),
    ]
    for col, (rot, val, cor, det) in zip(cols, dados):
        with col:
            st.markdown(t.kpi(rot, val, cor, det), unsafe_allow_html=True)


def _chat(visiveis: pd.DataFrame, tl: pd.DataFrame, justificativas: dict) -> None:
    st.markdown("<div class='card'><div class='titulo'>Chat da transmissão · mais recentes primeiro</div>", unsafe_allow_html=True)
    if visiveis.empty:
        st.markdown(
            "<div class='vazio'>A transmissão ainda não começou.<br>Clique em <b>Iniciar transmissão</b> ou <b>Avançar mensagem</b>.</div>",
            unsafe_allow_html=True,
        )
    else:
        notas = tl.set_index(["segundo", "autor"])["evento"].to_dict() if not tl.empty else {}
        blocos = []
        for (_, m) in visiveis.iloc[::-1].iterrows():
            cat = m["ia"]
            cor = e.CORES.get(cat, t.COR["cinza"])
            nota = notas.get((int(m["segundo"]), m["autor"]), "")
            just = justificativas.get(m["id"], "")
            just_html = f'<div class="just">↳ {html.escape(just)}</div>' if just else ""
            nota_html = f'<div class="ev">{html.escape(nota)}</div>' if nota and nota != "—" else ""
            blocos.append(
                f'<div class="chat-msg" style="--c:{cor}">'
                f'<div class="avatar">{html.escape(m["autor"])}</div>'
                f'<div><div class="linha1"><span class="autor">Espectador {html.escape(m["autor"])}</span>'
                f'<span class="hora">T+{int(m["segundo"])}s · {_relogio(int(m["segundo"]))}</span>'
                f'{t.chip(cat, e.CORES)}<span class="hora">msg {html.escape(m["id"])}</span></div>'
                f'<div class="texto">{html.escape(m["mensagem"])}</div>{just_html}{nota_html}</div></div>'
            )
        st.markdown(f'<div class="chat-box">{"".join(blocos)}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def _card_alerta(alertas: list, eventos: pd.DataFrame) -> None:
    st.markdown(
        "<div class='card' style='margin-top:12px'><div class='titulo'>Sistema de alertas · regra: ≥ 3 espectadores distintos em 15 s</div>",
        unsafe_allow_html=True,
    )
    if not alertas:
        st.markdown("<div class='vazio' style='padding:22px'>Nenhum alerta até o momento.<br>O painel acende quando três espectadores diferentes relatam congelamento em até 15 segundos.</div>", unsafe_allow_html=True)
    else:
        a = alertas[-1]
        fechado = a.status in ("NAO_REPRODUZIDO", "RESOLVIDO")
        rec = ""
        if a.recuperacoes:
            rec = f"<div class='acao'>Sinais de recuperação registrados em {', '.join(f'T+{x}s' for x in a.recuperacoes)} — aguardando decisão do operador.</div>"
        evid = "".join(f"<li><b>{html.escape(r['autor'])}</b> · T+{r['segundo']}s · msg {html.escape(r['id'])}: “{html.escape(r['texto'])}”</li>" for r in a.relatos)
        st.markdown(
            f'<div class="alerta {"fechado" if fechado else "ativo"}">'
            f'<h2>{"▲ ALERTA TÉCNICO" if not fechado else "✓ ALERTA ENCERRADO"}</h2>'
            f'<div style="font-size:14px">Possível congelamento de imagem. <b>Status: {a.status}</b> · método: {e.METODOS[a.metodo]}</div>'
            f'<div class="grid">'
            f'<div class="item"><div class="r">Horário</div><div class="v">{_relogio(a.disparo)} · T+{a.disparo}s</div></div>'
            f'<div class="item"><div class="r">Relatos</div><div class="v">{a.to_dict()["n_relatos"]}</div></div>'
            f'<div class="item"><div class="r">Espectadores distintos</div><div class="v">{a.to_dict()["n_espectadores"]}</div></div>'
            f'<div class="item"><div class="r">Intervalo entre relatos</div><div class="v">{a.intervalo} s</div></div>'
            f'</div><div style="font-size:12px;color:{t.COR["cinza"]};font-weight:700;letter-spacing:.1em">MENSAGENS USADAS COMO EVIDÊNCIA</div>'
            f'<ul>{evid}</ul>{rec}'
            f'<div class="acao"><b>Ação sugerida:</b> verificar o retorno da transmissão em um dispositivo e uma rede independentes. '
            f'A decisão final permanece com um operador humano.</div></div>',
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)
        seg = s.segundo_atual(eventos)
        if c1.button("✓ Confirmar incidente", width="stretch", key=f"ok{a.disparo}"):
            s.agir(a, "CONFIRMADO", seg)
            st.rerun()
        if c2.button("× Não reproduzido", width="stretch", key=f"nao{a.disparo}"):
            s.agir(a, "NAO_REPRODUZIDO", seg)
            st.rerun()
        if c3.button("✓ Marcar como resolvido", width="stretch", key=f"res{a.disparo}"):
            s.agir(a, "RESOLVIDO", seg)
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def _grafico(tl: pd.DataFrame, alertas: list) -> None:
    if tl.empty:
        st.markdown("<div class='vazio' style='padding:22px'>Linha do tempo aparecerá com a simulação.</div>", unsafe_allow_html=True)
        return
    fig = go.Figure()
    fig.add_hline(y=e.MIN_ESPECTADORES, line_dash="dash", line_color=t.COR["cinza"], annotation_text="limite: 3 espectadores")
    fig.add_trace(
        go.Scatter(
            x=tl["segundo"], y=tl["espectadores_na_janela"], mode="lines+markers", line_shape="hv",
            line=dict(color=t.COR["limao"], width=3), marker=dict(size=10, color=[e.CORES.get(c, t.COR["cinza"]) for c in tl["categoria"]]),
            customdata=_customdata(tl), hovertemplate="<b>T+%{x}s</b><br>espectadores na janela: %{y}<br>%{customdata[0]}<br>%{customdata[1]}<extra></extra>",
        )
    )
    for a in alertas:
        fig.add_vline(x=a.disparo, line_color=t.COR["vermelho"], line_width=2)
        fig.add_trace(go.Scatter(x=[a.disparo], y=[len(a.relatos)], mode="markers+text", text=["ALERTA"], textposition="top center",
                                 marker=dict(size=14, color=t.COR["vermelho"], symbol="triangle-up"), textfont=dict(color=t.COR["vermelho"]), showlegend=False))
    for seg in tl.loc[tl["recuperacao"], "segundo"]:
        fig.add_trace(go.Scatter(x=[seg], y=[0], mode="markers+text", text=["recuperação"], textposition="bottom center",
                                 marker=dict(size=12, color=t.COR["azul"], symbol="diamond"), textfont=dict(color=t.COR["azul"]), showlegend=False))
    fig.update_layout(**t.estilo_plotly(), height=300, title=dict(text="Espectadores distintos com relato na janela de 15 s", font=dict(size=14, color=t.COR["cinza"]), x=0, xanchor="left"))
    fig.update_yaxes(gridcolor=t.COR["borda"], zeroline=False, dtick=1)
    fig.update_xaxes(gridcolor=t.COR["borda"], zeroline=False, title=dict(text="segundos simulados", font=dict(size=11, color=t.COR["cinza"])))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, theme=None)


def _customdata(tl: pd.DataFrame):
    return tl[["autor", "mensagem", "evento"]].astype(str).values


def render() -> None:
    _controles()
    comp = s.comp_atual()
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

    tl, alertas, total = s.simulacao_atual(comp)
    eventos = s.eventos_atuais(comp)
    visiveis = eventos.iloc[: st.session_state.idx]
    s.registrar_no_historico(alertas)
    justificativas = comp.set_index("id")["justificativa_ia"].to_dict()

    # barra de progresso da simulação
    st.progress(min(st.session_state.idx / total, 1.0), text=f"Simulação: {st.session_state.idx} de {total} mensagens · relógio {_relogio(s.segundo_atual(eventos))}")

    _kpi_row(visiveis, tl, alertas)
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    esq, dir_ = st.columns([7, 5], gap="large")
    with esq:
        _chat(visiveis, tl, justificativas)
    with dir_:
        _card_alerta(alertas, eventos)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.markdown("<div class='card'><div class='titulo'>Linha do tempo da detecção</div>", unsafe_allow_html=True)
        _grafico(tl, alertas)
        st.markdown("</div>", unsafe_allow_html=True)

    # reprodução automática: revela a próxima mensagem e reexecuta a página
    if st.session_state.rodando and st.session_state.idx < total:
        time.sleep(INTERVALO_BASE / max(st.session_state.velocidade, 1))
        st.session_state.idx += 1
        st.rerun()
    if st.session_state.rodando and st.session_state.idx >= total:
        st.session_state.rodando = False
        st.toast("Fim da simulação. Use Reiniciar para repetir.")
