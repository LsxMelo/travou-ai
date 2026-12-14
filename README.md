# Travou Aí? · Central Inteligente de Monitoramento

Protótipo de inteligência artificial aplicada ao monitoramento de experiências de espectadores em transmissões
esportivas ao vivo: identifica possíveis congelamentos de imagem a partir dos comentários do chat e compara um
método de **palavras-chave** com um método de **inteligência artificial**.

> Protótipo experimental com mensagens sintéticas e classificações previamente produzidas por inteligência
> artificial. A reprodução ao vivo é simulada.

## Executar o aplicativo

```bash
pip install -r TRAVOU_AI/requirements.txt
streamlit run TRAVOU_AI/app.py
```

Para o Streamlit Community Cloud: repositório público, arquivo de requisitos `TRAVOU_AI/requirements.txt`
e caminho do aplicativo `TRAVOU_AI/app.py`.

## Outros comandos

```bash
python TRAVOU_AI/analise.py              # comparação dos métodos, simulação e relatório
python -m unittest discover -s TRAVOU_AI # testes automatizados (20)
python TRAVOU_AI/evidencias.py           # tabelas, relatório quantitativo e gráficos (requer matplotlib)
```

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `TRAVOU_AI/` | Aplicativo Streamlit (`app.py`), motor de regras e métricas (`travou/engine.py`), análise, testes e dados |
| `EVIDENCIAS_CASE/` | Tabela das 30 mensagens, relatório quantitativo, gráficos, capturas de tela, aprendizados e escopo |
| `apresentacao/` | Fontes da apresentação do case (conteúdo e renderizadores HTML/PPTX) |

## Dados

- `TRAVOU_AI/dados/mensagens.csv` — 30 mensagens sintéticas de um chat fictício.
- `TRAVOU_AI/dados/resultado_ia.csv` — classificação produzida por IA (não é validação humana).
- `TRAVOU_AI/dados/gabarito.csv` — colunas `humana` e `justificativa` vazias, para validação humana posterior.

## Metodologia resumida

- **Método A (palavras-chave):** toda mensagem com palavra iniciada por `trav` ou `congel`.
- **Método B (IA):** categorias FALHA, JOGO, NORMALIZADO e INCONCLUSIVO.
- **Alerta:** ao menos 3 espectadores distintos relatando congelamento em uma janela móvel de 15 segundos,
  com decisão final de um operador humano.
