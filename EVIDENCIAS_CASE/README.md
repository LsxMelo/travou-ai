# EVIDENCIAS_CASE

Evidências técnicas do protótipo **TRAVOU AÍ? · Central Inteligente de Monitoramento**.

Todos os números, gráficos e capturas desta pasta foram obtidos executando o projeto em `TRAVOU_AI/` nesta
mesma sessão. Nada foi inventado: o que não pôde ser obtido está declarado como tal.

## Conteúdo

| Arquivo | O que é |
|---|---|
| `tabela_mensagens.csv` / `.md` | As 30 mensagens: palavras-chave x IA, justificativa da IA e divergência entre os métodos |
| `relatorio_quantitativo.md` / `.json` | Totais, distribuição das categorias, relatos por método, divergência e todos os alertas das simulações (momento, mensagens, autores) |
| `graficos/comparacao_metodos.png` | Comparação entre IA e palavras-chave |
| `graficos/distribuicao_categorias.png` | Distribuição das categorias |
| `graficos/linha_tempo_alertas.png` | Linha do tempo dos alertas (cenário controlado) |
| `graficos/evolucao_relatos.png` | Evolução dos relatos técnicos (reprodução das 30 mensagens) |
| `capturas/01…09.png` | Capturas de tela reais do aplicativo em funcionamento (Playwright/Chromium headless) |
| `relatorio_aprendizados.md` | Confusões das palavras-chave, relatos da IA sem palavra-chave, casos ambíguos, possíveis erros da IA, limitações, melhorias no prompt e próximos passos |
| `tabela_escopo.md` / `.csv` | O que foi desenvolvido · executado · simulado · proposto |
| `execucao_testes.txt` | Saída real de `python -m unittest testes.py` |
| `execucao_analise.txt` | Saída real de `python analise.py` |
| `execucao_evidencias.txt` | Saída real de `python evidencias.py` |

## Ressalvas de método

- **Base sintética:** 30 mensagens escritas para o case. Horários e espectadores das simulações são fictícios.
- **Classificações de IA:** a coluna "Classificação IA" foi produzida por um modelo de linguagem. **Não é validação humana** e não deve ser apresentada como tal.
- **Sem métricas de acerto:** precisão, recall, acurácia e F1 exigem gabarito humano; a coluna `humana` do gabarito está vazia, portanto nada disso foi calculado.
- **Divergência ≠ erro:** uma divergência entre IA e palavras-chave indica apenas que os métodos decidiram de forma diferente.

## Como reproduzir

```bash
cd TRAVOU_AI
pip install -r requirements.txt            # + pip install matplotlib playwright (evidências)
streamlit run app.py                       # deixa o aplicativo em http://127.0.0.1:8501
python analise.py && python -m unittest testes.py
python evidencias.py                       # tabelas, relatório quantitativo e gráficos
python capturas.py                         # capturas de tela (requer o app rodando)
```
