# Gabarito — mensagens do chat da live

**Passo 2 · Base: 30 mensagens sintéticas (Passo 1)**

Gabarito de referência para validar a classificação nos próximos passos. Quando as mensagens reais dos voluntários entrarem na base, rotular com exatamente o mesmo critério — só assim a comparação com o gabarito faz sentido.

## 1. Pergunta-guia

> **Essa mensagem é um sinal de problema na transmissão ao vivo (imagem, áudio ou sinal)?**

O que conta é o problema da **live**. Problema do espectador (internet local) e comentário sobre o jogo não contam, mesmo quando usam as mesmas palavras ("travou", "congelou").

## 2. Categorias

**SIM — indica problema na transmissão**

| Categoria | O que é | Exemplos na base |
|---|---|---|
| `relato` | descreve a falha diretamente | 02, 04, 17, 26 |
| `confirmacao` | confirma a falha que outro espectador relatou | 06, 07 |
| `pergunta` | suspeita de falha ou pergunta se já voltou | 10, 24 |
| `normalizacao` | avisa que a transmissão voltou (logo, houve problema) | 08, 21, 30 |

**NÃO — não indica problema na transmissão**

| Categoria | O que é | Exemplos na base |
|---|---|---|
| `jogo` | comentário esportivo: gol, falta, defesa, VAR, juiz | 01, 03, 12, 29 |
| `sem_problema` | espectador assiste normalmente (às vezes comenta reclamações alheias) | 11, 23, 28 |
| `problema_espectador` | falha na internet/aparelho do próprio espectador, não na live | 14 |

## 3. Regras de desempate

1. **Vale o fato relatado, não o tom.** Humor não anula relato de falha (05, 22).
2. **Confirmação e pergunta contam como sinal de problema** (06, 07, 10, 24) — em monitoramento, "travou?" e "aqui também" são sinais tão válidos quanto um relato longo.
3. **"Voltou" conta como problema ocorrido e encerrado** (08, 21, 30).
4. **Problema da internet do espectador não é problema da live** (14).
5. **Contexto de jogo vence a palavra-chave:** "travou/congelou" em lance, desarme, VAR ou juiz = `jogo` (03, 12, 15, 16, 20, 29).
6. **Mensagem anafórica curta depende do contexto do chat** (07): sozinha não é classificável com confiança.

## 4. Gabarito

| ID | Mensagem | Indica problema? | Categoria | Confiança | Justificativa |
|---|---|---|---|---|---|
| 01 | Gol de cabeça, que golaço! | NÃO | jogo | alta | Elogio a gol; nada sobre transmissão |
| 02 | A imagem travou de novo, alguém mais? | SIM | relato | alta | Travamento recorrente ("de novo") + pergunta se outros afetados |
| 03 | Ela travou o chute na hora H, que defesa! | NÃO | jogo | alta | "Travou" = bloqueou o chute (defesa). Armadilha de palavra-chave |
| 04 | Minha tela virou uma foto, mas o áudio segue normal | SIM | relato | alta | "Virou uma foto" = congelamento; áudio ok. Sem palavra-chave |
| 05 | kkkkk o narrador tá mais travado que a imagem | SIM | relato | média | Narrador e imagem "travados" (áudio + vídeo), em tom de brincadeira. Ambígua: pode ser só crítica ao narrador |
| 06 | Aqui também tá parado | SIM | confirmacao | alta | Confirma o problema e relata que o dele também parou |
| 07 | Pra mim também! | SIM | confirmacao | média | Concorda com reclamação anterior; anafórica — isolada é ambígua |
| 08 | Voltou! A imagem voltou agora | SIM | normalizacao | alta | Problema de imagem encerrado |
| 09 | Que falta absurda no meio-campo | NÃO | jogo | alta | Reclamação de falta (jogo) |
| 10 | Travou? | SIM | pergunta | alta | Suspeita de travamento da transmissão |
| 11 | Tá rodando normal aqui, só vocês? | NÃO | sem_problema | alta | Normal para o espectador; pergunta se o problema é só dos outros |
| 12 | O VAR travou a partida inteira, que demora | NÃO | jogo | alta | "Travou" = atrasou a partida (VAR). Armadilha de palavra-chave |
| 13 | Caiu o sinal da live aqui, só o som continua | SIM | relato | alta | Falha de sinal/vídeo com áudio ok. Sem palavra-chave |
| 14 | Minha internet é que travou, não a live | NÃO | problema_espectador | alta | Atribui o problema à própria internet, não à live. Armadilha |
| 15 | Eita, a zagueira travou o ataque inteiro | NÃO | jogo | alta | "Travou" = impediu o ataque (defesa). Armadilha de palavra-chave |
| 16 | Que travada da zaga, o atacante passou fácil | NÃO | jogo | alta | "Travada" = lance de desarme. Armadilha de palavra-chave |
| 17 | Tá congelado aqui, o jogo ficou parado na tela | SIM | relato | alta | Congelamento explícito da imagem |
| 18 | A transmissão congelou no escanteio | SIM | relato | alta | O sujeito é "a transmissão"; o escanteio é só marca temporal |
| 19 | Imagem pixelada e parada, tá complicado | SIM | relato | alta | Pixelação + imagem parada |
| 20 | Esse juiz travou o jogo com cartão atrás de cartão | NÃO | jogo | alta | "Travou" = interrompeu a partida (cartões). Armadilha de palavra-chave |
| 21 | Já voltou, valeu equipe | SIM | normalizacao | alta | Problema encerrado; agradecimento à equipe da transmissão |
| 22 | kkkk minha tela congelou na cara da atacante, que expressão | SIM | relato | baixa | "Minha tela congelou" é falha real; o foco é o humor sobre a jogadora. Caso-limite (ver §6) |
| 23 | Aqui funcionando normal, mas vi reclamação no chat | NÃO | sem_problema | alta | Sem problema para o espectador; comenta as reclamações alheias |
| 24 | Tá rodando de novo? Não sei, faz um tempo parado | SIM | pergunta | alta | Pergunta se voltou + relato de que ficou um tempo parado |
| 25 | Que golaço, minha vó assistindo comigo chorou | NÃO | jogo | alta | Elogio e emoção; nada sobre transmissão |
| 26 | Parou tudo, só o chat anda | SIM | relato | alta | Paralisação total da transmissão; só o chat continua |
| 27 | Congelou no meio da jogada, perdi o gol | SIM | relato | alta | Congelamento + impacto (perdeu o gol) |
| 28 | Tudo ok por aqui | NÃO | sem_problema | alta | Sem problema |
| 29 | Ela congelou na cara do gol! | NÃO | jogo | alta | "Ela congelou" = a jogadora travou na finalização. Armadilha de palavra-chave |
| 30 | Imagem normalizou, mas ficou um tempo ruim | SIM | normalizacao | alta | Confirma o problema passado e a resolução |

