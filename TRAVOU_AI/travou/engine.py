"""
travou/engine.py — núcleo do projeto TRAVOU AÍ?

Responsabilidades:
  - carregar e validar os dados (mensagens, classificações da IA, gabarito humano);
  - MÉTODO A (palavras-chave): mensagens com palavras iniciadas por "trav" ou "congel";
  - MÉTODO B (IA): categorias FALHA / JOGO / NORMALIZADO / INCONCLUSIVO;
  - motor de simulação: alerta quando >= 3 espectadores distintos relatam congelamento
    dentro de uma janela móvel de 15 segundos;
  - métricas (acurácia, precisão, recall, F1, FP, FN, matriz de confusão) — calculadas
    SOMENTE quando existe um gabarito humano preenchido e válido.
"""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"

CATEGORIAS = ["FALHA", "JOGO", "NORMALIZADO", "INCONCLUSIVO"]
CORES = {
    "FALHA": "#FF4757",
    "JOGO": "#C8FF00",
    "NORMALIZADO": "#3498DB",
    "INCONCLUSIVO": "#FFCC00",
}
JANELA_SEGUNDOS = 15
MIN_ESPECTADORES = 3
METODOS = {"IA": "Inteligência artificial", "PK": "Palavras-chave"}

# Palavras iniciadas por "trav" ou "congel", sem diferenciar maiúsculas/minúsculas.
RE_KEYWORD = re.compile(r"\b(trav|congel)\w*", re.IGNORECASE)

# Cenário controlado definido no briefing (horários e espectadores fictícios).
CENARIO_CONTROLADO = """segundo,autor,id_mensagem
0,A,03
3,B,12
6,C,15
25,D,02
27,D,17
29,E,04
31,F,19
33,G,10
37,H,08"""


# --------------------------------------------------------------------------- #
# Leitura e validação dos arquivos
# --------------------------------------------------------------------------- #
def _detectar_separador(texto: str) -> str:
    """Usa o separador que aparece no cabeçalho (';' ou tab), com ',' como padrão."""
    cabeçalho = texto.splitlines()[0] if texto else ""
    if ";" in cabeçalho:
        return ";"
    if "\t" in cabeçalho:
        return "\t"
    return ","


