# Travou Aí? · Central Inteligente de Monitoramento

**Site do protótipo** (Python + Streamlit): monitora comentários do chat de uma transmissão esportiva ao vivo,
classifica cada mensagem com inteligência artificial e alerta a operação quando vários espectadores relatam
congelamento de imagem em poucos segundos.

> Protótipo experimental com mensagens sintéticas e classificações previamente produzidas por inteligência
> artificial. A reprodução ao vivo é simulada.

## Abrir o site

```bash
pip install -r requirements.txt
streamlit run app.py
```

O aplicativo abre em `http://localhost:8501` com seis páginas:

| Página | O que mostra |
|---|---|
| **Monitoramento ao vivo** | Chat simulado, classificação por mensagem, indicadores, card de alerta e ações do operador |
| **Análise de dados** | Distribuição das categorias e evolução dos relatos técnicos |
| **Comparação IA x Palavras-chave** | Onde cada método acerta e erra, e quando cada um dispara alertas |
| **Histórico de alertas** | Incidentes registrados nas simulações, com status e evidências |
| **Validação humana** | Classificação manual das 30 mensagens; ao final, métricas comparativas |
| **Sobre o projeto** | Método, dados, transparência e limitações |

Controles: iniciar, pausar, continuar, avançar mensagem e reiniciar; velocidade 1x, 2x e 5x; cenário controlado
ou reprodução das 30 mensagens; método por IA ou por palavras-chave.

## Hospedar o site (Streamlit Community Cloud)

1. Torne o repositório público (*Settings → Danger Zone → Change visibility*).
2. Em [share.streamlit.io](https://share.streamlit.io), clique em *New app* e selecione este repositório.
3. Mantenha a branch `main` e o caminho `app.py` (o `requirements.txt` já está na raiz).

## Outros comandos

```bash
python analise.py                 # comparação dos métodos, simulação e relatório (resultados/relatorio.md)
python -m unittest testes.py      # 20 testes automatizados do motor
python evidencias.py              # tabelas, relatório quantitativo e gráficos (requer matplotlib)
python capturas.py                # capturas de tela do site (requer o app rodando e playwright)
```

## Como funciona

- **Método A — palavras-chave:** toda mensagem com palavra iniciada por `trav` ou `congel` vira possível falha.
- **Método B — IA:** cada mensagem é classificada em FALHA, JOGO, NORMALIZADO ou INCONCLUSIVO.
- **Alerta:** ao menos 3 espectadores distintos relatam congelamento em uma janela móvel de 15 segundos.
  Um relato por espectador por janela; comentários de jogo e mensagens inconclusivas não contam; uma normalização
  é registrada como recuperação mas não encerra o incidente; nada de alerta duplicado com incidente ativo.
  A decisão final é de um operador humano (confirmar, não reproduzido ou resolver).

## Estrutura

```
app.py                 # site (Streamlit)
travou/
  engine.py            # regras: palavras-chave, categorias, motor de alerta, métricas
  sessao.py            # estado da simulação e histórico de alertas
  theme.py             # identidade visual (CSS)
  pages/               # páginas do site
dados/
  mensagens.csv        # 30 mensagens sintéticas
  resultado_ia.csv     # classificação produzida por IA (não é validação humana)
  gabarito.csv         # colunas humana/justificativa vazias, para validação humana
  comparacao.csv, simulacao.csv
resultados/            # relatorio.md e resumo.json gerados por analise.py
EVIDENCIAS_CASE/       # tabelas, gráficos, capturas de tela e relatórios do case
exploratorio/          # primeiro gabarito exploratório produzido por IA (referência histórica)
```

## Transparência

- As classificações exibidas como "IA" foram produzidas por um modelo de linguagem e **não são validação humana**.
- Métricas de acerto (acurácia, precisão, recall, F1, matriz de confusão) só aparecem depois que a página
  **Validação humana** for preenchida.
- Horários e espectadores das simulações são fictícios. Sem API paga, sem acesso ao YouTube, sem logotipos oficiais.