## 5. Resumo

| Indica problema? | Total | Por categoria |
|---|---|---|
| **SIM** | **17** | relato 10 · confirmação 2 · pergunta 2 · normalização 3 |
| **NÃO** | **13** | jogo 9 · sem problema 3 · problema do espectador 1 |

**Sensibilidade ao critério** (útil se o Passo 3 definir "problema" de forma mais estreita):

- excluindo confirmações e perguntas → SIM = 13
- excluindo também os "voltou" → SIM = 10

## 6. Casos-limite (valem revisão)

- **22 — o caso mais difícil.** "Minha tela congelou" é um fato de transmissão: a tela congelou de verdade. O foco da mensagem, porém, é a zoeira da expressão da atacante. Mantive **SIM** (o fato ocorreu), com confiança baixa. Se o critério do case for "reclamação" em vez de "relato de falha", 22 vira NÃO e o resumo passa a SIM 16 / NÃO 14. É a linha que mais recomendo revisar.
- **05** — a comparação "mais travado que a imagem" só faz sentido se a imagem também estiver travada; "narrador travado" sugere áudio intermitente. É humor descrevendo uma falha real. Se a leitura for "crítica ao desempenho do narrador", vira NÃO.
- **07** — "Pra mim também!" é anafórica: responde a uma reclamação anterior. No fluxo do chat, confirma problema; isolada, não tem classificação confiável. Em base real, rotular com o contexto ao lado.
- **10 e 24** — são perguntas, não relatos afirmativos. Contam como sinal para monitoramento; se o Passo 3 exigir relato afirmativo, excluí-las.
- **11 e 23** — dizem que está tudo normal, mas respondem a reclamações: não são problema, mas são evidência de que a falha é parcial (não atingiu todos os espectadores).
- **14** — exclui a live como causa. Serve para não superestimar o tamanho do problema: é falha do lado do espectador.

## 7. Nota: palavra-chave sozinha não dá conta

Com o gabarito fechado, dá para medir o baseline de palavra-chave (termos "trav\*" e "congel\*") na base:

- **Falsos positivos (7):** 03, 12, 14, 15, 16, 20, 29 — a palavra aparece, mas o assunto é jogo ou internet do espectador. (A 12 segue o mesmo padrão das armadilhas listadas no Passo 1.)
- **Falsos negativos (10):** 04, 06, 07, 08, 13, 19, 21, 24, 26, 30 — há problema, mas sem os termos ("virou uma foto", "caiu o sinal", "parou tudo"...).
- **Baseline:** precisão de **50%** (7 de 14 mensagens com os termos) e recall de **41%** (7 de 17 mensagens com problema). Números prontos para o slide.
