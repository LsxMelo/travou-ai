"""
testes.py — ETAPA 5: testes automatizados do motor do TRAVOU AÍ?

Cobre os casos pedidos no briefing:
  - três autores diferentes relatando congelamento  -> alerta
  - um mesmo autor repetindo reclamações           -> não gera alerta
  - comentários de futebol com "travou"             -> não contam no método IA (contam no de palavras-chave)
  - relatos de recuperação                          -> registrados, mas não encerram o incidente
  - mensagens fora da janela de 15 segundos         -> não geram alerta
  - CSV incompleto ou com ids duplicados            -> erro explícito
  - métricas                                        -> só com gabarito humano completo

Uso:  python -m unittest testes.py   (ou apenas `python testes.py`)
"""
from __future__ import annotations

import unittest

import pandas as pd

from travou import engine as e


def eventos_de(linhas: list[tuple[int, str, str]], comp: pd.DataFrame) -> pd.DataFrame:
    """linhas: (segundo, autor, id_mensagem)."""
    cron = pd.DataFrame(linhas, columns=["segundo", "autor", "id_mensagem"])
    return e.montar_eventos(cron, comp)


class ComparacaoTestes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mensagens = e.carregar_mensagens()
        cls.comp = e.comparar_metodos(cls.mensagens, e.carregar_resultado_ia())

    def test_palavras_chave_nao_diferencia_maiusculas(self):
        self.assertTrue(e.metodo_palavras_chave("TRAVOU de novo"))
        self.assertTrue(e.metodo_palavras_chave("Congelamento total"))
        self.assertTrue(e.metodo_palavras_chave("que travada da zaga"))
        self.assertFalse(e.metodo_palavras_chave("A imagem parou"))
        self.assertFalse(e.metodo_palavras_chave("A bola atravessou a linha"))  # 'trav' no MEIO da palavra não conta
        self.assertTrue(e.metodo_palavras_chave("Travessia bonita"))  # pela regra, toda palavra iniciada por "trav" conta

    def test_divergencias_sao_listadas(self):
        resumo = e.resumo_comparacao(self.comp)
        self.assertEqual(resumo["total"], 30)
        self.assertEqual(resumo["divergentes"], len(resumo["so_keyword"]) + len(resumo["so_ia"]))
        # armadilhas clássicas: 'travou' do jogo aparece como divergência "só palavras-chave"
        for id_ in ("03", "15", "16", "20", "29"):
            self.assertIn(id_, resumo["so_keyword"])
        # problemas sem palavra-chave aparecem como "só IA"
        for id_ in ("04", "13", "26"):
            self.assertIn(id_, resumo["so_ia"])


class SimulacaoTestes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.comp = e.comparar_metodos(e.carregar_mensagens(), e.carregar_resultado_ia())

    def test_tres_autores_diferentes_disparam_alerta(self):
        ev = eventos_de([(25, "D", "02"), (27, "E", "17"), (29, "F", "04")], self.comp)
        _, alertas = e.simular(ev, "IA")
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alertas[0].disparo, 29)
        self.assertEqual(alertas[0].espectadores, ["D", "E", "F"])
        self.assertEqual(alertas[0].intervalo, 4)

    def test_autor_repetido_nao_gera_alerta(self):
        ev = eventos_de([(25, "D", "02"), (27, "D", "17"), (29, "D", "04"), (31, "D", "19")], self.comp)
        _, alertas = e.simular(ev, "IA")
        self.assertEqual(alertas, [])

    def test_comentario_de_jogo_com_travou_nao_conta_na_ia(self):
        ev = eventos_de([(0, "A", "03"), (3, "B", "12"), (6, "C", "15")], self.comp)
        tl, alertas = e.simular(ev, "IA")
        self.assertEqual(alertas, [])
        self.assertFalse(tl["conta_falha"].any())

    def test_palavras_chave_gera_alerta_falso_com_travou_do_jogo(self):
        ev = eventos_de([(0, "A", "03"), (3, "B", "12"), (6, "C", "15")], self.comp)
        tl, alertas = e.simular(ev, "PK")
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alertas[0].disparo, 6)
        self.assertTrue(tl["conta_falha"].all())

    def test_inconclusivo_e_jogo_nao_contam_na_ia(self):
        ev = eventos_de([(0, "A", "10"), (3, "B", "11"), (6, "C", "01"), (9, "D", "23")], self.comp)
        tl, alertas = e.simular(ev, "IA")
        self.assertEqual(alertas, [])
        self.assertFalse(tl["conta_falha"].any())

    def test_recuperacao_registrada_mas_nao_encerra_incidente(self):
        ev = eventos_de([(25, "D", "02"), (27, "E", "17"), (29, "F", "04"), (37, "H", "08")], self.comp)
        tl, alertas = e.simular(ev, "IA")
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alerts_status(alertas), "ATIVO")
        self.assertEqual(alertas[0].recuperacoes, [37])
        self.assertTrue(tl.loc[tl["segundo"] == 37, "recuperacao"].iloc[0])
        self.assertFalse(tl.loc[tl["segundo"] == 37, "conta_falha"].iloc[0])

    def test_alerta_duplicado_suprimido_enquanto_incidente_ativo(self):
        ev = eventos_de(
            [(25, "D", "02"), (27, "E", "17"), (29, "F", "04"), (40, "G", "19"), (42, "H", "26"), (44, "I", "27")],
            self.comp,
        )
        tl, alertas = e.simular(ev, "IA")
        self.assertEqual(len(alertas), 1)  # 3 novos espectadores em 40–44 s, mas incidente ainda ativo
        self.assertEqual(tl.loc[tl["segundo"] == 44, "evento"].iloc[0], "alerta suprimido (incidente ativo)")

    def test_novo_alerta_apos_operador_resolver(self):
        ev = eventos_de(
            [(25, "D", "02"), (27, "E", "17"), (29, "F", "04"), (40, "G", "19"), (42, "H", "26"), (44, "I", "27")],
            self.comp,
        )
        _, alertas = e.simular(ev, "IA", encerramentos={29: 35})
        # em t=40 os relatos de 25–29 s ainda estão dentro da janela de 15 s: o novo alerta sai já em 40 s
        self.assertEqual([a.disparo for a in alertas], [29, 40])

    def test_mensagens_fora_da_janela_nao_geram_alerta(self):
        ev = eventos_de([(0, "A", "02"), (10, "B", "17"), (26, "C", "04")], self.comp)  # 26-10 = 16 s > 15
        tl, alertas = e.simular(ev, "IA")
        self.assertEqual(alertas, [])
        self.assertEqual(tl["espectadores_na_janela"].tolist(), [1, 2, 1])  # em 26 s só C está na janela

    def test_limite_da_janela_e_inclusivo(self):
        ev = eventos_de([(0, "A", "02"), (15, "B", "17"), (15, "C", "04")], self.comp)  # exatamente 15 s
        _, alertas = e.simular(ev, "IA")
        self.assertEqual([a.disparo for a in alertas], [15])

    def test_cenario_controlado_do_briefing(self):
        ev = e.montar_eventos(e.cronograma_controlado(), self.comp)
        _, ia = e.simular(ev, "IA")
        _, pk = e.simular(ev, "PK")
        self.assertEqual([(a.disparo, a.espectadores) for a in ia], [(31, ["D", "E", "F"])])
        self.assertEqual([a.disparo for a in pk], [6])  # falso alerta: três comentários de jogo com "travou"

    def test_metodo_desconhecido_erro(self):
        ev = eventos_de([(0, "A", "02")], self.comp)
        with self.assertRaises(ValueError):
            e.simular(ev, "XYZ")


