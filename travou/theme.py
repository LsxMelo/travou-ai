"""
travou/theme.py — identidade visual do TRAVOU AÍ? (CSS customizado + componentes reutilizáveis)

Paleta definida no briefing:
  fundo #090D16 · cards #151C2C · verde-limão #C8FF00 · branco #FFFFFF
  vermelho #FF4757 · amarelo #FFCC00 · azul #3498DB · cinza #9DA5B4
"""
from __future__ import annotations

import html

import streamlit as st

COR = {
    "fundo": "#090D16",
    "card": "#151C2C",
    "borda": "#222B3F",
    "limao": "#C8FF00",
    "branco": "#FFFFFF",
    "vermelho": "#FF4757",
    "amarelo": "#FFCC00",
    "azul": "#3498DB",
    "cinza": "#9DA5B4",
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
html, body, [class*="css"], .stApp, .stMarkdown, p, li, label, span {{
  font-family: 'Inter', 'Segoe UI', sans-serif; color: {COR['branco']};}}
.stApp {{ background: {COR['fundo']}; }}
.block-container {{ padding: 1.1rem 1.8rem 1.4rem 1.8rem; max-width: 1560px; }}
section[data-testid="stSidebar"] {{ background: #0E131F; border-right: 1px solid {COR['borda']}; }}
section[data-testid="stSidebar"] .block-container {{ padding-top: 1.1rem; }}
#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}

/* menu lateral */
.nav-item {{ display:flex; align-items:center; gap:12px; padding:11px 14px; margin:3px 0; border-radius:12px;
  color:{COR['cinza']}; font-weight:600; font-size:15px; cursor:pointer; border-left:3px solid transparent; }}
.nav-item.ativo {{ background:{COR['card']}; color:{COR['limao']}; border-left-color:{COR['limao']}; }}

/* cartões */
.card {{ background:{COR['card']}; border:1px solid {COR['borda']}; border-radius:16px; padding:16px 18px; height:100%; }}
.card.titulo {{ font-size:11px; letter-spacing:.14em; text-transform:uppercase; color:{COR['cinza']}; font-weight:700; margin-bottom:6px; }}
.card h3 {{ margin:0 0 6px 0; font-size:18px; font-weight:700; }}

/* KPIs */
.kpi {{ background:{COR['card']}; border:1px solid {COR['borda']}; border-radius:16px; padding:14px 16px; min-height:96px;
  position:relative; overflow:hidden; }}
.kpi::before {{ content:""; position:absolute; left:0; top:0; bottom:0; width:5px; background:var(--kpi,{COR['limao']}); }}
.kpi .rotulo {{ font-size:11px; letter-spacing:.12em; text-transform:uppercase; color:{COR['cinza']}; font-weight:700; }}
.kpi .valor {{ font-size:34px; font-weight:800; line-height:1.1; margin-top:4px; font-family:'JetBrains Mono', monospace; }}
.kpi .detalhe {{ font-size:12px; color:{COR['cinza']}; margin-top:2px; }}

/* cabeçalho */
.brand {{ display:flex; align-items:baseline; gap:14px; flex-wrap:wrap; }}
.brand .logo {{ font-size:40px; font-weight:800; letter-spacing:-1px; color:{COR['branco']}; }}
.brand .logo span {{ color:{COR['limao']}; }}
.brand .sub {{ font-size:14px; color:{COR['cinza']}; letter-spacing:.18em; text-transform:uppercase; font-weight:600; }}
.pill {{ display:inline-flex; align-items:center; gap:8px; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:700;
  letter-spacing:.08em; text-transform:uppercase; border:1px solid {COR['borda']}; background:{COR['card']}; color:{COR['cinza']}; }}
.pill.ao-vivo {{ border-color:{COR['vermelho']}; color:{COR['vermelho']}; }}
.dot {{ width:8px; height:8px; border-radius:50%; background:currentColor; box-shadow:0 0 10px currentColor; animation:pulse 1.4s infinite; }}
@keyframes pulse {{ 0%,100% {{opacity:1}} 50% {{opacity:.25}} }}
.partida {{ display:flex; align-items:center; gap:18px; background:{COR['card']}; border:1px solid {COR['borda']}; border-radius:16px;
  padding:12px 20px; flex-wrap:wrap; }}
.partida .time {{ font-size:22px; font-weight:800; }}
.partida .placar {{ font-family:'JetBrains Mono', monospace; font-size:26px; font-weight:800; color:{COR['limao']}; }}
.partida .meta {{ font-size:13px; color:{COR['cinza']}; }}

/* chips de categoria */
.chip {{ display:inline-block; padding:3px 10px; border-radius:999px; font-size:11px; font-weight:800; letter-spacing:.08em;
  color:#090D16; background:var(--c,{COR['cinza']}); }}
.chip.escura {{ color:#090D16; }}

/* chat */
.chat-box {{ max-height:430px; overflow-y:auto; padding-right:6px; }}
.chat-msg {{ display:grid; grid-template-columns:44px 1fr; gap:12px; background:{COR['card']}; border:1px solid {COR['borda']};
  border-left:4px solid var(--c); border-radius:14px; padding:10px 14px; margin-bottom:8px; animation:enter .35s ease; }}
@keyframes enter {{ from {{opacity:0; transform:translateY(6px)}} to {{opacity:1; transform:none}} }}
.avatar {{ width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-weight:800;
  font-size:15px; background:var(--c); color:#090D16; }}
.chat-msg .linha1 {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:3px; }}
.chat-msg .autor {{ font-weight:700; font-size:13px; }}
.chat-msg .hora {{ font-family:'JetBrains Mono', monospace; font-size:12px; color:{COR['cinza']}; }}
.chat-msg .texto {{ font-size:15px; line-height:1.35; }}
.chat-msg .just {{ font-size:12px; color:{COR['cinza']}; margin-top:4px; }}
.chat-msg .ev {{ font-size:12px; font-weight:700; margin-top:4px; color:var(--c); }}
.vazio {{ color:{COR['cinza']}; text-align:center; padding:48px 10px; border:1px dashed {COR['borda']}; border-radius:16px; }}

/* alerta */
.alerta {{ border-radius:18px; padding:18px 20px; border:1px solid; animation:enter .35s ease; }}
.alerta.ativo {{ background:rgba(255,71,87,.12); border-color:{COR['vermelho']}; box-shadow:0 0 40px rgba(255,71,87,.25) inset; }}
.alerta.ativo h2 {{ color:{COR['vermelho']}; margin:0 0 4px 0; letter-spacing:.08em; }}
.alerta.fechado {{ background:{COR['card']}; border-color:{COR['borda']}; }}
.alerta.fechado h2 {{ margin:0 0 4px 0; color:{COR['cinza']}; letter-spacing:.08em; }}
.alerta .grid {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; margin:12px 0; }}
.alerta .item {{ background:rgba(9,13,22,.7); border-radius:12px; padding:10px 12px; }}
.alerta .item .r {{ font-size:10px; letter-spacing:.12em; text-transform:uppercase; color:{COR['cinza']}; font-weight:700; }}
.alerta .item .v {{ font-size:15px; font-weight:800; font-family:'JetBrains Mono', monospace; }}
.alerta ul {{ margin:6px 0 0 18px; padding:0; font-size:13px; }}
.alerta .acao {{ font-size:13px; margin-top:10px; }}
.alerta .acao b {{ color:{COR['amarelo']}; }}

/* rodapé */
.rodape {{ margin-top:28px; padding-top:12px; border-top:1px solid {COR['borda']}; font-size:11.5px; color:{COR['cinza']}; text-align:center; }}

/* botões */
.stButton > button, .stDownloadButton > button {{ border-radius:12px; font-weight:700; border:1px solid {COR['borda']}; }}
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {{
  background:{COR['limao']}; color:#090D16; border-color:{COR['limao']}; }}
.stButton > button[kind="primary"]:hover {{ background:#d9ff4d; color:#090D16; }}
.stButton > button[kind="secondary"], .stButton > button:not([data-testid="stBaseButton-primary"]),
.stDownloadButton > button {{ background:{COR['card']}; color:{COR['branco']}; }}
.stButton > button[kind="secondary"]:hover, .stButton > button:not([data-testid="stBaseButton-primary"]):hover,
.stDownloadButton > button:hover {{ background:{COR['card']}; color:{COR['limao']}; border-color:{COR['limao']}; }}

/* campos de formulário no tema escuro */
[data-baseweb="select"] {{ background-color:#0E131F; color:{COR['branco']}; }}
[data-baseweb="select"] > div, [data-baseweb="select"] > div > div {{ background-color:#0E131F; border-color:{COR['borda']}; }}
[data-baseweb="select"] input, [data-baseweb="select"] div[title] {{ color:{COR['branco']}; }}
[data-baseweb="select"] span, [data-baseweb="select"] svg {{ color:{COR['branco']}; fill:{COR['cinza']}; }}
[data-baseweb="popover"] li {{ background-color:#0E131F; color:{COR['branco']}; }}
.react-aria-ComboBox, .react-aria-ComboBox > div {{ background-color:#0E131F; }}
.react-aria-ComboBox input[role="combobox"] {{ background-color:#0E131F; color:{COR['branco']}; border-color:{COR['borda']}; }}
ul[role="listbox"], [role="listbox"] li {{ background-color:#0E131F; color:{COR['branco']}; }}
[data-testid="stSelectbox"] > div {{ background-color:#0E131F; }}
[data-testid="stFileUploader"] section {{ background:#0E131F; border:1px dashed {COR['borda']}; }}
[data-testid="stFileUploader"] section, [data-testid="stFileUploader"] small {{ color:{COR['cinza']}; }}
[data-testid="stFileUploader"] button {{ background:{COR['card']}; color:{COR['branco']}; }}
.stSelectbox > label p, .stTextInput > label p, .stMultiSelect > label p, .stRadio > label p {{ color:{COR['cinza']}; font-size:13px; }}
.stRadio [role="radiogroup"] label p, .stRadio label p {{ color:{COR['branco']}; }}
.stProgress > div > div {{ background:{COR['limao']}; }}
.stProgress [data-testid="stProgressText"] {{ color:#090D16; font-size:12px; }}
.stTextInput input {{ color:{COR['branco']}; }}
/* esconde só o menu "Deploy"/hambúrguer; a barra de ferramentas fica visível porque a seta
   que reabre a barra lateral (stExpandSidebarButton) mora dentro dela */
[data-testid="stDecoration"], [data-testid="stAppDeployButton"], [data-testid="stToolbarActions"], #MainMenu, #stDeployButton {{ display:none; }}
.stAlert {{ border-radius:12px; }}
.stCaption, .stCaption p {{ color:{COR['cinza']}; }}
</style>
"""


def injetar_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def kpi(rotulo: str, valor, cor: str = COR["limao"], detalhe: str = "") -> str:
    """Cartão de indicador (HTML). Use dentro de st.columns via st.markdown."""
    det = f'<div class="detalhe">{html.escape(detalhe)}</div>' if detalhe else ""
    return (
        f'<div class="kpi" style="--kpi:{cor}"><div class="rotulo">{html.escape(rotulo)}</div>'
        f'<div class="valor" style="color:{cor}">{valor}</div>{det}</div>'
    )


def chip(categoria: str, cores: dict) -> str:
    cor = cores.get(categoria, COR["cinza"])
    return f'<span class="chip escura" style="--c:{cor};background:{cor}">{html.escape(categoria)}</span>'


def pill_status(texto: str, ao_vivo: bool) -> str:
    classe = "pill ao-vivo" if ao_vivo else "pill"
    return f'<span class="{classe}"><span class="dot"></span>{html.escape(texto)}</span>'


def cabecalho() -> None:
    """Cabeçalho fixo do protótipo: marca, status e partida fictícia."""
    st.markdown(
        f'<div class="brand"><div class="logo">TRAVOU <span>AÍ?</span></div>'
        f'<div class="sub">Central Inteligente de Monitoramento</div>'
        f'<span style="flex:1"></span>{pill_status("Status: SIMULAÇÃO AO VIVO", True)}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="partida" style="margin-top:10px">'
        f'<span class="time">BRASIL</span><span class="placar">1 x 0</span><span class="time">FRANÇA</span>'
        f'<span style="flex:1"></span>'
        f'<span class="meta">Copa do Mundo Feminina 2027 · Cenário simulado</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)


def rodape() -> None:
    st.markdown(
        '<div class="rodape">Protótipo experimental com mensagens sintéticas e classificações previamente '
        'produzidas por inteligência artificial. A reprodução ao vivo é simulada.</div>',
        unsafe_allow_html=True,
    )


def estilo_plotly() -> dict:
    """Layout padrão dos gráficos Plotly para combinarem com o tema escuro."""
    return dict(
        paper_bgcolor=COR["card"],
        plot_bgcolor=COR["card"],
        font=dict(color=COR["branco"], family="Inter, sans-serif", size=12),
        margin=dict(l=8, r=8, t=36, b=8),
        hoverlabel=dict(bgcolor="#0E131F", font_color=COR["branco"]),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
