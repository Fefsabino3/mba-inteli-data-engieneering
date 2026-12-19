"""As três métricas de Data Quality do plano e os gates que as aplicam.

Cada check devolve um `Resultado` com o valor medido, o threshold e a
severidade, seguindo a matriz de alertas do slide 3:

- ok
- atencao: a até 1 p.p. (ou 0,01 no índice) do threshold -> Data Steward, ticket em 24h
- critico: threshold estourado -> pipeline bloqueado, Eng. de Dados on-call e Data Owner
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

GRUPO = "genero"
ALVO = "flag_inadimplente_90d"


@dataclass
class Resultado:
    gate: str
    regra: str
    valor: float
    threshold: str
    severidade: str  # ok | atencao | critico

    @property
    def passou(self) -> bool:
        return self.severidade != "critico"


def _sev_minimo(valor: float, minimo: float, margem: float) -> str:
    if valor < minimo:
        return "critico"
    if valor < minimo + margem:
        return "atencao"
    return "ok"


def _sev_maximo(valor: float, maximo: float, margem: float) -> str:
    if valor > maximo:
        return "critico"
    if valor > maximo - margem:
        return "atencao"
    return "ok"


# --------------------------------------------------------------------------
# Métrica 1 · Completude segmentada
# --------------------------------------------------------------------------
def completude_por_grupo(df: pd.DataFrame, coluna: str, grupo: str = GRUPO) -> pd.Series:
    return df.groupby(grupo)[coluna].apply(lambda s: s.notna().mean())


def check_completude(
    df: pd.DataFrame, coluna: str, minimo: float = 0.98, gap_max: float = 0.02
) -> list[Resultado]:
    comp = completude_por_grupo(df, coluna)
    pior = float(comp.min())
    gap = float(comp.max() - comp.min())
    return [
        Resultado("silver", f"completude[{coluna}] pior grupo", pior, f">= {minimo:.0%}",
                  _sev_minimo(pior, minimo, 0.01)),
        Resultado("silver", f"completude[{coluna}] gap entre grupos", gap, f"<= {gap_max * 100:.0f} p.p.",
                  _sev_maximo(gap, gap_max, 0.01)),
    ]


# --------------------------------------------------------------------------
# Métrica 2 · Representatividade (índice treino / funil, regra dos 4/5)
# --------------------------------------------------------------------------
def indice_representatividade(
    treino: pd.DataFrame, funil: pd.DataFrame, grupo: str = GRUPO, pesos: pd.Series | None = None
) -> pd.Series:
    if pesos is None:
        share_treino = treino[grupo].value_counts(normalize=True)
    else:
        share_treino = pesos.groupby(treino[grupo]).sum() / pesos.sum()
    share_funil = funil[grupo].value_counts(normalize=True)
    return share_treino / share_funil


def check_representatividade(
    treino: pd.DataFrame,
    funil: pd.DataFrame,
    pesos: pd.Series | None = None,
    minimo: float = 0.8,
    n_min: int = 1_000,
    eventos_min: int = 100,
) -> list[Resultado]:
    idx = indice_representatividade(treino, funil, pesos=pesos)
    pior = float(idx.min())
    n_grupo = treino[GRUPO].value_counts()
    eventos = treino.groupby(GRUPO)[ALVO].sum()
    return [
        Resultado("pre_treino", "representatividade (índice) pior grupo", pior, f">= {minimo}",
                  _sev_minimo(pior, minimo, 0.01)),
        Resultado("pre_treino", "N mínimo por grupo", float(n_grupo.min()), f">= {n_min}",
                  "ok" if n_grupo.min() >= n_min else "critico"),
        Resultado("pre_treino", "inadimplências por grupo", float(eventos.min()), f">= {eventos_min}",
                  "ok" if eventos.min() >= eventos_min else "critico"),
    ]


# --------------------------------------------------------------------------
# Métrica 3 · Consistência do rótulo
# --------------------------------------------------------------------------
def consistencia_rotulo(df: pd.DataFrame) -> float:
    rotulado = df[df[ALVO].notna()]
    esperado = (rotulado["dias_atraso_max"] >= 90).astype(int)
    return float((rotulado[ALVO].astype(int) == esperado).mean())


def check_consistencia_rotulo(
    df: pd.DataFrame, minimo: float = 0.995, gap_cobertura_max: float = 0.05
) -> list[Resultado]:
    cons = consistencia_rotulo(df)
    # Cobertura do rótulo: % dos contratos do grupo com desfecho observado.
    cobertura = df.groupby(GRUPO)[ALVO].apply(lambda s: s.notna().mean())
    gap = float(cobertura.max() - cobertura.min())
    return [
        Resultado("silver", "consistência do rótulo", cons, f">= {minimo:.1%}",
                  _sev_minimo(cons, minimo, 0.003)),
        Resultado("silver", "gap de cobertura do rótulo", gap, f"<= {gap_cobertura_max * 100:.0f} p.p.",
                  _sev_maximo(gap, gap_cobertura_max, 0.01)),
    ]


# --------------------------------------------------------------------------
# Gate bronze · esquema, unicidade, ranges
# --------------------------------------------------------------------------
COLUNAS_OBRIGATORIAS = [
    "id_proposta", "id_cliente", "data_proposta", "genero", "idade", "uf",
    "ocupacao", "renda_declarada", "score_bureau",
]


def gate_bronze(df: pd.DataFrame) -> list[Resultado]:
    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    res = [Resultado("bronze", "esquema: colunas obrigatórias", float(len(faltando)), "0 faltando",
                     "ok" if not faltando else "critico")]
    if faltando:
        return res
    dup = int(df["id_proposta"].duplicated().sum())
    renda_neg = int((df["renda_declarada"] < 0).sum())
    score_fora = int((~df["score_bureau"].between(0, 1000)).sum())
    idade_fora = int((~df["idade"].between(18, 120)).sum())
    for regra, v in [
        ("id_proposta único (duplicados)", dup),
        ("renda_declarada >= 0 (violações)", renda_neg),
        ("score_bureau entre 0 e 1000 (violações)", score_fora),
        ("idade entre 18 e 120 (violações)", idade_fora),
    ]:
        res.append(Resultado("bronze", regra, float(v), "0", "ok" if v == 0 else "critico"))
    return res


# --------------------------------------------------------------------------
# Drift (PSI) para o gate pré-treino
# --------------------------------------------------------------------------
def psi(referencia: pd.Series, atual: pd.Series, bins: int = 10) -> float:
    ref = referencia.dropna()
    cortes = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    cortes[0], cortes[-1] = -np.inf, np.inf
    p = pd.cut(ref, cortes).value_counts(normalize=True).sort_index()
    q = pd.cut(atual.dropna(), cortes).value_counts(normalize=True).sort_index()
    p, q = p.clip(lower=1e-6), q.clip(lower=1e-6)
    return float(((q - p) * np.log(q / p)).sum())


def check_drift(referencia: pd.DataFrame, atual: pd.DataFrame, coluna: str, maximo: float = 0.2) -> list[Resultado]:
    res = []
    for g in sorted(referencia[GRUPO].unique()):
        v = psi(referencia.loc[referencia[GRUPO] == g, coluna], atual.loc[atual[GRUPO] == g, coluna])
        res.append(Resultado("pre_treino", f"PSI[{coluna}] grupo {g}", v, f"< {maximo}",
                             _sev_maximo(v, maximo, 0.1)))
    return res


def check_sinteticos_fora_do_teste(teste: pd.DataFrame) -> Resultado:
    n = int(teste.get("is_synthetic", pd.Series(False, index=teste.index)).sum())
    return Resultado("pre_treino", "linhas is_synthetic no teste", float(n), "0", "ok" if n == 0 else "critico")
