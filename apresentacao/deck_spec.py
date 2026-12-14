"""
deck_spec.py — conteúdo dos 12 slides do case TRAVOU AÍ? (Rodada 02 · Outra Liga · Tecnologia)

Estrutura independente de renderizador: cada slide tem kicker, título e blocos.
Os números vêm de EVIDENCIAS_CASE/relatorio_quantitativo.json e de TRAVOU_AI/dados/resultado_ia.csv.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
EV = RAIZ / "EVIDENCIAS_CASE"
CAPT = EV / "capturas"
GRAF = EV / "graficos"

CORES = {"FALHA": "#FF4757", "JOGO": "#C8FF00", "NORMALIZADO": "#3498DB", "INCONCLUSIVO": "#FFCC00"}

resumo = json.loads((EV / "relatorio_quantitativo.json").read_text(encoding="utf-8"))
R = resumo["resumo"]
SIM = resumo["simulacoes"]
ia = pd.read_csv(RAIZ / "TRAVOU_AI" / "dados" / "resultado_ia.csv", sep=";", dtype=str).fillna("")
JUST = dict(zip(ia["id"], ia["justificativa_ia"]))
CAT = dict(zip(ia["id"], ia["ia"]))


def tabela_entrada_saida() -> dict:
    ids = ["03", "29", "04", "22", "14", "24", "26", "08"]
    msgs = dict(zip(ia["id"], ia["mensagem"]))
    kw = {"03": "falha · travou", "29": "falha · congelou", "04": "não identifica", "22": "falha · congelou",
          "14": "falha · travou", "24": "não identifica", "26": "não identifica", "08": "não identifica"}
    curta = {"03": "Verbo de defesa: é lance, não imagem.", "29": "Jogadora 'congelou' no gol: lance.",
             "04": "Metáfora: 'virou foto' = congelada.", "22": "Tela congelou de fato; humor não anula.",
             "14": "Internet do espectador, não da live.", "24": "Pergunta com relato de parada.",
             "26": "Paralisação total sem palavra-chave.", "08": "Relato de recuperação da imagem."}
    return {"headers": ["Mensagem original", "Palavras-chave", "IA", "Justificativa curta"],
            "rows": [{"msg": msgs[i], "kw": kw[i], "ia": CAT[i], "just": curta[i], "id": i} for i in ids]}


def b(tipo: str, **kw) -> dict:
    return {"tipo": tipo, **kw}


SLIDES = [
    {  # 1 — CAPA
        "kicker": "TECNOLOGIA | OUTRA LIGA",
        "title": "TRAVOU AÍ?",
        "title_style": "capa",
        "tagline": "Travou a zaga ou travou a transmissão?",
        "lead": "Inteligência artificial aplicada ao monitoramento da experiência do público em transmissões esportivas ao vivo.",
        "layout": {"left": [
            b("tagline", texto="Travou a zaga ou travou a transmissão?"),
            b("lead", texto="Inteligência artificial aplicada ao monitoramento da experiência do público em transmissões esportivas ao vivo."),
        ], "right": [
            b("bubbles", itens=[
                {"autor": "Torcida_07", "texto": "A zagueira travou o chute, que defesa!", "cat": "JOGO"},
                {"autor": "Torcida_12", "texto": "Minha tela virou uma foto, mas o áudio continua.", "cat": "FALHA"},
                {"autor": "Torcida_21", "texto": "Voltou! A imagem voltou agora.", "cat": "NORMALIZADO"},
            ], titulo="Dois 'travou', dois significados."),
        ], "ratio": "5:7"},
        "footer": "Copa do Mundo Feminina 2027 · cenário de aplicação",
    },
    {  # 2 — O PROBLEMA
        "kicker": "O PROBLEMA",
        "title": "Nem todo problema aparece no monitor da produção.",
        "layout": {"left": [
            b("bubbles", itens=[
                {"autor": "Torcida_07", "texto": "A zagueira travou o chute, que defesa!", "cat": "JOGO"},
                {"autor": "Torcida_12", "texto": "Minha tela virou uma foto, mas o áudio continua.", "cat": "FALHA"},
            ]),
            b("stats", cols=2, itens=[
                {"valor": "14", "rotulo": "mensagens com 'trav' ou 'congel'", "cor": "#FFCC00"},
                {"valor": "6", "rotulo": "dessas, falam de lance, VAR ou juiz", "cor": "#C8FF00"},
                {"valor": "2", "rotulo": "são inconclusivas: pergunta isolada, internet do espectador", "cor": "#3498DB"},
                {"valor": "6", "rotulo": "falhas reais sem nenhuma palavra-chave", "cor": "#FF4757"},
            ]),
        ], "right": [
            b("cards", itens=[
                {"titulo": "A busca por 'travou'", "texto": "Acusa a defesa e ignora a tela congelada. A palavra-chave não sabe quem travou.", "cor": "#FF4757"},
                {"titulo": "O chat reage em segundos", "texto": "Milhares de espectadores descrevem, em linguagem própria, o que estão vendo.", "cor": "#C8FF00"},
                {"titulo": "Hipótese de negócio", "texto": "O chat pode ser um sinal complementar de dificuldades na experiência do público.", "cor": "#3498DB"},
            ]),
        ], "ratio": "6:6"},
        "note": "Oportunidade formulada como hipótese — não parte de deficiência comprovada na operação da LiveMode.",
    },
    {  # 3 — A OPORTUNIDADE
        "kicker": "A OPORTUNIDADE",
        "title": "E se a torcida também ajudasse a monitorar a transmissão?",
        "layout": {"left": [
            b("cards", itens=[
                {"titulo": "Quem utiliza", "texto": "Equipes de operação e monitoração da transmissão, em uma central de acompanhamento.", "cor": "#C8FF00"},
                {"titulo": "Problema que busca resolver", "texto": "Perceber mais cedo dificuldades de imagem relatadas pelos espectadores.", "cor": "#FFFFFF"},
                {"titulo": "Benefício esperado", "texto": "Um sinal complementar para investigar — antes de o incômodo escalar.", "cor": "#3498DB"},
                {"titulo": "Por que começar pelo congelamento", "texto": "É o sintoma mais descrito em linguagem intuitiva: 'travou', 'congelou', 'virou foto'.", "cor": "#FFCC00"},
            ], cols=2),
        ], "right": [
            b("quote", texto="O chat não substitui os equipamentos. Ele acrescenta o ponto de vista de quem está do outro lado da tela.", rotulo="FONTE COMPLEMENTAR"),
            b("bullets", itens=["Sinal em tempo real", "Linguagem natural, com gírias e humor", "Reage ao que o público realmente percebe"]),
        ], "ratio": "8:4", "baixo": [
            b("bubbles_row", titulo="Como o mesmo sintoma aparece no chat", itens=[
                {"autor": "Torcida_03", "texto": "Tá congelado aqui", "cat": "FALHA"},
                {"autor": "Torcida_12", "texto": "Minha tela virou uma foto", "cat": "FALHA"},
                {"autor": "Torcida_26", "texto": "Parou tudo, só o chat anda", "cat": "FALHA"},
                {"autor": "Torcida_13", "texto": "Caiu o sinal, só o som continua", "cat": "FALHA"},
            ]),
        ]},
    },
    {  # 4 — A SOLUÇÃO
        "kicker": "A SOLUÇÃO",
        "title": "Conheça o Travou Aí?",
        "layout": {"full": [
            b("flow", itens=[
                {"t": "Chat da transmissão", "s": "o que o público escreve, em tempo real"},
                {"t": "Coleta das mensagens", "s": "autor, horário e texto"},
                {"t": "Classificação por inteligência artificial", "s": "FALHA · JOGO · NORMALIZADO · INCONCLUSIVO"},
                {"t": "Agrupamento dos relatos", "s": "3 espectadores distintos em 15 s"},
                {"t": "Alerta ao operador", "s": "card com horário, relatos e evidências"},
                {"t": "Validação humana", "s": "confirmar, não reproduzido ou resolver"},
            ]),
            b("quote", texto="A IA interpreta o contexto. A automação identifica o padrão. A equipe técnica toma a decisão.", rotulo="DIVISÃO DE PAPÉIS", grande=True),
        ]},
    },
    {  # 5 — O EXPERIMENTO
        "kicker": "O EXPERIMENTO",
        "title": "A IA consegue distinguir uma jogada de uma falha técnica?",
        "layout": {"left": [
            b("cards", itens=[
                {"titulo": "Base", "texto": "30 mensagens sintéticas de um chat fictício (Brasil 1 x 0 França).", "cor": "#FFFFFF"},
                {"titulo": "Método A — palavras-chave", "texto": "Toda palavra iniciada por 'trav' ou 'congel' vira possível falha.", "cor": "#FFCC00"},
                {"titulo": "Método B — inteligência artificial", "texto": "Classifica cada mensagem, isoladamente, em quatro categorias.", "cor": "#C8FF00"},
            ]),
            b("chips", itens=["FALHA", "JOGO", "NORMALIZADO", "INCONCLUSIVO"]),
        ], "right": [
            b("prompt", titulo="Trecho do prompt realmente utilizado", texto=(
                "Classifique cada mensagem em apenas uma das categorias:\n"
                "FALHA: relato direto de congelamento, travamento ou paralisação da imagem da transmissão.\n"
                "JOGO: comentário relacionado à partida, jogadoras, arbitragem ou desempenho das equipes.\n"
                "NORMALIZADO: relato de que a imagem voltou a funcionar após um possível problema.\n"
                "INCONCLUSIVO: mensagem ambígua ou sem informações suficientes.\n"
                "Regras: interprete gírias, metáforas e humor. Não confunda acontecimentos esportivos com falhas técnicas. "
                "Perguntas isoladas são inconclusivas. Problemas da internet do espectador são inconclusivos. "
                "Analise cada mensagem individualmente.")),
        ], "ratio": "5:7"},
        "note": "Classificação produzida por um modelo de linguagem em uma única execução — não é validação humana.",
    },
    {  # 6 — ENTRADA E SAÍDA
        "kicker": "ENTRADA E SAÍDA",
        "title": "O mesmo chat. Interpretações diferentes.",
        "layout": {"full": [b("table", **tabela_entrada_saida())]},
        "note": "Resultados efetivamente obtidos na base de 30 mensagens. Divergência não significa erro: sem gabarito humano, não há como afirmar qual método acertou.",
    },
    {  # 7 — RESULTADOS
        "kicker": "RESULTADOS",
        "title": "O que mudou com a inteligência artificial?",
        "layout": {"left": [
            b("stats", itens=[
                {"valor": "14", "rotulo": "possíveis falhas · palavras-chave", "cor": "#FFCC00"},
                {"valor": "12", "rotulo": "possíveis falhas · IA", "cor": "#C8FF00"},
                {"valor": f"{R['divergencia_pct']}%".replace(".", ","), "rotulo": "das mensagens divergem (14 de 30)", "cor": "#FF4757"},
                {"valor": "8 / 6", "rotulo": "só palavras-chave / só IA", "cor": "#3498DB"},
            ], cols=2),
            b("chips_legenda", itens=[("FALHA", "12"), ("JOGO", "9"), ("INCONCLUSIVO", "6"), ("NORMALIZADO", "3")], rotulo="Distribuição das categorias (IA)"),
        ], "right": [
            b("image", caminho=GRAF / "comparacao_metodos.png", legenda="Mensagens apontadas como falha e concordância entre os métodos."),
        ], "ratio": "5:7"},
        "note": "Sem gabarito humano não existem acurácia, precisão ou recall. Estes números descrevem o comportamento dos métodos, não o acerto.",
    },
    {  # 8 — O PROTÓTIPO
        "kicker": "O PROTÓTIPO",
        "title": "Do comentário à central de monitoramento.",
        "layout": {"left": [
            b("image", caminho=CAPT / "03_alerta_tecnico_acionado.png", legenda="Chat simulado, classificação automática e card de alerta.", recorte="alerta"),
        ], "right": [
            b("image", caminho=CAPT / "01_dashboard_inicial.png", legenda="Dashboard: indicadores, controles e linha do tempo.", recorte="dash"),
            b("image", caminho=CAPT / "08_historico_incidentes.png", legenda="Histórico de alertas com status e evidências.", recorte="hist"),
            b("bullets", itens=["Python · Streamlit · Pandas · Plotly · Scikit-learn", "Reprodução ao vivo simulada: horários e espectadores fictícios", "Classificação exibida: previamente produzida por IA"]),
        ], "ratio": "7:5"},
    },
    {  # 9 — O ALERTA NA PRÁTICA
        "kicker": "O ALERTA NA PRÁTICA",
        "title": "Quando uma reclamação vira um sinal para a operação?",
        "layout": {"left": [
            b("regra", titulo="Regra de alerta", itens=["≥ 3 espectadores distintos", "janela móvel de 15 segundos", "um relato por espectador por janela",
                                                          "jogo e inconclusivo não contam", "normalização é registrada, não encerra", "sem alerta duplicado com incidente ativo"]),
            b("resultado", titulo="Cenário controlado (simulação)", linhas=[
                {"cor": "#C8FF00", "titulo": "IA — alerta em T+31 s", "texto": "Espectadores D, E e F · mensagens 02, 04 e 19 · intervalo de 6 s · recuperação registrada em T+37 s."},
                {"cor": "#FF4757", "titulo": "Palavras-chave — alerta em T+6 s", "texto": "Espectadores A, B e C · mensagens 03, 12 e 15, todas comentários de jogo · o alerta de T+31 s foi suprimido com o incidente ativo."},
            ]),
        ], "right": [
            b("image", caminho=GRAF / "linha_tempo_alertas.png", legenda="Linha do tempo do cenário controlado: quando cada método disparou."),
        ], "ratio": "5:7"},
        "note": "O espectador D reclamou duas vezes (T+25 e T+27 s). Contar as duas seria tratar uma pessoa como duas — o alerta exige pessoas diferentes.",
    },
    {  # 10 — LIMITES E APRENDIZADOS
        "kicker": "LIMITES E APRENDIZADOS",
        "title": "Uma IA que também precisa saber quando não alertar.",
        "layout": {"left": [
            b("cards", cols=2, itens=[
                {"titulo": "Ambiguidade", "texto": "'Pra mim também!' depende do contexto do chat.", "cor": "#FFCC00"},
                {"titulo": "Humor e ironia", "texto": "'O narrador tá mais travado que a imagem' — crítica ou falha?", "cor": "#FFCC00"},
                {"titulo": "Conexão individual", "texto": "'Minha internet é que travou' não é problema da live.", "cor": "#3498DB"},
                {"titulo": "Mensagens repetidas", "texto": "Um espectador insistente não vira 'mais gente'.", "cor": "#FFFFFF"},
                {"titulo": "Limite de alertas", "texto": "3 em 15 s é parâmetro de demonstração, a calibrar.", "cor": "#FFFFFF"},
                {"titulo": "Privacidade e LGPD", "texto": "Chat real tem dados pessoais: exige anonimização.", "cor": "#FFFFFF"},
                {"titulo": "Validação humana", "texto": "A decisão final sobre cada incidente é do operador.", "cor": "#C8FF00"},
            ]),
        ], "right": [
            b("limitacao", titulo="Limitação identificada no experimento", texto="A IA classificou 'o narrador tá mais travado que a imagem' como FALHA. Pode ser apenas crítica ao narrador. Sem validação humana, não sabemos se foi erro — e a classificação pode variar entre execuções do modelo."),
        ], "ratio": "8:4"},
    },
    {  # 11 — IMPLEMENTAÇÃO FUTURA
        "kicker": "IMPLEMENTAÇÃO FUTURA · PROPOSTA",
        "title": "Do protótipo à transmissão ao vivo.",
        "layout": {"full": [
            b("fases", itens=[
                {"fase": "Fase 1", "titulo": "Validação do modelo", "texto": "Mensagens classificadas por pessoas, com acordo entre anotadores."},
                {"fase": "Fase 2", "titulo": "Testes controlados", "texto": "Espectadores voluntários e falhas conhecidas, medindo detecção."},
                {"fase": "Fase 3", "titulo": "Piloto autorizado", "texto": "Transmissão real em modo sombra, sem interferir na operação."},
            ]),
            b("quote", texto="Cada fase só avança com evidência da anterior — e o piloto começa em modo sombra, sem interferir na operação.", rotulo="COMO AS FASES SE CONECTAM"),
            b("indicadores", titulo="Indicadores futuros", itens=["Tempo de identificação", "Precisão dos alertas", "Cobertura das falhas", "Custo por hora de processamento", "Alertas indevidos"]),
        ]},
        "note": "Proposta: nenhuma meta aqui foi medida ou alcançada neste experimento.",
    },
    {  # 12 — ENCERRAMENTO
        "kicker": "ENCERRAMENTO",
        "title": "A torcida também pode ser parte da solução.",
        "layout": {"full": [
            b("quote", texto="Para milhões de pessoas, o jogo acontece na tela. Para a tecnologia, também pode acontecer nos sinais que vêm do outro lado dela.", grande=True),
            b("fecho", marca="TRAVOU AÍ?", texto="Inteligência artificial a serviço de uma experiência melhor para quem vive o esporte."),
        ]},
    },
]
