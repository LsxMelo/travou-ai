# Relatório quantitativo — TRAVOU AÍ?

Todos os números abaixo foram obtidos executando `analise.py` e `evidencias.py` sobre a base de 30 mensagens sintéticas. Nenhuma métrica de acerto (precisão, recall, acurácia) é apresentada porque o gabarito humano está vazio.

## Base e distribuição

- Total de mensagens: **30**
- Distribuição das categorias (IA): **FALHA** 12, **JOGO** 9, **NORMALIZADO** 3, **INCONCLUSIVO** 6
- Possíveis falhas — palavras-chave: **14**
- Possíveis falhas — IA: **12**
- Divergência na identificação de falha: **46.7%** (14 mensagens)
  - só palavras-chave apontam falha: ['03', '10', '12', '14', '15', '16', '20', '29']
  - só a IA aponta falha: ['04', '06', '13', '19', '24', '26']

## Simulação — cenário controlado

### Método: Inteligência artificial
- Alertas gerados: **1**
  - Momento: **T+31 s** · relatos: 3 · espectadores distintos: 3 (D, E, F) · intervalo entre o primeiro e o último relato: 6 s
    - 02 (D, T+25s): A imagem travou de novo, alguém mais?
    - 04 (E, T+29s): Minha tela virou uma foto, mas o áudio segue normal
    - 19 (F, T+31s): Imagem pixelada e parada, tá complicado
- Relatos contabilizados como falha: 4
- Alertas suprimidos por incidente já ativo (s): nenhum
- Sinais de recuperação registrados (s): [37]

### Método: Palavras-chave
- Alertas gerados: **1**
  - Momento: **T+6 s** · relatos: 3 · espectadores distintos: 3 (A, B, C) · intervalo entre o primeiro e o último relato: 6 s
    - 03 (A, T+0s): Ela travou o chute na hora H, que defesa!
    - 12 (B, T+3s): O VAR travou a partida inteira, que demora
    - 15 (C, T+6s): Eita, a zagueira travou o ataque inteiro
- Relatos contabilizados como falha: 6
- Alertas suprimidos por incidente já ativo (s): nenhum
- Sinais de recuperação registrados (s): nenhum

## Simulação — cenário 30 mensagens

### Método: Inteligência artificial
- Alertas gerados: **1**
  - Momento: **T+20 s** · relatos: 3 · espectadores distintos: 3 (B, D, E) · intervalo entre o primeiro e o último relato: 15 s
    - 02 (B, T+5s): A imagem travou de novo, alguém mais?
    - 04 (D, T+15s): Minha tela virou uma foto, mas o áudio segue normal
    - 05 (E, T+20s): kkkkk o narrador tá mais travado que a imagem
- Relatos contabilizados como falha: 12
- Alertas suprimidos por incidente já ativo (s): [25, 90, 130]
- Sinais de recuperação registrados (s): [35, 100, 145]

### Método: Palavras-chave
- Alertas gerados: **1**
  - Momento: **T+20 s** · relatos: 3 · espectadores distintos: 3 (B, C, E) · intervalo entre o primeiro e o último relato: 15 s
    - 02 (B, T+5s): A imagem travou de novo, alguém mais?
    - 03 (C, T+10s): Ela travou o chute na hora H, que defesa!
    - 05 (E, T+20s): kkkkk o narrador tá mais travado que a imagem
- Relatos contabilizados como falha: 14
- Alertas suprimidos por incidente já ativo (s): [70, 75, 80, 85, 95]
- Sinais de recuperação registrados (s): nenhum