def alerts_status(alertas):
    return alertas[0].status


class DadosTestes(unittest.TestCase):
    def test_csv_incompleto(self):
        with self.assertRaises(ValueError):
            e.validar_mensagens(pd.DataFrame({"id": ["01"]}), "teste")  # sem 'mensagem'
        with self.assertRaises(ValueError):
            e.validar_mensagens(pd.DataFrame({"id": [], "mensagem": []}), "teste")  # vazio
        with self.assertRaises(ValueError):
            e.validar_mensagens(pd.DataFrame({"id": [""], "mensagem": ["x"]}), "teste")  # id vazio

    def test_ids_duplicados(self):
        df = pd.DataFrame({"id": ["01", "01"], "mensagem": ["a", "b"]})
        with self.assertRaises(ValueError):
            e.validar_mensagens(df, "teste")
        # o arquivo real não pode ter duplicados
        self.assertEqual(len(e.carregar_mensagens()), 30)

    def test_separador_detectado(self):
        df = e.ler_csv_texto("id;mensagem;ia\n01;Gol, que golaço!;JOGO\n")
        self.assertEqual(df.iloc[0]["mensagem"], "Gol, que golaço!")
        self.assertEqual(df.iloc[0]["ia"], "JOGO")

    def test_id_inexistente_no_cronograma(self):
        comp = e.comparar_metodos(e.carregar_mensagens(), e.carregar_resultado_ia())
        with self.assertRaises(ValueError):
            eventos_de([(0, "A", "99")], comp)

    def test_metricas_exigem_gabarito_humano(self):
        comp = e.comparar_metodos(e.carregar_mensagens(), e.carregar_resultado_ia())
        gab = e.carregar_gabarito()
        self.assertFalse(e.gabarito_humano_valido(gab))
        with self.assertRaises(ValueError):
            e.metricas_com_gabarito(comp, gab)

    def test_metricas_com_gabarito_preenchido(self):
        comp = e.comparar_metodos(e.carregar_mensagens(), e.carregar_resultado_ia())
        gab = e.carregar_gabarito().copy()
        gab["humana"] = gab["ia"]  # gabarito sintético só para testar o cálculo
        mt = e.metricas_com_gabarito(comp, gab)
        self.assertEqual(mt["ia"]["acuracia"], 1.0)
        self.assertEqual(mt["ia"]["fp"], 0)
        self.assertEqual(mt["ia"]["fn"], 0)
        self.assertEqual(mt["matriz_ia"].to_numpy().diagonal().sum(), 30)
        self.assertGreater(mt["keyword"]["fp"], 0)  # palavras-chave erram com as armadilhas


if __name__ == "__main__":
    unittest.main(verbosity=2)
