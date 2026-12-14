"""
render_pptx.py — versão editável do deck (python-pptx), gerada a partir do mesmo deck_spec.

Formas nativas (retângulos, textos, tabela, imagens) para que o conteúdo possa ser editado no PowerPoint.
Uso:  python render_pptx.py  →  ../Travou_Ai_Case.pptx
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

from deck_spec import CORES, SLIDES

AQUI = Path(__file__).resolve().parent
TMP = AQUI / "tmp"
FONTE, MONO = "Inter", "Consolas"


def rgb(hexa: str) -> RGBColor:
    h = hexa.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


FUNDO, CARD, BORDA, CINZA, LIMAO, BRANCO = "#090D16", "#151C2C", "#222B3F", "#9DA5B4", "#C8FF00", "#FFFFFF"


def texto(forma, runs, size=14, cor=BRANCO, bold=False, align=PP_ALIGN.LEFT, mono=False, anchor=MSO_ANCHOR.TOP, espaco=4):
    """Escreve 'runs' (str ou lista de parágrafos) numa forma/textbox já criada."""
    tf = forma.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.08)
    tf.margin_top = tf.margin_bottom = Inches(0.04)
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.space_after = Pt(espaco)
        itens = p if isinstance(p, list) else [(p, {})]
        for t, fmt in itens:
            r = para.add_run()
            r.text = t
            r.font.size = Pt(fmt.get("size", size))
            r.font.bold = fmt.get("bold", bold)
            r.font.color.rgb = rgb(fmt.get("cor", cor))
            r.font.name = MONO if fmt.get("mono", mono) else FONTE


def caixa(slide, x, y, w, h, fill=CARD, line=BORDA, radius=True, accent=None, accent_pos="top"):
    forma = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h)
    forma.fill.solid(); forma.fill.fore_color.rgb = rgb(fill)
    forma.line.color.rgb = rgb(line); forma.line.width = Pt(0.75)
    forma.shadow.inherit = False
    forma.adjustments[0] = 0.12
    if accent:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                     x + Inches(0.08) if accent_pos == "top" else x,
                                     y if accent_pos == "top" else y + Inches(0.08),
                                     w - Inches(0.16) if accent_pos == "top" else Inches(0.05),
                                     Inches(0.045) if accent_pos == "top" else h - Inches(0.16))
        bar.fill.solid(); bar.fill.fore_color.rgb = rgb(accent); bar.line.fill.background(); bar.shadow.inherit = False
    return forma


def label(slide, x, y, w, txt, size=10, cor=CINZA, bold=True):
    tb = slide.shapes.add_textbox(x, y, w, Inches(0.3))
    texto(tb, txt.upper(), size=size, cor=cor, bold=bold)
    return tb


def chip(slide, x, y, txt, cor, w=Inches(1.15), h=Inches(0.28)):
    c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    c.fill.solid(); c.fill.fore_color.rgb = rgb(cor); c.line.fill.background(); c.shadow.inherit = False
    c.adjustments[0] = 0.5
    texto(c, txt, size=9, cor=FUNDO, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return c


def imagem_ajustada(slide, caminho: Path, x, y, w_max, h_max):
    im = Image.open(caminho)
    ratio = im.width / im.height
    w, h = w_max, int(w_max / ratio)
    if h > h_max:
        h, w = h_max, int(h_max * ratio)
    return slide.shapes.add_picture(str(caminho), x, y, width=w, height=h), w, h


# --------------------------------------------------------------------------- blocos
def b_bubbles(slide, bl, x, y, w):
    cy = y
    if bl.get("titulo"):
        label(slide, x, cy, w, bl["titulo"]); cy += Inches(0.34)
    for b in bl["itens"]:
        h = Inches(0.72)
        caixa(slide, x, cy, w, h, accent=CORES.get(b["cat"], CINZA), accent_pos="left")
        av = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.16), cy + Inches(0.15), Inches(0.42), Inches(0.42))
        av.fill.solid(); av.fill.fore_color.rgb = rgb(CORES.get(b["cat"], CINZA)); av.line.fill.background(); av.shadow.inherit = False
        texto(av, b["autor"][-2:], size=12, cor=FUNDO, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb = slide.shapes.add_textbox(x + Inches(0.68), cy + Inches(0.08), w - Inches(2.0), h - Inches(0.1))
        texto(tb, [[(b["autor"], {"size": 9, "cor": CINZA})], [(b["texto"], {"size": 13, "bold": True})]], anchor=MSO_ANCHOR.MIDDLE, espaco=0)
        chip(slide, x + w - Inches(1.35), cy + Inches(0.22), b["cat"], CORES.get(b["cat"], CINZA))
        cy += h + Inches(0.16)
    return cy


def b_bubbles_row(slide, bl, x, y, w):
    if bl.get("titulo"):
        label(slide, x, y, w, bl["titulo"]); y += Inches(0.32)
    n = len(bl["itens"]); gap = Inches(0.14); cw = int((w - gap * (n - 1)) / n); h = Inches(0.85)
    for i, b in enumerate(bl["itens"]):
        cx = x + i * (cw + gap)
        caixa(slide, cx, y, cw, h, accent=CORES.get(b["cat"], CINZA), accent_pos="left")
        tb = slide.shapes.add_textbox(cx + Inches(0.14), y + Inches(0.08), cw - Inches(1.25), h - Inches(0.12))
        texto(tb, [[(b["autor"], {"size": 8.5, "cor": CINZA})], [(b["texto"], {"size": 12, "bold": True})]], anchor=MSO_ANCHOR.MIDDLE, espaco=0)
        chip(slide, cx + cw - Inches(1.1), y + Inches(0.28), b["cat"], CORES.get(b["cat"], CINZA), w=Inches(0.95))
    return y + h


def b_cards(slide, bl, x, y, w):
    itens = bl["itens"]; cols = bl.get("cols", 1); gap = Inches(0.16)
    cw = int((w - gap * (cols - 1)) / cols)
    rows = (len(itens) + cols - 1) // cols
    ch = bl.get("h", Inches(1.05))
    cy = y
    for i, c in enumerate(itens):
        r, col = divmod(i, cols)
        cx = x + col * (cw + gap)
        yy = y + r * (ch + gap)
        caixa(slide, cx, yy, cw, ch, accent=c.get("cor", BRANCO))
        tb = slide.shapes.add_textbox(cx + Inches(0.1), yy + Inches(0.14), cw - Inches(0.2), ch - Inches(0.2))
        texto(tb, [[(c["titulo"], {"size": 13, "bold": True})], [(c["texto"], {"size": 11, "cor": "#D7DBE3"})]], espaco=2)
        cy = yy + ch
    return cy + Inches(0.1)


def b_stats(slide, bl, x, y, w):
    itens = bl["itens"]; cols = bl.get("cols", 4); gap = Inches(0.16)
    cw = int((w - gap * (cols - 1)) / cols); ch = Inches(1.15)
    cy = y
    for i, s in enumerate(itens):
        r, col = divmod(i, cols)
        cx = x + col * (cw + gap); yy = y + r * (ch + gap)
        caixa(slide, cx, yy, cw, ch, accent=s["cor"], accent_pos="left")
        tb = slide.shapes.add_textbox(cx + Inches(0.16), yy + Inches(0.14), cw - Inches(0.26), ch - Inches(0.2))
        texto(tb, [[(s["valor"], {"size": 30, "bold": True, "cor": s["cor"], "mono": True})], [(s["rotulo"], {"size": 10, "cor": CINZA})]], espaco=2)
        cy = yy + ch
    return cy + Inches(0.1)


def b_chips(slide, bl, x, y, w):
    cx = x
    for c in bl["itens"]:
        larg = Inches(0.9 + 0.085 * len(c))
        chip(slide, cx, y, c, CORES[c], w=larg, h=Inches(0.32)); cx += larg + Inches(0.12)
    return y + Inches(0.42)


def b_chips_legenda(slide, bl, x, y, w):
    label(slide, x, y, w, bl["rotulo"]); cx = x
    for c, n in bl["itens"]:
        larg = Inches(1.25)
        chip(slide, cx, y + Inches(0.3), f"{c} {n}", CORES[c], w=larg, h=Inches(0.3)); cx += larg + Inches(0.1)
    return y + Inches(0.7)


def b_quote(slide, bl, x, y, w, h=None):
    grande = bl.get("grande")
    h = h or (Inches(1.9) if grande else Inches(1.2))
    caixa(slide, x, y, w, h)
    tb = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.12), w - Inches(0.4), h - Inches(0.2))
    paras = []
    if bl.get("rotulo"):
        paras.append([(bl["rotulo"].upper(), {"size": 9, "cor": CINZA, "bold": True})])
    paras.append([(bl["texto"], {"size": 20 if grande else 15, "bold": True, "cor": LIMAO if not grande else BRANCO})])
    texto(tb, paras, align=PP_ALIGN.CENTER if grande else PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, espaco=4)
    return y + h + Inches(0.12)


def b_flow(slide, bl, x, y, w):
    n = len(bl["itens"]); gap = Inches(0.12); cw = int((w - gap * (n - 1)) / n); h = Inches(1.55)
    for i, s in enumerate(bl["itens"]):
        cx = x + i * (cw + gap)
        caixa(slide, cx, y, cw, h, fill=CARD, line=LIMAO if i == n - 1 else BORDA)
        tb = slide.shapes.add_textbox(cx + Inches(0.08), y + Inches(0.14), cw - Inches(0.16), h - Inches(0.24))
        texto(tb, [[(f"{i + 1:02d}", {"size": 10, "cor": LIMAO, "mono": True, "bold": True})], [(s["t"], {"size": 11, "bold": True})],
                   [(s["s"], {"size": 9.5, "cor": CINZA})]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, espaco=3)
        if i < n - 1:
            a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, cx + cw - Inches(0.02), y + h // 2 - Inches(0.1), Inches(0.16), Inches(0.2))
            a.fill.solid(); a.fill.fore_color.rgb = rgb(LIMAO); a.line.fill.background(); a.shadow.inherit = False
    return y + h + Inches(0.2)


def b_prompt(slide, bl, x, y, w, h):
    caixa(slide, x, y, w, h, fill="#0E131F")
    tb = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.12), w - Inches(0.3), h - Inches(0.2))
    paras = [[(bl["titulo"].upper(), {"size": 9, "cor": LIMAO, "bold": True})]]
    paras += [[(l, {"size": 10.5, "mono": True, "cor": "#D7DBE3"})] for l in bl["texto"].split("\n")]
    texto(tb, paras, espaco=3)
    return y + h


def b_table(slide, bl, x, y, w, h):
    rows, cols = len(bl["rows"]) + 1, 4
    tbl_shape = slide.shapes.add_table(rows, cols, x, y, w, h)
    tbl = tbl_shape.table
    larguras = [0.40, 0.18, 0.16, 0.26]
    for j, f in enumerate(larguras):
        tbl.columns[j].width = int(w * f)
    for i in range(rows):
        tbl.rows[i].height = int(h / rows)
    for j, hd in enumerate(bl["headers"]):
        c = tbl.cell(0, j); c.text = ""
        c.fill.background()
        texto(c, hd.upper(), size=9, cor=CINZA, bold=True)
    for i, r in enumerate(bl["rows"], start=1):
        cor = CORES.get(r["ia"], CINZA)
        vals = [(r["msg"], {"size": 10.5, "bold": True}), (r["kw"], {"size": 9.5, "mono": True, "cor": CINZA if r["kw"].startswith("não") else "#FFCC00"}),
                (r["ia"], {"size": 9.5, "bold": True, "cor": cor}), (r["just"], {"size": 10, "cor": "#D7DBE3"})]
        for j, (v, fmt) in enumerate(vals):
            c = tbl.cell(i, j); c.text = ""
            c.fill.solid(); c.fill.fore_color.rgb = rgb(CARD)
            c.margin_left = c.margin_right = Inches(0.1); c.margin_top = c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            texto(c, [[(v, fmt)]], anchor=MSO_ANCHOR.MIDDLE, espaco=0)
    return y + h


def b_image(slide, bl, x, y, w, h_max):
    caminho = bl["caminho"]
    if bl.get("recorte"):
        caminho = TMP / f"{Path(bl['caminho']).stem}_{bl['recorte']}.png"
    im = Image.open(caminho)
    iw = w - Inches(0.2); ih = int(iw / (im.width / im.height))
    if ih > h_max - Inches(0.55):
        ih = h_max - Inches(0.55); iw = int(ih * (im.width / im.height))
    caixa(slide, x, y, w, ih + Inches(0.55))
    slide.shapes.add_picture(str(caminho), x + Inches(0.1), y + Inches(0.1), width=iw, height=ih)
    tb = slide.shapes.add_textbox(x + Inches(0.12), y + ih + Inches(0.14), w - Inches(0.24), Inches(0.35))
    texto(tb, bl["legenda"], size=9.5, cor=CINZA)
    return y + ih + Inches(0.65)


def b_bullets(slide, bl, x, y, w):
    tb = slide.shapes.add_textbox(x, y, w, Inches(0.3 * len(bl["itens"])))
    texto(tb, [[("●  ", {"size": 9, "cor": LIMAO}), (i, {"size": 12})] for i in bl["itens"]], espaco=4)
    return y + Inches(0.32 * len(bl["itens"]))


def b_regra(slide, bl, x, y, w):
    h = Inches(1.55); caixa(slide, x, y, w, h, accent=LIMAO)
    tb = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.14), w - Inches(0.3), h - Inches(0.2))
    paras = [[(bl["titulo"].upper(), {"size": 9, "cor": CINZA, "bold": True})]]
    paras += [[("●  ", {"size": 8, "cor": LIMAO}), (i, {"size": 11.5})] for i in bl["itens"]]
    texto(tb, paras, espaco=3)
    return y + h + Inches(0.15)


def b_resultado(slide, bl, x, y, w):
    h = Inches(1.9); caixa(slide, x, y, w, h)
    tb = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.14), w - Inches(0.3), h - Inches(0.2))
    paras = [[(bl["titulo"].upper(), {"size": 9, "cor": CINZA, "bold": True})]]
    for l in bl["linhas"]:
        paras.append([(l["titulo"], {"size": 13, "bold": True, "cor": l["cor"]})])
        paras.append([(l["texto"], {"size": 10.5, "cor": "#D7DBE3"})])
    texto(tb, paras, espaco=3)
    return y + h + Inches(0.15)


def b_limitacao(slide, bl, x, y, w):
    h = Inches(2.2); caixa(slide, x, y, w, h, accent="#FF4757")
    tb = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.16), w - Inches(0.3), h - Inches(0.24))
    texto(tb, [[(bl["titulo"].upper(), {"size": 9, "cor": CINZA, "bold": True})], [(bl["texto"], {"size": 13})]], espaco=6)
    return y + h


def b_fases(slide, bl, x, y, w):
    n = len(bl["itens"]); gap = Inches(0.2); cw = int((w - gap * (n - 1)) / n); h = Inches(1.6)
    for i, f in enumerate(bl["itens"]):
        cx = x + i * (cw + gap)
        caixa(slide, cx, y, cw, h, accent=LIMAO)
        tb = slide.shapes.add_textbox(cx + Inches(0.15), y + Inches(0.16), cw - Inches(0.3), h - Inches(0.24))
        texto(tb, [[(f["fase"].upper(), {"size": 10, "cor": LIMAO, "bold": True, "mono": True})], [(f["titulo"], {"size": 16, "bold": True})],
                   [(f["texto"], {"size": 11.5, "cor": "#D7DBE3"})]], espaco=4)
    return y + h + Inches(0.25)


def b_indicadores(slide, bl, x, y, w):
    label(slide, x, y, w, bl["titulo"])
    cx, cy = x, y + Inches(0.32)
    for i in bl["itens"]:
        larg = Inches(0.5 + 0.078 * len(i))
        if cx + larg > x + w:
            cx, cy = x, cy + Inches(0.5)
        c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, larg, Inches(0.4))
        c.fill.solid(); c.fill.fore_color.rgb = rgb(CARD); c.line.color.rgb = rgb("#3498DB"); c.shadow.inherit = False
        c.adjustments[0] = 0.5
        texto(c, i, size=11, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        cx += larg + Inches(0.12)
    return cy + Inches(0.55)


def b_fecho(slide, bl, x, y, w):
    tb = slide.shapes.add_textbox(x, y + Inches(0.2), w, Inches(1.3))
    texto(tb, [[(bl["marca"], {"size": 40, "bold": True, "cor": LIMAO})], [(bl["texto"], {"size": 15})]],
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, espaco=6)
    return y + Inches(1.6)


def b_tagline(slide, bl, x, y, w):
    tb = slide.shapes.add_textbox(x, y, w, Inches(0.6)); texto(tb, bl["texto"], size=24, bold=True); return y + Inches(0.7)


def b_lead(slide, bl, x, y, w):
    tb = slide.shapes.add_textbox(x, y, w, Inches(1.2)); texto(tb, bl["texto"], size=14, cor=CINZA); return y + Inches(1.3)


RENDER = {"bubbles": b_bubbles, "bubbles_row": b_bubbles_row, "cards": b_cards, "stats": b_stats, "chips": b_chips, "chips_legenda": b_chips_legenda,
          "quote": b_quote, "flow": b_flow, "prompt": b_prompt, "table": b_table, "image": b_image, "bullets": b_bullets,
          "regra": b_regra, "resultado": b_resultado, "limitacao": b_limitacao, "fases": b_fases,
          "indicadores": b_indicadores, "fecho": b_fecho, "tagline": b_tagline, "lead": b_lead}


def render_bloco(slide, bl, x, y, w, h_disp):
    fn = RENDER[bl["tipo"]]
    if bl["tipo"] == "prompt":
        return fn(slide, bl, x, y, w, h_disp)
    if bl["tipo"] == "table":
        return fn(slide, bl, x, y, w, h_disp)
    if bl["tipo"] == "quote":
        return fn(slide, bl, x, y, w, h=Inches(2.0) if bl.get("grande") else None)
    return fn(slide, bl, x, y, w) if bl["tipo"] != "image" else fn(slide, bl, x, y, w, h_disp)


def novo_slide(prs, cor_fundo=FUNDO):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = rgb(cor_fundo)
    return s


def montar(saida: Path) -> None:
    TMP.mkdir(exist_ok=True)
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    X, W, TOPO = Inches(0.6), Inches(12.13), Inches(0.45)
    for n, sl in enumerate(SLIDES, start=1):
        s = novo_slide(prs)
        label(s, X, TOPO, W, sl["kicker"], size=10, cor=LIMAO)
        y = TOPO + Inches(0.4)
        if sl.get("title_style") == "capa":
            tb = s.shapes.add_textbox(X - Inches(0.05), y - Inches(0.1), Inches(8), Inches(1.5))
            texto(tb, [[("TRAVOU ", {"size": 88, "bold": True}), ("AÍ?", {"size": 88, "bold": True, "cor": LIMAO})]], espaco=0)
            y += Inches(1.45)
        else:
            tb = s.shapes.add_textbox(X, y, W, Inches(0.85))
            texto(tb, sl["title"], size=30, bold=True, espaco=0)
            y += Inches(1.05)
        h_disp = Inches(7.5) - y - Inches(0.55)
        lay = sl["layout"]
        if "full" in lay:
            cy = y
            for bl in lay["full"]:
                cy = render_bloco(s, bl, X, cy, W, h_disp) + Inches(0.18)
        else:
            a, b = (int(v) for v in lay.get("ratio", "6:6").split(":"))
            gap = Inches(0.35)
            wl = int((W - gap) * a / (a + b)); wr = W - gap - wl
            xl, xr = X, X + wl + gap
            cy = y
            for bl in lay["left"]:
                cy = render_bloco(s, bl, xl, cy, wl, h_disp) + Inches(0.16)
            cy = y
            for bl in lay["right"]:
                cap = int(h_disp * 0.36) if (len(lay["right"]) >= 3 and bl["tipo"] == "image") else h_disp
                cy = render_bloco(s, bl, xr, cy, wr, cap) + Inches(0.16)
        if lay.get("baixo"):
            cyb = max(cy, Inches(4.75))
            for bl in lay["baixo"]:
                cyb = render_bloco(s, bl, X, cyb, W, h_disp) + Inches(0.15)
        if sl.get("note"):
            tb = s.shapes.add_textbox(X, Inches(7.5) - Inches(0.95), W - Inches(1.2), Inches(0.4))
            texto(tb, [[("■  ", {"size": 8, "cor": "#FFCC00"}), (sl["note"], {"size": 10, "cor": CINZA})]])
        # rodapé
        tb = s.shapes.add_textbox(X, Inches(7.5) - Inches(0.45), W - Inches(1.5), Inches(0.3))
        texto(tb, sl.get("footer", "TRAVOU AÍ? · TECNOLOGIA | OUTRA LIGA").upper(), size=9, cor=CINZA, bold=True)
        tb = s.shapes.add_textbox(X + W - Inches(1.4), Inches(7.5) - Inches(0.45), Inches(1.4), Inches(0.3))
        texto(tb, f"{n:02d} / 12", size=9, cor=LIMAO, bold=True, mono=True, align=PP_ALIGN.RIGHT)
    cp = prs.core_properties
    cp.title = "Travou Aí? — Case Tecnologia"
    cp.subject = "Inteligência artificial aplicada ao monitoramento de transmissões esportivas ao vivo"
    cp.author = ""; cp.last_modified_by = ""; cp.keywords = ""; cp.comments = ""; cp.category = ""
    prs.save(saida)
    print("pptx:", saida, round(saida.stat().st_size / 1024 / 1024, 2), "MB")


if __name__ == "__main__":
    montar(AQUI.parent / "Travou_Ai_Case.pptx")
