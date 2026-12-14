"""
app.py — interface Streamlit do TRAVOU AÍ? · Central Inteligente de Monitoramento

Execução:
    pip install -r requirements.txt
    streamlit run app.py --server.port 8501 --server.address 0.0.0.0

Páginas: Monitoramento ao vivo · Análise de dados · Comparação IA x Palavras-chave ·
         Histórico de alertas · Validação humana · Sobre o projeto
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from travou import engine as e
from travou import sessao as s
from travou import theme as t
from travou.pages import analise, comparacao, historico, monitor, sobre, validacao

PAGINAS = {
    "● Monitoramento ao vivo": monitor.render,
    "● Análise de dados": analise.render,
    "● Comparação IA x Palavras-chave": comparacao.render,
    "● Histórico de alertas": historico.render,
    "● Validação humana": validacao.render,
    "● Sobre o projeto": sobre.render,
}


def _barra_lateral() -> None:
    st.sidebar.markdown(
        f"<div class='logo' style='font-size:26px;font-weight:800;letter-spacing:-.5px'>TRAVOU <span style='color:{t.COR['limao']}'>AÍ?</span></div>"
        f"<div class='sub' style='font-size:10px;color:{t.COR['cinza']};letter-spacing:.18em;margin-bottom:14px'>CENTRAL INTELIGENTE DE MONITORAMENTO</div>",
        unsafe_allow_html=True,
    )
    escolha = st.sidebar.radio("Navegação", list(PAGINAS), label_visibility="collapsed")
    st.sidebar.markdown(f"<div style='height:8px'></div><div class='titulo' style='font-size:11px;letter-spacing:.14em;color:{t.COR['cinza']};font-weight:700'>IMPORTAR / EXPORTAR</div>", unsafe_allow_html=True)
    arquivo = st.sidebar.file_uploader("Enviar CSV com classificações (id, mensagem, ia)", type=["csv"])
    if arquivo is not None:
        texto = arquivo.getvalue().decode("utf-8-sig")
        try:
            st.session_state.upload_texto = texto
            comp = s.comp_atual()
            st.sidebar.success(f"CSV carregado: {len(comp)} mensagens.")
        except ValueError as exc:
            st.sidebar.error(str(exc))
    elif st.session_state.get("upload_texto") and st.sidebar.button("Voltar à base do projeto", width="stretch"):
        st.session_state.pop("upload_texto", None)
        st.rerun()

    st.sidebar.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    comp = s.comp_atual()
    st.sidebar.download_button("↓ Classificações (CSV)", comp.to_csv(index=False).encode("utf-8"), "classificacoes.csv", "text/csv", width="stretch")
    hist = s.tabela_historico()
    st.sidebar.download_button("↓ Histórico de alertas (CSV)", hist.to_csv(index=False).encode("utf-8"), "historico_alertas.csv", "text/csv", width="stretch")
    if (e.RESULTADOS / "relatorio.md").exists():
        st.sidebar.download_button("↓ Relatório de comparação (MD)", (e.RESULTADOS / "relatorio.md").read_bytes(), "relatorio.md", "text/markdown", width="stretch")

    st.sidebar.markdown(
        f"<div style='margin-top:18px;padding-top:12px;border-top:1px solid {t.COR['borda']};font-size:11px;color:{t.COR['cinza']}'>"
        "Base: 30 mensagens sintéticas.<br>Classificações de IA — não são validação humana.</div>",
        unsafe_allow_html=True,
    )
    return escolha


def main() -> None:
    st.set_page_config(page_title="TRAVOU AÍ? · Monitoramento", page_icon="●", layout="wide",
                       initial_sidebar_state="expanded")
    t.injetar_css()
    pagina = _barra_lateral()
    t.cabecalho()
    s.estado()  # garante que o estado da simulação exista antes de qualquer página
    PAGINAS[pagina]()
    t.rodape()


if __name__ == "__main__":
    main()
