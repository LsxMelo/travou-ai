# TRAVOU AÍ? · Central Inteligente de Monitoramento

Protótipo para processo seletivo (Tecnologia · LiveMode): detecta possíveis congelamentos de imagem em
transmissões esportivas a partir dos comentários dos espectadores, comparando um método de **palavras-chave**
com um método de **inteligência artificial**, e simulando a operação em uma central de monitoramento.

> Protótipo experimental com mensagens sintéticas e classificações previamente produzidas por inteligência
> artificial. A reprodução ao vivo é simulada. Nenhuma classificação de IA é apresentada como validação humana.

## Stack

Python · Streamlit · Pandas · Plotly · Scikit-learn (sem API paga, sem acesso ao YouTube, sem logotipos oficiais).

## Execução

```bash
python -m venv .venv && source .venv/bin/activate     # opcional, recomendado
pip install -r requirements.txt
streamlit run app.py                                   # interface (abre em http://localhost:8501)
python analise.py                                      # comparação + simulação + relatório (linha de comando)
python -m unittest testes.py                           # testes automatizados do motor
```

## Estrutura

```
TRAVOU_AI/
├── app.py                 # interface Streamlit (menu, CSS, páginas)
├── analise.py             # ETAPA 2/3: comparação dos métodos, simulação, relatório
├── testes.py              # ETAPA 5: 20 testes automatizados
├── requirements.txt
├── travou/
│   ├── engine.py          # regras: palavras-chave, categorias da IA, motor de alerta, métricas
│   ├── sessao.py          # estado da simulação ao vivo e histórico de alertas
│   ├── theme.py           # identidade visual (CSS) e componentes
│   └── pages/             # monitor, analise, comparacao, historico, validacao, sobre
├── dados/
│   ├── mensagens.csv      # id,mensagem (30 mensagens sintéticas)
│   ├── resultado_ia.csv   # id;mensagem;ia;justificativa_ia (classificação produzida por IA)
│   ├── gabarito.csv       # id,mensagem,humana,justificativa,ia  → colunas humanas começam vazias
│   ├── comparacao.csv     # gerado por analise.py
│   └── simulacao.csv      # gerado por analise.py
└── resultados/
    ├── relatorio.md       # resultados efetivamente obtidos
    └── resumo.json
```

## Métodos

| Método | Regra |
|---|---|
| **A — Palavras-chave** | toda mensagem com palavra iniciada por `trav` ou `congel` (sem diferenciar maiúsculas) |
| **B — IA** | categorias `FALHA`, `JOGO`, `NORMALIZADO`, `INCONCLUSIVO` recebidas em `resultado_ia.csv` |

## Regra de alerta (simulação)

Alerta quando **≥ 3 espectadores distintos** relatam congelamento em uma **janela móvel de 15 s**, com:

- no máximo um relato por espectador dentro da janela;
- comentários de jogo e mensagens inconclusivas não contam (método IA);
- normalizações são registradas como **sinal de recuperação**, mas não encerram o incidente;
- nenhum alerta duplicado enquanto o incidente está ativo;
- decisão final com um operador humano (confirmar · não reproduzido · marcar como resolvido).

## Páginas da interface

1. **Monitoramento ao vivo** — chat simulado, controles (iniciar, pausar, continuar, reiniciar, avançar; 1x/2x/5x),
   cenário controlado ou reprodução das 30 mensagens, método IA ou palavras-chave, card de alerta e linha do tempo.
2. **Análise de dados** — rosca das categorias, evolução dos relatos técnicos, lista filtrável das mensagens.
3. **Comparação IA x Palavras-chave** — barras, divergências nos dois sentidos, momentos de alerta por método,
   métricas de acerto (somente após validação humana completa).
4. **Histórico de alertas** — alertas gerados nas simulações, com status e evidências (download em CSV).
5. **Validação humana** — uma mensagem por vez, sem revelar a resposta da IA; salva em `dados/validacao_humana.csv`
   e preenche a coluna `humana` do gabarito; ao final das 30, exibe acurácia, precisão, recall, F1, FP, FN e matrizes de confusão.
6. **Sobre o projeto** — método, dados, transparência, limitações e como executar.

Importação/exportação na barra lateral: upload de CSV (`id,mensagem,ia[,justificativa_ia]`), download das
classificações, do histórico de alertas e do relatório de comparação.

## Resultados obtidos (execução de `analise.py` nesta base)

- 30 mensagens · IA: FALHA 12, JOGO 9, INCONCLUSIVO 6, NORMALIZADO 3.
- Possíveis falhas: palavras-chave 14 · IA 12 · divergência em 14 mensagens (46,7%).
- Palavras-chave apontam falha e a IA não: 03, 10, 12, 14, 15, 16, 20, 29 (comentários de jogo, pergunta isolada, internet do espectador).
- IA aponta falha e as palavras-chave não: 04, 06, 13, 19, 24, 26 (sem as palavras-chave: "virou uma foto", "caiu o sinal", "parou tudo"...).
- Cenário controlado: **IA dispara em T+31 s** (3 espectadores, intervalo de 6 s) e registra recuperação em T+37 s;
  **palavras-chave disparam em T+6 s** (falso alerta: três comentários de jogo com "travou") e, com o incidente falso
  ainda ativo, suprimem o alerta real de T+31 s.
- Métricas de acerto: não calculadas — o gabarito humano ainda não foi preenchido.
- Testes automatizados: 20 de 20 aprovados.