def ler_csv_texto(texto: str) -> pd.DataFrame:
    """Lê um CSV a partir de texto, detectando o separador, e normaliza vazios."""
    sep = _detectar_separador(texto)
    df = pd.read_csv(io.StringIO(texto), dtype=str, sep=sep, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    return df


def ler_csv(caminho: Path) -> pd.DataFrame:
    return ler_csv_texto(Path(caminho).read_text(encoding="utf-8-sig"))


def salvar_csv(df: pd.DataFrame, caminho: Path, sep: str = ",") -> None:
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(caminho, index=False, sep=sep, encoding="utf-8")


def validar_mensagens(df: pd.DataFrame, rotulo: str = "mensagens") -> pd.DataFrame:
    """Exige colunas id e mensagem, ids únicos e nenhum id vazio."""
    for col in ("id", "mensagem"):
        if col not in df.columns:
            raise ValueError(f"Arquivo de {rotulo} sem a coluna obrigatória '{col}'.")
    if df.empty:
        raise ValueError(f"Arquivo de {rotulo} está vazio.")
    df = df.copy()
    df["id"] = df["id"].str.strip()
    df["mensagem"] = df["mensagem"].str.strip()
    if (df["id"] == "").any():
        raise ValueError(f"Arquivo de {rotulo} contém linhas sem id.")
    duplicados = df.loc[df["id"].duplicated(), "id"].tolist()
    if duplicados:
        raise ValueError(f"Ids duplicados no arquivo de {rotulo}: {duplicados}")
    return df


def carregar_mensagens() -> pd.DataFrame:
    return validar_mensagens(ler_csv(DADOS / "mensagens.csv"), "mensagens")


def carregar_resultado_ia() -> pd.DataFrame:
    """resultado_ia.csv: id;mensagem;ia;justificativa_ia (separado por ponto e vírgula)."""
    df = validar_mensagens(ler_csv(DADOS / "resultado_ia.csv"), "resultado_ia")
    if "ia" not in df.columns:
        raise ValueError("resultado_ia.csv sem a coluna 'ia'.")
    df["ia"] = df["ia"].str.strip().str.upper()
    if not df["ia"].isin(CATEGORIAS).all():
        ruins = sorted(set(df["ia"]) - set(CATEGORIAS))
        raise ValueError(f"Categorias desconhecidas em resultado_ia.csv: {ruins}")
    if "justificativa_ia" not in df.columns:
        df["justificativa_ia"] = ""
    return df[["id", "mensagem", "ia", "justificativa_ia"]]


def carregar_gabarito() -> pd.DataFrame:
    """gabarito.csv: id,mensagem,humana,justificativa,ia — colunas humanas podem estar vazias."""
    df = ler_csv(DADOS / "gabarito.csv")
    for col in ("humana", "justificativa", "ia"):
        if col not in df.columns:
            df[col] = ""
    df["id"] = df["id"].str.strip()
    df["humana"] = df["humana"].str.strip().str.upper()
    df["ia"] = df["ia"].str.strip().str.upper()
    return df[["id", "mensagem", "humana", "justificativa", "ia"]]


def gabarito_humano_valido(gab: pd.DataFrame) -> bool:
    """Válido quando TODAS as linhas têm 'humana' em uma categoria conhecida."""
    return not gab.empty and gab["humana"].isin(CATEGORIAS).all()


# --------------------------------------------------------------------------- #
# Métodos A e B
# --------------------------------------------------------------------------- #
def palavras_encontradas(texto: str) -> list[str]:
    return sorted({m.group(0).lower() for m in RE_KEYWORD.finditer(texto or "")})


def metodo_palavras_chave(texto: str) -> bool:
    """MÉTODO A: há alguma palavra iniciada por 'trav' ou 'congel'?"""
    return bool(RE_KEYWORD.search(texto or ""))


def metodo_ia(categoria: str) -> bool:
    """MÉTODO B: a IA classificou como FALHA?"""
    return (categoria or "").strip().upper() == "FALHA"


def conta_como_falha(categoria: str, keyword: bool, metodo: str) -> bool:
    return metodo_ia(categoria) if metodo == "IA" else bool(keyword)


def comparar_metodos(mensagens: pd.DataFrame, resultado_ia: pd.DataFrame) -> pd.DataFrame:
    """Tabela lado a lado: o que cada método decide para cada mensagem."""
    df = mensagens.merge(resultado_ia[["id", "ia", "justificativa_ia"]], on="id", how="left")
    df["ia"] = df["ia"].fillna("INCONCLUSIVO")
    df["justificativa_ia"] = df["justificativa_ia"].fillna("")
    df["palavras_chave"] = df["mensagem"].apply(palavras_encontradas)
    df["keyword"] = df["mensagem"].apply(metodo_palavras_chave)
    df["ia_falha"] = df["ia"].apply(metodo_ia)
    df["diverge"] = df["keyword"] != df["ia_falha"]

    def tipo(r):
        if r["keyword"] and r["ia_falha"]:
            return "ambos"
        if r["keyword"]:
            return "só palavras-chave"
        if r["ia_falha"]:
            return "só IA"
        return "nenhum"

    df["tipo"] = df.apply(tipo, axis=1)
    return df


def resumo_comparacao(comp: pd.DataFrame) -> dict:
    total = len(comp)
    divergentes = int(comp["diverge"].sum())
    return {
        "total": total,
        "por_categoria": {c: int((comp["ia"] == c).sum()) for c in CATEGORIAS},
        "falha_ia": int(comp["ia_falha"].sum()),
        "falha_keyword": int(comp["keyword"].sum()),
        "divergentes": divergentes,
        "divergencia_pct": round(100 * divergentes / total, 1) if total else 0.0,
        "so_keyword": comp.loc[comp["tipo"] == "só palavras-chave", "id"].tolist(),
        "so_ia": comp.loc[comp["tipo"] == "só IA", "id"].tolist(),
    }


# --------------------------------------------------------------------------- #
# Cronogramas (segundos e espectadores fictícios)
# --------------------------------------------------------------------------- #
def cronograma_controlado() -> pd.DataFrame:
    return ler_csv_texto(CENARIO_CONTROLADO)


def cronograma_30(mensagens: pd.DataFrame) -> pd.DataFrame:
    """Reprodução das 30 mensagens: uma mensagem a cada 5 s, autores A–J em ciclo."""
    n = len(mensagens)
    return pd.DataFrame(
        {
            "segundo": [i * 5 for i in range(n)],
            "autor": ["ABCDEFGHIJ"[i % 10] for i in range(n)],
            "id_mensagem": mensagens["id"].tolist(),
        }
    )


def montar_eventos(cronograma: pd.DataFrame, comp: pd.DataFrame) -> pd.DataFrame:
    """Junta cronograma + textos + classificações; rejeita ids desconhecidos ou autores vazios."""
    for col in ("segundo", "autor", "id_mensagem"):
        if col not in cronograma.columns:
            raise ValueError(f"Cronograma sem a coluna '{col}'.")
    ev = cronograma.copy()
    ev["id_mensagem"] = ev["id_mensagem"].str.strip()
    ev["autor"] = ev["autor"].str.strip()
    ev["segundo"] = pd.to_numeric(ev["segundo"], errors="coerce")
    if ev["segundo"].isna().any() or (ev["autor"] == "").any():
        raise ValueError("Cronograma com segundos inválidos ou espectadores vazios.")
    ev = ev.merge(comp, left_on="id_mensagem", right_on="id", how="left")
    if ev["mensagem"].isna().any():
        desconhecidos = ev.loc[ev["mensagem"].isna(), "id_mensagem"].tolist()
        raise ValueError(f"Cronograma referencia ids inexistentes: {desconhecidos}")
    return ev.sort_values("segundo", kind="stable").reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Motor de simulação
# --------------------------------------------------------------------------- #
@dataclass
class Alerta:
    metodo: str
    disparo: int                      # segundo em que o alerta foi gerado
    inicio: int                       # segundo do primeiro relato da janela
    relatos: list = field(default_factory=list)   # um relato por espectador (evidência)
    recuperacoes: list = field(default_factory=list)  # segundos com sinal de recuperação
    status: str = "ATIVO"             # ATIVO / CONFIRMADO / NAO_REPRODUZIDO / RESOLVIDO
    encerrado_em: Optional[int] = None

    @property
    def espectadores(self) -> list:
        return [r["autor"] for r in self.relatos]

    @property
    def intervalo(self) -> int:
        return self.disparo - self.inicio

    def to_dict(self) -> dict:
        d = asdict(self)
        d.update(
            n_relatos=len(self.relatos),
            n_espectadores=len(self.relatos),
            intervalo_s=self.intervalo,
            evidencia=" | ".join(f"{r['autor']}@{r['segundo']}s: {r['texto']}" for r in self.relatos),
        )
        return d


def simular(
    eventos: pd.DataFrame,
    metodo: str,
    janela: int = JANELA_SEGUNDOS,
    minimo: int = MIN_ESPECTADORES,
    encerramentos: Optional[dict[int, int]] = None,
) -> tuple[pd.DataFrame, list[Alerta]]:
    """
    Percorre os eventos em ordem cronológica e aplica a regra de alerta.

    encerramentos: {segundo_de_disparo: segundo_em_que_o_operador_encerrou}. Enquanto o
    incidente não é encerrado por um operador, novos alertas ficam suprimidos (evita duplicados).
    Uma mensagem NORMALIZADA é registrada como sinal de recuperação, mas NÃO encerra o incidente.
    """
    if metodo not in METODOS:
        raise ValueError(f"Método desconhecido: {metodo}")
    encerramentos = encerramentos or {}
    alertas: list[Alerta] = []
    relatos: list[dict] = []
    linhas = []

    def incidente_ativo(agora: int) -> Optional[Alerta]:
        for a in alertas:
            fim = encerramentos.get(a.disparo, a.encerrado_em)
            if fim is None or fim > agora:
                return a
        return None

    for _, ev in eventos.iterrows():
        t, autor, cat = int(ev["segundo"]), ev["autor"], ev["ia"]
        falha = conta_como_falha(cat, bool(ev["keyword"]), metodo)
        recuperacao = metodo == "IA" and cat == "NORMALIZADO"
        nota = "—"
        ativo = incidente_ativo(t)

        if recuperacao:
            nota = "sinal de recuperação registrado"
            if ativo is not None:
                ativo.recuperacoes.append(t)

        if falha:
            relatos.append({"segundo": t, "autor": autor, "id": ev["id"], "texto": ev["mensagem"]})
            # janela móvel: relatos nos últimos `janela` segundos (inclusive)
            na_janela = [r for r in relatos if t - r["segundo"] <= janela]
            # no máximo um relato por espectador dentro da janela
            unicos, vistos = [], set()
            for r in na_janela:
                if r["autor"] not in vistos:
                    vistos.add(r["autor"])
                    unicos.append(r)
            if ativo is None and len(unicos) >= minimo:
                alertas.append(Alerta(metodo, disparo=t, inicio=unicos[0]["segundo"], relatos=unicos))
                nota = "ALERTA GERADO"
            elif ativo is not None and len(unicos) >= minimo:
                nota = "alerta suprimido (incidente ativo)"
            else:
                nota = "relato de falha"
            linhas.append(
                {
                    "segundo": t, "autor": autor, "id_mensagem": ev["id"], "mensagem": ev["mensagem"],
                    "categoria": cat, "conta_falha": True, "espectadores_na_janela": len(unicos),
                    "recuperacao": recuperacao, "evento": nota,
                }
            )
        else:
            linhas.append(
                {
                    "segundo": t, "autor": autor, "id_mensagem": ev["id"], "mensagem": ev["mensagem"],
                    "categoria": cat, "conta_falha": False, "espectadores_na_janela": 0,
                    "recuperacao": recuperacao, "evento": nota,
                }
            )
    return pd.DataFrame(linhas), alertas


# --------------------------------------------------------------------------- #
# Métricas — somente com gabarito humano válido
# --------------------------------------------------------------------------- #
def metricas_binarias(y_true: list[bool], y_pred: list[bool]) -> dict:
    """Métricas binárias (positivo = FALHA) contra o gabarito humano."""
    from sklearn.metrics import (
        accuracy_score, confusion_matrix, f1_score, precision_score, recall_score,
    )

    if not any(y_true) and not any(y_pred):
        raise ValueError("Gabarito sem nenhum exemplo positivo ou negativo.")
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[False, True]).ravel()
    return {
        "acuracia": round(accuracy_score(y_true, y_pred), 4),
        "precisao": round(precision_score(y_true, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_true, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_true, y_pred, zero_division=0), 4),
        "vp": int(tp), "fp": int(fp), "fn": int(fn), "vn": int(tn),
    }


def matriz_confusao(y_true: list[str], y_pred: list[str], labels: list[str]) -> pd.DataFrame:
    from sklearn.metrics import confusion_matrix

    m = confusion_matrix(y_true, y_pred, labels=labels)
    return pd.DataFrame(m, index=[f"Humana: {l}" for l in labels], columns=[f"IA: {l}" for l in labels])


def metricas_com_gabarito(comp: pd.DataFrame, gab: pd.DataFrame) -> dict:
    """Métricas da IA e das palavras-chave contra a coluna 'humana' (precisa estar completa)."""
    if not gabarito_humano_valido(gab):
        raise ValueError("Gabarito humano incompleto: métricas não calculadas.")
    merged = comp.merge(gab[["id", "humana"]], on="id", how="inner")
    y_true = merged["humana"].eq("FALHA").tolist()
    return {
        "n": int(len(merged)),
        "ia": metricas_binarias(y_true, merged["ia_falha"].tolist()),
        "keyword": metricas_binarias(y_true, merged["keyword"].tolist()),
        "matriz_ia": matriz_confusao(merged["humana"].tolist(), merged["ia"].tolist(), CATEGORIAS),
    }
