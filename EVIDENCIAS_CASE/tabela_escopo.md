# Tabela de escopo — o que é o quê

| Item | Classificação | Evidência |
|---|---|---|
| Motor de classificação (palavras-chave x IA), regras de alerta e métricas | **Desenvolvido** | `TRAVOU_AI/travou/engine.py` |
| Interface Streamlit com 6 páginas, CSS próprio, simulação ao vivo, alertas, validação humana | **Desenvolvido** | `TRAVOU_AI/app.py`, `travou/pages/` |
| Script de comparação e simulação com relatório | **Desenvolvido** | `TRAVOU_AI/analise.py` |
| 20 testes automatizados do motor | **Desenvolvido e executado** | `execucao_testes.txt` (20/20 OK) |
| Geração de tabelas, relatório quantitativo e gráficos | **Desenvolvido e executado** | `TRAVOU_AI/evidencias.py`, `execucao_evidencias.txt` |
| Capturas de tela do aplicativo | **Desenvolvido e executado** | `TRAVOU_AI/capturas.py`, `capturas/01…09.png` |
| Classificação das 30 mensagens pela IA | **Executado** (uma execução de modelo de linguagem) | `TRAVOU_AI/dados/resultado_ia.csv` |
| Comparação entre métodos (14 de 30 mensagens divergem, 46,7%) | **Executado** | `relatorio_quantitativo.md` |
| Cenário controlado: alerta da IA em T+31 s, alerta das palavras-chave em T+6 s | **Simulado** (horários e espectadores fictícios) | `relatorio_quantitativo.md`, `graficos/linha_tempo_alertas.png` |
| Reprodução das 30 mensagens com alertas em T+20 s | **Simulado** (ritmo de 5 s e autores fictícios) | `relatorio_quantitativo.json` |
| Indicadores do dashboard, chat e card de alerta | **Simulado** (reprodução ao vivo é simulada) | `capturas/01…05.png` |
| Ações do operador (confirmar, não reproduzido, resolver) | **Desenvolvido**; funcionamento verificado em teste headless | `TRAVOU_AI/testes.py`, `capturas/04_alerta_confirmado_pelo_operador.png` |
| Validação humana das 30 mensagens | **Desenvolvido** (página pronta); **não executada** — coluna `humana` vazia | `TRAVOU_AI/dados/gabarito.csv` |
| Acurácia, precisão, recall, F1, matriz de confusão | **Desenvolvido** (código pronto); **não calculados** sem gabarito humano | `engine.metricas_com_gabarito` |
| Validação do modelo com pessoas, testes com voluntários, piloto em transmissão autorizada | **Proposta futura** | Roadmap da apresentação |
| Indicadores futuros (tempo de identificação, precisão, cobertura, custo, alertas indevidos) | **Proposta futura** — nenhuma meta foi alcançada ou medida | Roadmap da apresentação |
| Qualquer dado interno da LiveMode | **Não utilizado** — nenhuma informação interna foi inventada ou assumida | — |
