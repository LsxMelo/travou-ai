"""
evidencias.py — gera as evidências técnicas do projeto em EVIDENCIAS_CASE/

Saídas:
  tabela_mensagens.csv / .md   — 30 mensagens: palavras-chave x IA x justificativa x divergência
  relatorio_quantitativo.md/.json — totais, distribuição, divergência e alertas das simulações
  graficos/*.png               — 4 gráficos profissionais (matplotlib)
  execucao_*.txt               — logs reais de testes e da análise (gravados pelo comando make_evidencias)

Uso:  python evidencias.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from travou import engine as e

SAIDA = Path(__file__).resolve().parent.parent / "EVIDENCIAS_CASE"
GRAF = SAIDA / "graficos"
CORES = {"FALHA": "#FF4757", "JOGO": "#C8FF00", "NORMALIZADO": "#3498DB", "INCONCLUSIVO": "#FFCC00"}
FUNDO, CARD, CINZA, LIMAO, BRANCO = "#090D16", "#151C2C", "#9DA5B4", "#C8FF00", "#FFFFFF"

plt.rcParams.update({
    "figure.facecolor": FUNDO, "axes.facecolor": CARD, "axes.edgecolor": "#222B3F",
    "text.color": BRANCO, "axes.labelcolor": CINZA, "xtick.color": CINZA, "ytick.color": CINZA,
    "font.size": 11, "axes.titleweight": "bold", "axes.titlesize": 13, "font.family": "DejaVu Sans",
})


def tabela_mensagens(comp: pd.DataFrame) -> None:
    df = pd.DataFrame({
        "ID": comp["id"],
        "Mensagem": comp["mensagem"],
        "Palavras-chave": comp["keyword"].map({True: "possível falha", False: "não identificada"}),
        "Termos encontrados": comp["palavras_chave"].apply(lambda l: ", ".join(l) if l else "—"),
        "Classificação IA": comp["ia"],
        "Justificativa IA": comp["justificativa_ia"],
        "Divergência": comp["tipo"].map({
            "ambos": "Não — ambos apontam falha", "só palavras-chave": "Sim — só palavras-chave apontam falha",
            "só IA": "Sim — só a IA aponta falha", "nenhum": "Não — nenhum aponta falha"}),
    })
    e.salvar_csv(df, SAIDA / "tabela_mensagens.csv")
    md = ["# Tabela completa das 30 mensagens", "",
          "Classificação por palavras-chave (Método A) x classificação da IA (Método B). Divergência não significa erro de nenhum dos métodos: sem gabarito humano, não há como afirmar qual lado está certo.", "",
          "| ID | Mensagem | Palavras-chave | Classificação IA | Justificativa IA | Divergência |", "|---|---|---|---|---|---|"]
    for _, r in df.iterrows():
        md.append(f"| {r['ID']} | {r['Mensagem']} | {r['Palavras-chave']} ({r['Termos encontrados']}) | {r['Classificação IA']} | {r['Justificativa IA']} | {r['Divergência']} |")
    (SAIDA / "tabela_mensagens.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def simulacoes(comp: pd.DataFrame) -> dict:
    """Roda os dois cenários com os dois métodos e devolve um dicionário com os resultados reais."""
    saida = {}
    for cenario, cron in (("controlado", e.cronograma_controlado()), ("30 mensagens", e.cronograma_30(comp))):
        ev = e.montar_eventos(cron, comp)
        saida[cenario] = {}
        for metodo in ("IA", "PK"):
            tl, alertas = e.simular(ev, metodo)
            saida[cenario][metodo] = {
                "alertas": [{
                    "momento_s": a.disparo, "inicio_s": a.inicio, "n_relatos": len(a.relatos),
                    "espectadores": a.espectadores, "intervalo_s": a.intervalo,
                    "mensagens": [f"{r['id']} ({r['autor']}, T+{r['segundo']}s): {r['texto']}" for r in a.relatos],
                } for a in alertas],
                "relatos_contados": int(tl["conta_falha"].sum()),
                "suprimidos_s": tl.loc[tl["evento"].str.startswith("alerta suprimido"), "segundo"].tolist(),
                "recuperacoes_s": tl.loc[tl["recuperacao"], "segundo"].tolist(),
                "linha_do_tempo": tl[["segundo", "autor", "id_mensagem", "categoria", "conta_falha", "espectadores_na_janela", "evento"]].to_dict(orient="records"),
            }
    return saida


def relatorio_quantitativo(comp: pd.DataFrame, resumo: dict, sims: dict) -> None:
    linhas = ["# Relatório quantitativo — TRAVOU AÍ?", "",
              "Todos os números abaixo foram obtidos executando `analise.py` e `evidencias.py` sobre a base de 30 mensagens sintéticas. Nenhuma métrica de acerto (precisão, recall, acurácia) é apresentada porque o gabarito humano está vazio.", "",
              "## Base e distribuição", "",
              f"- Total de mensagens: **{resumo['total']}**",
              f"- Distribuição das categorias (IA): " + ", ".join(f"**{k}** {v}" for k, v in resumo["por_categoria"].items()),
              f"- Possíveis falhas — palavras-chave: **{resumo['falha_keyword']}**",
              f"- Possíveis falhas — IA: **{resumo['falha_ia']}**",
              f"- Divergência na identificação de falha: **{resumo['divergencia_pct']}%** ({resumo['divergentes']} mensagens)",
              f"  - só palavras-chave apontam falha: {resumo['so_keyword']}",
              f"  - só a IA aponta falha: {resumo['so_ia']}", ""]
    for cenario, por_metodo in sims.items():
        linhas += [f"## Simulação — cenário {cenario}", ""]
        for metodo, r in por_metodo.items():
            nome = e.METODOS[metodo]
            linhas.append(f"### Método: {nome}")
            linhas.append(f"- Alertas gerados: **{len(r['alertas'])}**")
            for a in r["alertas"]:
                linhas.append(f"  - Momento: **T+{a['momento_s']} s** · relatos: {a['n_relatos']} · espectadores distintos: {len(a['espectadores'])} ({', '.join(a['espectadores'])}) · intervalo entre o primeiro e o último relato: {a['intervalo_s']} s")
                for m in a["mensagens"]:
                    linhas.append(f"    - {m}")
            linhas.append(f"- Relatos contabilizados como falha: {r['relatos_contados']}")
            linhas.append(f"- Alertas suprimidos por incidente já ativo (s): {r['suprimidos_s'] or 'nenhum'}")
            linhas.append(f"- Sinais de recuperação registrados (s): {r['recuperacoes_s'] or 'nenhum'}")
            linhas.append("")
    (SAIDA / "relatorio_quantitativo.md").write_text("\n".join(linhas), encoding="utf-8")
    (SAIDA / "relatorio_quantitativo.json").write_text(
        json.dumps({"resumo": resumo, "simulacoes": sims}, ensure_ascii=False, indent=2), encoding="utf-8")


def _finalizar(fig, caminho: Path, titulo: str) -> None:
    fig.suptitle(titulo, color=BRANCO, fontsize=15, fontweight="bold", x=0.02, ha="left", y=0.98)
    fig.text(0.98, 0.02, "TRAVOU AÍ? · dados sintéticos · classificação de IA sem validação humana", color=CINZA, fontsize=8.5, ha="right")
    fig.savefig(caminho, dpi=150, bbox_inches="tight", facecolor=FUNDO)
    plt.close(fig)


def graficos(comp: pd.DataFrame, resumo: dict, sims: dict) -> None:
    GRAF.mkdir(parents=True, exist_ok=True)
    # 1. comparação entre métodos ------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.4), gridspec_kw={"width_ratios": [1, 1.4]})
    ax1.bar(["Palavras-chave", "IA"], [resumo["falha_keyword"], resumo["falha_ia"]], color=["#FFCC00", LIMAO], width=0.55)
    for i, v in enumerate([resumo["falha_keyword"], resumo["falha_ia"]]):
        ax1.text(i, v + 0.3, str(v), ha="center", color=BRANCO, fontweight="bold", fontsize=14)
    ax1.set_title("Apontadas como possível falha", loc="left", fontsize=11)
    ax1.set_ylim(0, max(resumo["falha_keyword"], resumo["falha_ia"]) * 1.25)
    tipos = ["ambos", "só palavras-chave", "só IA", "nenhum"]
    vals = [int((comp["tipo"] == t).sum()) for t in tipos]
    ax2.barh(tipos[::-1], vals[::-1], color=["#9DA5B4", "#3498DB", "#FFCC00", LIMAO])
    for i, v in enumerate(vals[::-1]):
        ax2.text(v + 0.2, i, str(v), va="center", color=BRANCO, fontweight="bold")
    ax2.set_title("Concordância entre os métodos", loc="left", fontsize=11)
    ax2.set_xlim(0, max(vals) * 1.25)
    for ax in (ax1, ax2):
        ax.grid(axis="y" if ax is ax1 else "x", color="#222B3F", linewidth=0.6)
        ax.set_axisbelow(True)
    _finalizar(fig, GRAF / "comparacao_metodos.png", "Comparação: palavras-chave x inteligência artificial")

    # 2. distribuição das categorias --------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 6))
    cats = [c for c in e.CATEGORIAS]
    vals = [resumo["por_categoria"][c] for c in cats]
    wedges, _ = ax.pie(vals, colors=[CORES[c] for c in cats], startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.32, edgecolor=FUNDO, linewidth=3))
    ax.text(0, 0.08, str(resumo["total"]), ha="center", va="center", color=BRANCO, fontsize=34, fontweight="bold")
    ax.text(0, -0.16, "mensagens", ha="center", va="center", color=CINZA, fontsize=11)
    ax.legend(wedges, [f"{c} — {v} ({100 * v / resumo['total']:.0f}%)" for c, v in zip(cats, vals)],
              loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, labelcolor=BRANCO)
    ax.set_title("Classificação da IA por categoria", loc="left")
    _finalizar(fig, GRAF / "distribuicao_categorias.png", "Distribuição das categorias")

    # 3. linha do tempo dos alertas (cenário controlado) --------------------------
    tl_ia = pd.DataFrame(sims["controlado"]["IA"]["linha_do_tempo"])
    tl_pk = pd.DataFrame(sims["controlado"]["PK"]["linha_do_tempo"])
    fig, ax = plt.subplots(figsize=(12, 5.2))
    for y, (nome, tl, metodo) in zip([1, 0], [("IA", tl_ia, "IA"), ("Palavras-chave", tl_pk, "PK")]):
        for a in sims["controlado"][metodo]["alertas"]:
            ax.axvspan(a["inicio_s"], a["momento_s"], ymin=y * 0.5 + 0.08, ymax=y * 0.5 + 0.42, color="#FF4757", alpha=0.18, lw=0)
        conta = tl[tl["conta_falha"]]
        outros = tl[~tl["conta_falha"]]
        ax.scatter(conta["segundo"], [y] * len(conta), s=150, color=[CORES.get(c, CINZA) for c in conta["categoria"]],
                   edgecolor=FUNDO, linewidth=2, zorder=3)
        ax.scatter(outros["segundo"], [y] * len(outros), s=90, color=[CORES.get(c, CINZA) for c in outros["categoria"]],
                   edgecolor=FUNDO, linewidth=1.5, alpha=0.55, zorder=3)
        for _, r in tl.iterrows():
            ax.annotate(r["id_mensagem"], (r["segundo"], y + (0.22 if y else -0.3)), ha="center", fontsize=9, color=CINZA)
        for a in sims["controlado"][metodo]["alertas"]:
            ax.axvline(a["momento_s"], ymin=y * 0.5 + 0.05, ymax=y * 0.5 + 0.45, color="#FF4757", linewidth=2.5, zorder=4)
            ax.text(a["momento_s"] + 0.8, y + 0.1, f"ALERTA T+{a['momento_s']}s\n{len(a['espectadores'])} espectadores", color="#FF4757", fontsize=10, fontweight="bold", va="bottom")
        rec = sims["controlado"][metodo]["recuperacoes_s"]
        for s in rec:
            ax.scatter(s, y, marker="D", s=120, color="#3498DB", edgecolor=BRANCO, zorder=5)
            ax.text(s + 0.8, y - 0.3, f"recuperação T+{s}s", color="#3498DB", fontsize=9)
    ax.set_yticks([0, 1], ["Palavras-chave", "IA"])
    ax.set_ylim(-0.7, 1.7)
    ax.set_xlim(-3, 42)
    ax.set_xlabel("segundos simulados")
    ax.grid(axis="x", color="#222B3F", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_title("Cenário controlado: cada ponto é uma mensagem; círculos grandes contam como relato de falha", loc="left")
    from matplotlib.lines import Line2D
    leg = [Line2D([0], [0], marker="o", color="w", markerfacecolor=CORES[c], markersize=10, label=c) for c in e.CATEGORIAS]
    leg += [Line2D([0], [0], color="#FF4757", lw=2.5, label="alerta gerado"), Line2D([0], [0], marker="D", color="w", markerfacecolor="#3498DB", markersize=9, label="sinal de recuperação")]
    ax.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=6, frameon=False, labelcolor=BRANCO, fontsize=9)
    _finalizar(fig, GRAF / "linha_tempo_alertas.png", "Linha do tempo dos alertas — cenário controlado")

    # 4. evolução dos relatos técnicos (reprodução das 30 mensagens) ---------------
    ev = e.montar_eventos(e.cronograma_30(comp), comp)
    tl30, alertas30 = e.simular(ev, "IA")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 6.4), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
    falha = ev["ia"].eq("FALHA")
    ax1.step(ev["segundo"], falha.cumsum(), where="post", color="#FF4757", linewidth=3)
    ax1.fill_between(ev["segundo"], falha.cumsum(), step="post", color="#FF4757", alpha=0.12)
    for _, r in ev[falha].iterrows():
        ax1.annotate(r["id"], (r["segundo"], int(falha[: r.name + 1].sum())), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8.5, color=CINZA)
    for a in alertas30:
        ax1.axvline(a.disparo, color="#FF4757", linestyle="--", linewidth=2)
        ax1.text(a.disparo + 3, 1, f"ALERTA T+{a.disparo}s", color="#FF4757", fontweight="bold", fontsize=10)
    ax1.set_ylabel("relatos de falha acumulados")
    ax1.set_title("Reprodução das 30 mensagens (uma a cada 5 s): relatos técnicos identificados pela IA", loc="left")
    ax1.grid(axis="y", color="#222B3F", linewidth=0.6)
    ax1.set_axisbelow(True)
    cores = [CORES.get(c, CINZA) for c in ev["ia"]]
    ax2.bar(ev["segundo"], tl30["espectadores_na_janela"], width=3.2, color="#C8FF00", alpha=0.9)
    ax2.axhline(e.MIN_ESPECTADORES, color="#FFCC00", linestyle="--", linewidth=1.5)
    ax2.text(ev["segundo"].min() + 1, e.MIN_ESPECTADORES + 0.15, "limite para alerta: 3 espectadores", color="#FFCC00", fontsize=9)
    ax2.set_ylabel("espectadores distintos\nna janela de 15 s")
    ax2.set_xlabel("segundos simulados")
    ax2.set_yticks(range(0, int(tl30["espectadores_na_janela"].max()) + 2))
    ax2.grid(axis="y", color="#222B3F", linewidth=0.6)
    ax2.set_axisbelow(True)
    _finalizar(fig, GRAF / "evolucao_relatos.png", "Evolução dos relatos técnicos")


def main() -> int:
    SAIDA.mkdir(exist_ok=True)
    comp = e.comparar_metodos(e.carregar_mensagens(), e.carregar_resultado_ia())
    resumo = e.resumo_comparacao(comp)
    tabela_mensagens(comp)
    sims = simulacoes(comp)
    relatorio_quantitativo(comp, resumo, sims)
    graficos(comp, resumo, sims)
    print("evidências geradas em", SAIDA)
    for cenario, m in sims.items():
        for metodo, r in m.items():
            print(f"  {cenario:12s} {metodo}: alertas em {[a['momento_s'] for a in r['alertas']]} s · suprimidos {r['suprimidos_s']} · recuperações {r['recuperacoes_s']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
