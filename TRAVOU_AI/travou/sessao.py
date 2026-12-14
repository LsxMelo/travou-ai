"""
travou/sessao.py — estado da simulação ao vivo e histórico de alertas (Streamlit session_state)
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from travou import engine as e

PADRAO = {
    "cenario": "controlado",   # "controlado" | "todos"
    "metodo": "IA",            # "IA" | "PK"
    "velocidade": 1,           # 1x | 2x | 5x
    "idx": 0,                  # quantos eventos já foram revelados
    "rodando": False,
    "iniciado": False,
    "encerramentos": {},       # f"{metodo}-{disparo}" -> segundo (simulado) em que o operador encerrou
    "status_alertas": {},      # f"{metodo}-{disparo}" -> ATIVO/CONFIRMADO/NAO_REPRODUZIDO/RESOLVIDO
    "historico": {},           # f"{cenario}-{metodo}-{disparo}" -> dict do alerta
}

ARQUIVO_HISTORICO = e.DADOS / "historico_alertas.csv"


def estado() -> dict:
    for k, v in PADRAO.items():
        st.session_state.setdefault(k, v)
    return st.session_state


def reiniciar() -> None:
    for k in ("idx", "rodando", "iniciado", "encerramentos", "status_alertas"):
        st.session_state[k] = PADRAO[k] if not isinstance(PADRAO[k], dict) else {}


def cronograma_atual(comp: pd.DataFrame) -> pd.DataFrame:
    if estado()["cenario"] == "controlado":
        return e.cronograma_controlado()
    return e.cronograma_30(comp[["id", "mensagem"]])


def eventos_atuais(comp: pd.DataFrame) -> pd.DataFrame:
    return e.montar_eventos(cronograma_atual(comp), comp)


@st.cache_data(show_spinner=False)
def _comp_de_fonte(texto_upload: str | None) -> pd.DataFrame:
    """Compara métodos sobre a base do projeto ou sobre um CSV enviado pelo usuário (id, mensagem[, ia, justificativa_ia])."""
    if texto_upload:
        ia = e.validar_mensagens(e.ler_csv_texto(texto_upload), "CSV enviado")
        if "ia" not in ia.columns:
            ia["ia"] = "INCONCLUSIVO"
        ia["ia"] = ia["ia"].str.strip().str.upper()
        if not ia["ia"].isin(e.CATEGORIAS).all():
            ruins = sorted(set(ia["ia"]) - set(e.CATEGORIAS))
            raise ValueError(f"Categorias desconhecidas no CSV enviado: {ruins}. Use {e.CATEGORIAS}.")
        if "justificativa_ia" not in ia.columns:
            ia["justificativa_ia"] = ""
        return e.comparar_metodos(ia[["id", "mensagem"]], ia[["id", "ia", "justificativa_ia"]])
    return e.comparar_metodos(e.carregar_mensagens(), e.carregar_resultado_ia())


def comp_atual() -> pd.DataFrame:
    return _comp_de_fonte(st.session_state.get("upload_texto"))


def encerramentos_do(metodo: str) -> dict[int, int]:
    """Converte as chaves 'METODO-disparo' do estado em {disparo: segundo} para o método escolhido."""
    saida = {}
    for chave, seg in estado()["encerramentos"].items():
        m, d = chave.split("-")
        if m == metodo:
            saida[int(d)] = seg
    return saida


def simulacao_atual(comp: pd.DataFrame) -> tuple[pd.DataFrame, list, int]:
    """Simula só os eventos já revelados. Retorna (linha do tempo, alertas, total de eventos)."""
    st_ = estado()
    eventos = eventos_atuais(comp)
    visiveis = eventos.iloc[: max(st_["idx"], 0)]
    tl, alertas = e.simular(visiveis, st_["metodo"], encerramentos=encerramentos_do(st_["metodo"]))
    for a in alertas:
        a.status = st_["status_alertas"].get(chave_alerta(st_["metodo"], a.disparo), a.status)
    return tl, alertas, len(eventos)


def chave_alerta(metodo: str, disparo: int) -> str:
    return f"{metodo}-{disparo}"


def segundo_atual(eventos: pd.DataFrame) -> int:
    idx = estado()["idx"]
    if idx <= 0:
        return 0
    return int(eventos.iloc[idx - 1]["segundo"])


def agir(alerta, acao: str, segundo: int) -> None:
    """Aplica a decisão do operador humano: CONFIRMADO, NAO_REPRODUZIDO ou RESOLVIDO."""
    st_ = estado()
    chave = chave_alerta(alerta.metodo, alerta.disparo)
    st_["status_alertas"][chave] = acao
    if acao in ("NAO_REPRODUZIDO", "RESOLVIDO"):
        st_["encerramentos"][chave] = segundo
    hist_key = f"{st_['cenario']}-{chave}"
    reg = st_["historico"].get(hist_key, alerta.to_dict())
    reg.update(alerta.to_dict())
    reg.update(status=acao, encerrado_em=segundo, cenario=st_["cenario"])
    st_["historico"][hist_key] = reg
    salvar_historico()


def registrar_no_historico(alertas: list) -> None:
    """Garante que todo alerta gerado apareça no histórico, mesmo sem ação do operador."""
    st_ = estado()
    mudou = False
    for a in alertas:
        chave = chave_alerta(a.metodo, a.disparo)
        hist_key = f"{st_['cenario']}-{chave}"
        reg = st_["historico"].get(hist_key)
        if reg is None:
            reg = a.to_dict()
            reg.update(status=st_["status_alertas"].get(chave, a.status), cenario=st_["cenario"])
            st_["historico"][hist_key] = reg
            mudou = True
        else:
            reg.update(a.to_dict())
            reg["status"] = st_["status_alertas"].get(chave, reg.get("status", "ATIVO"))
    if mudou:
        salvar_historico()


def tabela_historico() -> pd.DataFrame:
    if ARQUIVO_HISTORICO.exists():
        disco = pd.read_csv(ARQUIVO_HISTORICO, dtype=str, keep_default_na=False)
    else:
        disco = pd.DataFrame()
    sessao = pd.DataFrame(list(estado()["historico"].values()))
    if not sessao.empty:
        sessao = sessao.astype(str)
        disco = pd.concat([disco, sessao], ignore_index=True).drop_duplicates(
            subset=["cenario", "metodo", "disparo"], keep="last"
        ) if not disco.empty else sessao
    return disco


def salvar_historico() -> None:
    df = pd.DataFrame(list(estado()["historico"].values()))
    if df.empty:
        return
    cols = ["cenario", "metodo", "disparo", "inicio", "n_espectadores", "n_relatos", "intervalo_s",
            "status", "encerrado_em", "evidencia"]
    df = df[[c for c in cols if c in df.columns]]
    e.salvar_csv(df, ARQUIVO_HISTORICO)
