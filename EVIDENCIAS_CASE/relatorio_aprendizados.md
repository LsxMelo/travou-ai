# Relatório de aprendizados — TRAVOU AÍ?

Base analisada: 30 mensagens sintéticas classificadas pelo Método A (palavras iniciadas por `trav`/`congel`) e pelo
Método B (IA, categorias FALHA / JOGO / NORMALIZADO / INCONCLUSIVO). **Não há gabarito humano**: o que segue são
leituras dos dados, não medições de acerto. Divergência entre os métodos não é, por si, erro de qualquer um deles.

## 1. Casos em que as palavras-chave confundem futebol com problema técnico

O Método A aponta "possível falha" para toda palavra iniciada por `trav` ou `congel`. Na base, 8 mensagens são
apontadas só por ele — em 6 delas o verbo descreve um lance:

| ID | Mensagem | Assunto real | Categoria da IA |
|---|---|---|---|
| 03 | Ela travou o chute na hora H, que defesa! | defesa | JOGO |
| 12 | O VAR travou a partida inteira, que demora | arbitragem | JOGO |
| 15 | Eita, a zagueira travou o ataque inteiro | defesa | JOGO |
| 16 | Que travada da zaga, o atacante passou fácil | desarme | JOGO |
| 20 | Esse juiz travou o jogo com cartão atrás de cartão | arbitragem | JOGO |
| 29 | Ela congelou na cara do gol! | finalização perdida | JOGO |

Os outros dois casos não são futebol, mas também não são falha comprovada da transmissão: **10** ("Travou?") é uma
pergunta isolada e **14** ("Minha internet é que travou, não a live") atribui o problema à conexão do próprio espectador.

Consequência observada na simulação do cenário controlado: as mensagens 03, 12 e 15, enviadas por três espectadores
diferentes em T+0, T+3 e T+6 s, fizeram o Método A gerar um **alerta falso em T+6 s** — e, com esse incidente ativo,
o alerta real de T+31 s foi **suprimido** ("alerta suprimido (incidente ativo)").

## 2. Casos em que a IA identificou relatos sem palavra-chave

Seis mensagens foram apontadas só pela IA. Nenhuma contém `trav` ou `congel`:

| ID | Mensagem | Categoria da IA | Justificativa da IA |
|---|---|---|---|
| 04 | Minha tela virou uma foto, mas o áudio segue normal | FALHA | metáfora: tela virou foto = imagem congelada |
| 06 | Aqui também tá parado | FALHA | relato de paralisação para este espectador |
| 13 | Caiu o sinal da live aqui, só o som continua | FALHA | queda de sinal: imagem paralisada, áudio segue |
| 19 | Imagem pixelada e parada, tá complicado | FALHA | pixelação + imagem parada |
| 24 | Tá rodando de novo? Não sei, faz um tempo parado | FALHA | pergunta acompanhada de relato |
| 26 | Parou tudo, só o chat anda | FALHA | paralisação total |

São exatamente os casos em que uma busca por palavras-chave produz falsos negativos.

## 3. Casos ambíguos (decisão depende de critério)

- **05** — "kkkkk o narrador tá mais travado que a imagem": humor; a comparação pressupõe imagem travada, mas o foco é o narrador. A IA classificou FALHA; poderia ser INCONCLUSIVO.
- **07** — "Pra mim também!": anafórica, sem conteúdo próprio. Pela regra de análise individual, INCONCLUSIVO; no fluxo do chat, confirma um problema.
- **22** — "kkkk minha tela congelou na cara da atacante, que expressão": a tela congelou de fato (FALHA), mas a intenção é humor sobre a jogadora.
- **24** — pergunta ("tá rodando de novo?") com relato ("faz um tempo parado"): a regra do prompt manda classificar como FALHA quando há relato explícito.
- **10, 11, 23, 28** — pergunta isolada ou normalidade do espectador: INCONCLUSIVO (sem informação suficiente sobre falha ou recuperação).

## 4. Possíveis erros da IA (hipóteses, não confirmadas)

Sem validação humana, estes são pontos onde um revisor poderia discordar da IA:

1. **05** pode ser apenas crítica ao narrador (áudio/desempenho), não falha de imagem.
2. **22** pode ser lida como humor sem intenção de relatar problema — embora o fato relatado seja um congelamento.
3. **24** pode descrever um problema já superado ("tá rodando de novo?"), e não uma falha atual.
4. **06** é curto e dependente de contexto ("aqui também"); a IA assumiu que "parado" se refere à transmissão.
5. Classificações foram produzidas em uma única execução de um modelo de linguagem: outra execução pode variar.

## 5. Limitações da solução

- Base **sintética e pequena** (30 mensagens), escrita para o caso; não representa volume, ritmo, gírias, emojis ou ruído de um chat real.
- Horários e espectadores das simulações são **fictícios**; os alertas dependem desses parâmetros.
- Regra de **3 espectadores em 15 s** é um parâmetro de demonstração, não calibrado com dados reais.
- **Sem gabarito humano**, não há acurácia, precisão, recall ou F1 — apenas distribuição e divergência entre métodos.
- O método de palavras-chave também captura palavras como "travessia" (toda palavra iniciada por `trav`).
- A IA pode variar entre execuções e não foi ajustada (fine-tuning) para o domínio.
- Privacidade: chat real contém dados pessoais; qualquer implementação exige anonimização e conformidade com a LGPD.

## 6. Melhorias para uma segunda versão do prompt

1. Tratar explicitamente **humor com relato real** (22) versus **humor sem relato** — definir se o fato relatado prevalece.
2. Instruir sobre **mensagens anafóricas** ("pra mim também"): classificar como INCONCLUSIVO ou exigir contexto anterior.
3. Distinguir **falha atual** de **falha passada superada** ("ficou um tempo ruim, agora normalizou").
4. Classificar o **tipo de falha** (imagem, áudio, sinal) para enriquecer o alerta.
5. Pedir **grau de confiança** e aceitar "incerto" quando faltar evidência.
6. Incluir **exemplos-guia** (few-shot) com os casos-limite deste experimento: 03, 04, 14, 22, 24, 29.
7. Exigir **saída estruturada** (JSON com categoria, justificativa curta e termos que sustentam a decisão).
8. Reforçar a regra de **internet do espectador** (14) e de **pergunta isolada** (10).

## 7. Próximos passos para uma implementação real

1. **Validação humana** das mensagens por 2–3 anotadores independentes, com medida de acordo entre eles.
2. Base **real e anonimizada** de chat (LGPD), com amostragem por tipo de transmissão e tamanho de audiência.
3. Calibração da **janela e do limite** de espectadores com falhas conhecidas e tempos reais.
4. Testes controlados com **falhas induzidas** e voluntários, medindo tempo de detecção e alertas indevidos.
5. Piloto em **modo sombra** (sem interferir na operação), com operadores validando os alertas.
6. Avaliar **custo e latência** por hora de transmissão e monitorar a deriva do modelo ao longo do tempo.
