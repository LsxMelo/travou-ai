"""
analise.py — ETAPA 2 e 3 do projeto TRAVOU AÍ?

Executa, sem interface gráfica:
  1. comparação entre MÉTODO A (palavras-chave) e MÉTODO B (IA) nas 30 mensagens;
  2. simulação do cenário controlado com os dois métodos (regra dos 3 espectadores / 15 s);
  3. métricas de acerto — SOMENTE se dados/gabarito.csv tiver a coluna 'humana' completa.

Saídas (em dados/ e resultados/):
  - comparacao.csv   — decisão de cada método por mensagem e tipo de divergência
  - simulacao.csv    — linha do tempo da simulação para os dois métodos
  - resumo.json      — números consolidados
  - relatorio.md     - relatório legível dos resultados efetivamente obtidos

Uso:  python analise.py
"""
from __future__ import annotations

import json

import pandas as pd

from travou import engine as e


def main() -> int:
    mensagens = e.carregar_mensagens()
    resultado_ia = e.carregar_resultado_ia()
    comp = e.comparar_metodos(mensagens, resultado_ia)
    resumo = e.resumo_comparacao(comp)

    # ---- ETAPA 2: comparação --------------------------------------------- #
    e.salvar_csv(
        comp[["id", "mensagem", "ia", "keyword", "ia_falha", "palavras_chave", "tipo", "diverge", "justificativa_ia"]],
        e.DADOS / "comparacao.csv",
    )

    # ---- ETAPA 3: simulação (cenário controlado) -------------------------- #
    eventos = e.montar_eventos(e.cronograma_controlado(), comp)
    linhas, alertas = [], {}
    for metodo in ("IA", "PK"):
        tl, al = e.simular(eventos, metodo)
        tl["metodo"] = metodo
        linhas.append(tl)
        alertas[metodo] = [a.to_dict() for a in al]
    simulacao = pd.concat(linhas, ignore_index=True)
    e.salvar_csv(simulacao, e.DADOS / "simulacao.csv")

    resumo["simulacao"] = {
        m: [
            {k: a[k] for k in ("disparo", "inicio", "n_relatos", "n_espectadores", "intervalo_s", "evidencia")}
            for a in alertas[m]
        ]
        for m in alertas
    }
    resumo["recuperacoes"] = {
        m: simulacao[(simulacao["metodo"] == m) & simulacao["recuperacao"]]["segundo"].tolist() for m in alertas
    }

    # ---- Métricas: só com gabarito humano válido -------------------------- #
    metricas, motivo = None, None
    try:
        metricas = e.metricas_com_gabarito(comp, e.carregar_gabarito())
    except ValueError as exc:
        motivo = str(exc)
    if metricas:
        resumo["metricas"] = {"ia": metricas["ia"], "keyword": metricas["keyword"]}
        e.salvar_csv(metricas["matriz_ia"], e.RESULTADOS / "matriz_confusao_ia.csv")

    e.RESULTADOS.mkdir(exist_ok=True)
    (e.RESULTADOS / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- Relatório legível ----------------------------------------------- #
    linhas_md = [
        "# Relatório — TRAVOU AÍ? (análise automática)",
        "",
        "## Comparação IA x palavras-chave (30 mensagens)",
        f"- Total de mensagens: **{resumo['total']}**",
        f"- Por categoria (IA): " + ", ".join(f"{k} {v}" for k, v in resumo["por_categoria"].items()),
        f"- Possíveis falhas — palavras-chave: **{resumo['falha_keyword']}**",
        f"- Possíveis falhas — IA: **{resumo['falha_ia']}**",
        f"- Divergência na identificação de FALHA: **{resumo['divergencia_pct']}%** ({resumo['divergentes']} mensagens)",
        f"- Palavras-chave diz falha e IA não (ids): {resumo['so_keyword']}",
        f"- IA diz falha e palavras-chave não (ids): {resumo['so_ia']}",
        "",
        "## Simulação do cenário controlado (3 espectadores distintos em 15 s)",
    ]
    for m, nome in e.METODOS.items():
        als = resumo["simulacao"][m]
        if als:
            for a in als:
                linhas_md.append(
                    f"- **{nome}**: alerta em t={a['disparo']} s — {a['n_espectadores']} espectadores, "
                    f"{a['n_relatos']} relatos, intervalo de {a['intervalo_s']} s"
                )
        else:
            linhas_md.append(f"- **{nome}**: nenhum alerta")
        rec = resumo["recuperacoes"][m]
        linhas_md.append(f"  - Sinais de recuperação registrados (s): {rec or 'nenhum'}")
    linhas_md += ["", "## Métricas de acerto"]
    if metricas:
        for m in ("ia", "keyword"):
            mt = metricas[m]
            linhas_md.append(
                f"- **{e.METODOS[m]}**: acurácia {mt['acuracia']:.2f} · precisão {mt['precisao']:.2f} · "
                f"recall {mt['recall']:.2f} · F1 {mt['f1']:.2f} · FP {mt['fp']} · FN {mt['fn']}"
            )
    else:
        linhas_md.append(f"- Não calculadas: {motivo}")
    (e.RESULTADOS / "relatorio.md").write_text("\n".join(linhas_md) + "\n", encoding="utf-8")

    print("\n".join(linhas_md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
