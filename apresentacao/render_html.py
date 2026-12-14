"""
render_html.py — renderiza os slides (deck_spec) em HTML/CSS e exporta o PDF 16:9 via Chromium headless.
Também salva um PNG de cada slide em apresentacao/preview/ para revisão visual.
"""
from __future__ import annotations

import html
import shutil
from pathlib import Path

from PIL import Image

from deck_spec import CORES, SLIDES

AQUI = Path(__file__).resolve().parent
TMP = AQUI / "tmp"
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;700&display=swap');
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; background: #090D16; }
body { font-family: 'Inter', 'Segoe UI', Arial, sans-serif; color: #fff; }
.slide { width: 1280px; height: 720px; position: relative; overflow: hidden; padding: 44px 56px 56px 56px;
  background: #090D16; page-break-after: always; display: flex; flex-direction: column; }
.slide::before { content: ""; position: absolute; right: -160px; top: -160px; width: 520px; height: 520px; border-radius: 50%;
  background: radial-gradient(closest-side, rgba(200,255,0,.10), rgba(200,255,0,0)); }
.kicker { font-size: 12px; letter-spacing: .22em; font-weight: 700; color: #C8FF00; text-transform: uppercase; margin-bottom: 10px; }
h1.title { font-size: 40px; line-height: 1.1; margin: 0 0 22px 0; font-weight: 800; letter-spacing: -.5px; max-width: 1080px; }
h1.capa { font-size: 104px; line-height: .95; margin: 6px 0 0 -4px; font-weight: 900; letter-spacing: -4px; }
h1.capa span { color: #C8FF00; }
.tagline { font-size: 30px; font-weight: 700; color: #fff; margin: 18px 0 0 0; line-height: 1.2; }
.lead { font-size: 18px; color: #9DA5B4; line-height: 1.5; margin: 14px 0 0 0; max-width: 520px; }
.grid { display: grid; gap: 28px; flex: 1; min-height: 0; align-items: start; overflow: hidden; }
.grid.full { align-content: center; }
.foot { position: absolute; left: 56px; right: 56px; bottom: 22px; display: flex; justify-content: space-between;
  font-size: 11px; color: #9DA5B4; letter-spacing: .14em; font-weight: 600; text-transform: uppercase; }
.foot .num { font-family: 'JetBrains Mono', monospace; color: #C8FF00; }
.note { font-size: 13px; color: #9DA5B4; margin-top: 14px; border-left: 3px solid #FFCC00; padding-left: 12px; line-height: 1.4; }

/* balões de chat */
.bubbles { display: flex; flex-direction: column; gap: 12px; }
.bubble { background: #151C2C; border: 1px solid #222B3F; border-left: 5px solid var(--c); border-radius: 14px; padding: 12px 16px; display: grid;
  grid-template-columns: 42px 1fr auto; gap: 12px; align-items: center; }
.bubble .av { width: 42px; height: 42px; border-radius: 12px; background: var(--c); color: #090D16; font-weight: 800; display: flex; align-items: center; justify-content: center; font-size: 15px; }
.bubble .quem { font-size: 12px; color: #9DA5B4; font-weight: 600; }
.bubble .txt { font-size: 17px; font-weight: 600; line-height: 1.3; }
.chip { display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 800; letter-spacing: .08em; background: var(--c); color: #090D16; }

.rowb { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.bubble.rb { grid-template-columns: 1fr auto; padding: 12px 14px; }
/* cards */
.cards { display: grid; gap: 14px; }
.card { background: #151C2C; border: 1px solid #222B3F; border-radius: 16px; padding: 16px 18px; border-top: 3px solid var(--c); }
.card h3 { margin: 0 0 6px 0; font-size: 16px; font-weight: 700; }
.card p { margin: 0; font-size: 14px; line-height: 1.45; color: #D7DBE3; }

/* indicadores */
.stats { display: grid; gap: 14px; }
.stat { background: #151C2C; border: 1px solid #222B3F; border-radius: 16px; padding: 14px 16px; border-left: 5px solid var(--c); }
.stat .v { font-family: 'JetBrains Mono', monospace; font-size: 38px; font-weight: 800; color: var(--c); line-height: 1; }
.stat .r { font-size: 12px; color: #9DA5B4; margin-top: 6px; line-height: 1.3; }
.chips { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
.rotulo { font-size: 11px; letter-spacing: .14em; text-transform: uppercase; color: #9DA5B4; font-weight: 700; margin-bottom: 8px; }

/* citação */
.quote { background: #151C2C; border: 1px solid #222B3F; border-radius: 18px; padding: 22px 26px; }
.quote .q { font-size: 22px; font-weight: 700; line-height: 1.3; }
.quote.grande .q { font-size: 30px; text-align: center; }
.quote .q em { color: #C8FF00; font-style: normal; }
.quote .rotulo { text-align: inherit; }
.quote.grande { text-align: center; background: linear-gradient(135deg, #151C2C 0%, #1B2538 100%); padding: 34px 40px; }

/* fluxo */
.flow { display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; }
.step { background: #151C2C; border: 1px solid #222B3F; border-radius: 14px; padding: 20px 14px 18px; position: relative; text-align: center; font-size: 14px; font-weight: 700; line-height: 1.25; min-height: 150px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; }
.step small { font-size: 11px; color: #9DA5B4; font-weight: 500; line-height: 1.3; }
.step b { display: block; font-family: 'JetBrains Mono', monospace; color: #C8FF00; font-size: 12px; margin-bottom: 8px; width: 100%; }
.step:not(:last-child)::after { content: "→"; position: absolute; right: -11px; top: 50%; transform: translateY(-50%); color: #C8FF00; font-size: 20px; z-index: 2; }
.step:last-child { border-color: #C8FF00; }

/* prompt */
.prompt { background: #0E131F; border: 1px solid #222B3F; border-radius: 16px; padding: 18px 20px; font-family: 'JetBrains Mono', monospace; font-size: 12.5px; line-height: 1.55; color: #D7DBE3; white-space: pre-wrap; }
.prompt .rotulo { color: #C8FF00; font-family: 'Inter', sans-serif; }

/* tabela */
table { width: 100%; border-collapse: separate; border-spacing: 0 8px; font-size: 14px; }
th { text-align: left; font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: #9DA5B4; padding: 0 14px 4px; }
td { background: #151C2C; padding: 10px 14px; vertical-align: middle; line-height: 1.3; }
tr td:first-child { border-left: 5px solid var(--c); border-radius: 12px 0 0 12px; font-weight: 600; }
tr td:last-child { border-radius: 0 12px 12px 0; color: #D7DBE3; }
td.kw { font-family: 'JetBrains Mono', monospace; font-size: 12.5px; color: #FFCC00; white-space: nowrap; }
td.kw.n { color: #9DA5B4; }

/* imagens */
.img { background: #151C2C; border: 1px solid #222B3F; border-radius: 16px; padding: 10px; }
.img img { width: 100%; display: block; border-radius: 10px; }
.img .leg { font-size: 12px; color: #9DA5B4; padding: 8px 6px 2px; }
.imgs { display: flex; flex-direction: column; gap: 12px; }

/* listas */
.bullets { margin: 0; padding: 0; list-style: none; }
.bullets li { font-size: 13.5px; padding: 4px 0 4px 22px; position: relative; color: #E6E9EF; }
.bullets li::before { content: ""; position: absolute; left: 0; top: 14px; width: 10px; height: 10px; border-radius: 3px; background: #C8FF00; }

/* regra e resultados (slide 9) */
.regra, .resultado, .limitacao { background: #151C2C; border: 1px solid #222B3F; border-radius: 16px; padding: 16px 18px; margin-bottom: 14px; }
.regra ul { margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 6px 16px; }
.regra li { font-size: 14px; padding-left: 18px; position: relative; }
.regra li::before { content: "●"; color: #C8FF00; position: absolute; left: 0; font-size: 10px; top: 4px; }
.res .t { font-weight: 800; font-size: 16px; margin: 8px 0 4px; color: var(--c); }
.res p { margin: 0; font-size: 13.5px; color: #D7DBE3; line-height: 1.4; }
.limitacao { border-top: 3px solid #FF4757; }
.limitacao p { font-size: 15px; line-height: 1.5; color: #E6E9EF; margin: 8px 0 0; }

/* fases e indicadores (slide 11) */
.fases { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.fase { background: #151C2C; border: 1px solid #222B3F; border-radius: 18px; padding: 20px 22px; }
.fase .f { font-family: 'JetBrains Mono', monospace; color: #C8FF00; font-size: 12px; font-weight: 700; letter-spacing: .14em; }
.fase h3 { margin: 8px 0 6px; font-size: 19px; }
.fase p { margin: 0; color: #D7DBE3; font-size: 14px; line-height: 1.45; }
.indicadores { margin-top: 22px; }
.indicadores .chips .chip { background: #151C2C; color: #fff; border: 1px solid #3498DB; font-size: 13px; padding: 8px 14px; letter-spacing: .02em; }

/* fecho */
.fecho { text-align: center; margin-top: 26px; }
.fecho .marca { font-size: 44px; font-weight: 900; letter-spacing: -2px; color: #C8FF00; }
.fecho p { font-size: 18px; color: #E6E9EF; margin: 8px 0 0; }
"""


def esc(s) -> str:
    return html.escape(str(s))


def recortar(caminho: Path, modo: str) -> Path:
    """Remove a barra lateral do app e limita a altura para caber no slide."""
    TMP.mkdir(exist_ok=True)
    img = Image.open(caminho)
    w, h = img.size
    caixas = {"alerta": (300, 0, w, 820), "dash": (300, 0, w, 470), "hist": (300, 0, w, 470)}
    img = img.crop(caixas.get(modo, (0, 0, w, h)))
    saida = TMP / f"{caminho.stem}_{modo}.png"
    img.save(saida)
    return saida


def chip(cat: str) -> str:
    return f'<span class="chip" style="--c:{CORES.get(cat, "#9DA5B4")}">{esc(cat)}</span>'


def render_bloco(bl: dict) -> str:
    t = bl["tipo"]
    if t == "tagline":
        return f'<div class="tagline">{esc(bl["texto"])}</div>'
    if t == "lead":
        return f'<div class="lead">{esc(bl["texto"])}</div>'
    if t == "bubbles":
        itens = "".join(
            f'<div class="bubble" style="--c:{CORES.get(b["cat"], "#9DA5B4")}"><div class="av">{esc(b["autor"][-2:])}</div>'
            f'<div><div class="quem">{esc(b["autor"])}</div><div class="txt">{esc(b["texto"])}</div></div>{chip(b["cat"])}</div>'
            for b in bl["itens"])
        rot = f'<div class="rotulo">{esc(bl["titulo"])}</div>' if bl.get("titulo") else ""
        return f'<div class="bubbles">{rot}{itens}</div>'
    if t == "bubbles_row":
        itens = "".join(
            f'<div class="bubble rb" style="--c:{CORES.get(b["cat"], "#9DA5B4")}"><div><div class="quem">{esc(b["autor"])}</div>'
            f'<div class="txt" style="font-size:15px">{esc(b["texto"])}</div></div>{chip(b["cat"])}</div>' for b in bl["itens"])
        rot = f'<div class="rotulo">{esc(bl["titulo"])}</div>' if bl.get("titulo") else ""
        return f'<div>{rot}<div class="rowb">{itens}</div></div>'
    if t == "cards":
        cols = bl.get("cols", 1)
        itens = "".join(
            f'<div class="card" style="--c:{c.get("cor", "#fff")}"><h3>{esc(c["titulo"])}</h3><p>{esc(c["texto"])}</p></div>' for c in bl["itens"])
        return f'<div class="cards" style="grid-template-columns:repeat({cols},1fr)">{itens}</div>'
    if t == "stats":
        cols = bl.get("cols", 4)
        itens = "".join(f'<div class="stat" style="--c:{s["cor"]}"><div class="v">{esc(s["valor"])}</div><div class="r">{esc(s["rotulo"])}</div></div>' for s in bl["itens"])
        return f'<div class="stats" style="grid-template-columns:repeat({cols},1fr)">{itens}</div>'
    if t == "chips":
        return '<div class="chips">' + "".join(chip(c) for c in bl["itens"]) + "</div>"
    if t == "chips_legenda":
        return (f'<div style="margin-top:16px"><div class="rotulo">{esc(bl["rotulo"])}</div><div class="chips" style="margin-top:0">'
                + "".join(f'<span class="chip" style="--c:{CORES[c]}">{esc(c)} {esc(n)}</span>' for c, n in bl["itens"]) + "</div></div>")
    if t == "quote":
        grande = " grande" if bl.get("grande") else ""
        rot = f'<div class="rotulo">{esc(bl["rotulo"])}</div>' if bl.get("rotulo") else ""
        return f'<div class="quote{grande}">{rot}<div class="q">{esc(bl["texto"])}</div></div>'
    if t == "flow":
        itens = "".join(f'<div class="step"><b>{i + 1:02d}</b><span>{esc(st["t"])}</span><small>{esc(st["s"])}</small></div>' for i, st in enumerate(bl["itens"]))
        return f'<div class="flow">{itens}</div>'
    if t == "prompt":
        return f'<div class="prompt"><div class="rotulo">{esc(bl["titulo"])}</div>{esc(bl["texto"])}</div>'
    if t == "table":
        th = "".join(f"<th>{esc(h)}</th>" for h in bl["headers"])
        trs = ""
        for r in bl["rows"]:
            kw_cls = "kw n" if r["kw"].startswith("não") else "kw"
            trs += (f'<tr style="--c:{CORES.get(r["ia"], "#9DA5B4")}"><td>{esc(r["msg"])}</td><td class="{kw_cls}">{esc(r["kw"])}</td>'
                    f'<td>{chip(r["ia"])}</td><td>{esc(r["just"])}</td></tr>')
        return f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>"
    if t == "image":
        caminho = recortar(bl["caminho"], bl["recorte"]) if bl.get("recorte") else bl["caminho"]
        return f'<div class="img"><img src="file://{caminho.as_posix()}"><div class="leg">{esc(bl["legenda"])}</div></div>'
    if t == "bullets":
        return '<ul class="bullets">' + "".join(f"<li>{esc(i)}</li>" for i in bl["itens"]) + "</ul>"
    if t == "regra":
        return f'<div class="regra"><div class="rotulo">{esc(bl["titulo"])}</div><ul>' + "".join(f"<li>{esc(i)}</li>" for i in bl["itens"]) + "</ul></div>"
    if t == "resultado":
        return (f'<div class="resultado"><div class="rotulo">{esc(bl["titulo"])}</div>'
                + "".join(f'<div class="res" style="--c:{l["cor"]}"><div class="t">{esc(l["titulo"])}</div><p>{esc(l["texto"])}</p></div>' for l in bl["linhas"]) + "</div>")
    if t == "limitacao":
        return f'<div class="limitacao"><div class="rotulo">{esc(bl["titulo"])}</div><p>{esc(bl["texto"])}</p></div>'
    if t == "fases":
        return '<div class="fases">' + "".join(
            f'<div class="fase"><div class="f">{esc(f["fase"])}</div><h3>{esc(f["titulo"])}</h3><p>{esc(f["texto"])}</p></div>' for f in bl["itens"]) + "</div>"
    if t == "indicadores":
        return f'<div class="indicadores"><div class="rotulo">{esc(bl["titulo"])}</div><div class="chips">' + "".join(f'<span class="chip">{esc(i)}</span>' for i in bl["itens"]) + "</div></div>"
    if t == "fecho":
        return f'<div class="fecho"><div class="marca">{esc(bl["marca"])}</div><p>{esc(bl["texto"])}</p></div>'
    raise ValueError(f"bloco desconhecido: {t}")


def slide_html(sl: dict, n: int) -> str:
    lay = sl["layout"]
    if "full" in lay:
        corpo = f'<div class="grid full" style="grid-template-columns:1fr;row-gap:30px">{"".join(render_bloco(b) for b in lay["full"])}</div>'
    else:
        ratio = lay.get("ratio", "6:6").split(":")
        fr = f"{ratio[0]}fr {ratio[1]}fr"
        corpo = (f'<div class="grid" style="grid-template-columns:{fr}">'
                 f'<div style="display:flex;flex-direction:column;gap:16px">{"".join(render_bloco(b) for b in lay["left"])}</div>'
                 f'<div style="display:flex;flex-direction:column;gap:16px">{"".join(render_bloco(b) for b in lay["right"])}</div></div>')
    titulo = sl["title"]
    if sl.get("title_style") == "capa":
        h1 = f'<h1 class="capa">TRAVOU <span>AÍ?</span></h1>'
    else:
        h1 = f'<h1 class="title">{esc(titulo)}</h1>'
    baixo = ""
    if lay.get("baixo"):
        baixo = '<div style="margin-top:18px">' + "".join(render_bloco(b) for b in lay["baixo"]) + "</div>"
    nota = f'<div class="note">{esc(sl["note"])}</div>' if sl.get("note") else ""
    rodape = sl.get("footer", "TRAVOU AÍ? · TECNOLOGIA | OUTRA LIGA")
    return (f'<section class="slide"><div class="kicker">{esc(sl["kicker"])}</div>{h1}{corpo}{baixo}{nota}'
            f'<div class="foot"><span>{esc(rodape)}</span><span class="num">{n:02d} / 12</span></div></section>')


def html_completo() -> str:
    slides = "".join(slide_html(s, i + 1) for i, s in enumerate(SLIDES))
    return f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Travou Aí? — Case Tecnologia</title><style>{CSS}</style></head><body>{slides}</body></html>'


def gerar_pdf_e_previews(saida_pdf: Path) -> list[Path]:
    from playwright.sync_api import sync_playwright

    TMP.mkdir(exist_ok=True)
    arq_html = TMP / "deck.html"
    arq_html.write_text(html_completo(), encoding="utf-8")
    prev = AQUI / "preview"
    if prev.exists():
        shutil.rmtree(prev)
    prev.mkdir()
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pg.goto(f"file://{arq_html.as_posix()}", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(2500)
        pg.emulate_media(media="print")
        saida_pdf.parent.mkdir(exist_ok=True)
        pg.pdf(path=str(saida_pdf), width="13.333in", height="7.5in", print_background=True, prefer_css_page_size=True)
        secs = pg.locator("section.slide")
        caminhos = []
        for i in range(secs.count()):
            c = prev / f"slide_{i + 1:02d}.png"
            secs.nth(i).screenshot(path=str(c))
            caminhos.append(c)
        nav.close()
    return caminhos


if __name__ == "__main__":
    saida = AQUI.parent / "Travou_Ai_Case.pdf"
    for c in gerar_pdf_e_previews(saida):
        print("preview:", c.name)
    print("pdf:", saida, round(saida.stat().st_size / 1024 / 1024, 2), "MB")
