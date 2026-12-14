"""
travou/pages/sobre.py — página "Sobre o projeto"
"""
from __future__ import annotations

import streamlit as st

from travou import engine as e
from travou import theme as t


def render() -> None:
    st.markdown("<h2 style='color:#C8FF00'>TRAVOU AÍ? · Central Inteligente de Monitoramento</h2>", unsafe_allow_html=True)
    st.markdown(
        "Protótipo para um processo seletivo na área de Tecnologia da LiveMode: detectar possíveis congelamentos de imagem "
        "em transmissões esportivas a partir dos comentários dos espectadores, comparando um método simples de **palavras-chave** "
        "com um método de **inteligência artificial**.", unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("<div class='card'><h3>Como funciona</h3>", unsafe_allow_html=True)
        st.markdown(
            """
1. **Classificação de cada mensagem** em FALHA, JOGO, NORMALIZADO ou INCONCLUSIVO.
   - *Método A — palavras-chave:* toda mensagem com palavra iniciada por **trav** ou **congel** vira candidato a falha.
   - *Método B — IA:* interpreta contexto, gírias, humor e metáforas ("minha tela virou uma foto" é falha; "o VAR travou a partida" é jogo).
2. **Regra de alerta:** ao menos **3 espectadores distintos** relatando congelamento em uma **janela móvel de 15 s**.
3. **Resguardos:** um relato por espectador por janela, comentários de jogo e mensagens inconclusivas não contam,
   normalizações são registradas como recuperação (sem encerrar o incidente) e não há alerta duplicado enquanto o incidente está ativo.
4. **Decisão humana:** o operador confirma, marca como não reproduzido ou resolve. O sistema apenas sugere a verificação em dispositivo e rede independentes.
""",
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='card'><h3>Dados e transparência</h3>", unsafe_allow_html=True)
        st.markdown(
            """
- **30 mensagens sintéticas** escritas para o case (chat de uma live fictícia: Brasil 1 x 0 França, Copa do Mundo Feminina 2027).
- As classificações exibidas como **IA foram produzidas por um modelo de linguagem** em conversa independente; **não são validação humana**.
- A coluna `humana` do gabarito começa vazia e só é preenchida na página **Validação humana**.
- Métricas de acerto (acurácia, precisão, recall, F1, FP, FN, matriz de confusão) **só aparecem** após a validação humana completa.
- A reprodução ao vivo é **simulada** (horários e espectadores fictícios). Nenhum dado real de audiência é usado.
- Sem API paga, sem acesso ao YouTube, sem logotipos oficiais de LiveMode, CazéTV ou FIFA.
""",
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div><div class='card'><h3>Limitações conhecidas</h3>", unsafe_allow_html=True)
    st.markdown(
        """
- Base pequena e sintética: os números servem para demonstrar o método, não para generalizar.
- O método de palavras-chave não distingue contexto — os comentários de jogo com "travou" geram alertas falsos na simulação.
- Mensagens muito curtas e anafóricas ("Pra mim também!") dependem do contexto do chat e foram tratadas como inconclusivas.
- Janela e limite (15 s / 3 espectadores) são parâmetros de demonstração; em produção seriam calibrados com dados reais.
""",
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div><div class='card'><h3>Estrutura e execução</h3>", unsafe_allow_html=True)
    st.code(
        "TRAVOU_AI/\n"
        "├── app.py               # interface Streamlit\n"
        "├── analise.py           # comparação + simulação + relatório (linha de comando)\n"
        "├── testes.py            # testes automatizados do motor\n"
        "├── travou/              # engine (regras, métricas), sessao (estado), theme (CSS), pages/\n"
        "├── dados/               # mensagens.csv, resultado_ia.csv, gabarito.csv, comparacao.csv, simulacao.csv\n"
        "└── resultados/          # relatorio.md, resumo.json\n\n"
        "pip install -r requirements.txt\n"
        "streamlit run app.py\n"
        "python analise.py\n"
        "python -m unittest testes.py",
        language="bash",
    )
    st.markdown("</div>", unsafe_allow_html=True)
    st.caption(f"Parâmetros atuais: janela = {e.JANELA_SEGUNDOS} s · mínimo = {e.MIN_ESPECTADORES} espectadores distintos · categorias = {', '.join(e.CATEGORIAS)}")
