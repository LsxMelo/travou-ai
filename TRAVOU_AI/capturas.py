"""
capturas.py — capturas de tela reais do aplicativo em funcionamento (Playwright + Chromium headless)

Gera EVIDENCIAS_CASE/capturas/*.png a partir do Streamlit em execução em http://127.0.0.1:8501.
Uso:  python capturas.py
"""
from __future__ import annotations

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = os.environ.get("TRAVOU_URL", "http://127.0.0.1:8501")
SAIDA = Path(__file__).resolve().parent.parent / "EVIDENCIAS_CASE" / "capturas"
AVANÇAR = "▶| Avançar mensagem"


def ir(pg, item: str) -> None:
    """Troca de página pelo menu lateral e aguarda a nova renderização."""
    pg.get_by_text(item, exact=True).click()
    pg.wait_for_timeout(3500)


def avancar(pg, n: int) -> None:
    for _ in range(n):
        pg.get_by_text(AVANÇAR, exact=True).click()
        pg.wait_for_timeout(1300)
    pg.wait_for_timeout(1500)


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        pg = navegador.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1)
        pg.goto(URL, wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(5000)

        # 1. dashboard inicial (16:9)
        pg.screenshot(path=SAIDA / "01_dashboard_inicial.png")
        # capturas de conteúdo: viewport mais alto porque o Streamlit rola em um contêiner interno
        pg.set_viewport_size({"width": 1600, "height": 1250})
        pg.wait_for_timeout(1200)
        # 2. chat em reprodução (5 mensagens reveladas, até T+29 s, ainda sem alerta)
        avancar(pg, 5)
        pg.screenshot(path=SAIDA / "02_chat_reproduzido.png",)
        # 3. alerta técnico acionado (T+31 s: três espectadores distintos em 6 s)
        avancar(pg, 2)
        pg.screenshot(path=SAIDA / "03_alerta_tecnico_acionado.png",)
        # 4. mesma simulação até o fim, com sinal de recuperação e ação do operador
        avancar(pg, 2)
        pg.get_by_text("✓ Confirmar incidente").click()
        pg.wait_for_timeout(2000)
        pg.screenshot(path=SAIDA / "04_alerta_confirmado_pelo_operador.png",)

        # 5. método de palavras-chave: falso alerta em T+6 s (comentários de jogo com "travou")
        pg.get_by_role("combobox", name="Método de detecção").click()
        pg.wait_for_timeout(1000)
        pg.get_by_role("option", name="Palavras-chave (trav / congel)").click()
        pg.wait_for_timeout(1500)
        avancar(pg, 3)
        pg.screenshot(path=SAIDA / "05_alerta_falso_palavras_chave.png",)

        # 6. comparação entre os métodos
        ir(pg, "● Comparação IA x Palavras-chave")
        pg.screenshot(path=SAIDA / "06_comparacao_metodos.png",)
        # 7. análise de dados
        ir(pg, "● Análise de dados")
        pg.screenshot(path=SAIDA / "07_analise_dados.png",)
        # 8. histórico de incidentes
        ir(pg, "● Histórico de alertas")
        pg.screenshot(path=SAIDA / "08_historico_incidentes.png",)
        # 9. validação humana (coluna humana ainda vazia)
        ir(pg, "● Validação humana")
        pg.screenshot(path=SAIDA / "09_validacao_humana.png",)
        navegador.close()
    print("capturas geradas em", SAIDA)


if __name__ == "__main__":
    main()
