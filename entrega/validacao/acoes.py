"""As duas ações de engenharia de dados do slide 2, em versão mínima.

A1 · Imputação estratégica com flag de ausência (camada silver)
A2 · Amostragem estratificada e reponderação (pré-treino)

Implementação didática só com pandas/numpy. Em produção, a imputação
multivariada seria KNNImputer ou IterativeImputer (MICE) do scikit-learn, e o
oversampling SMOTE-NC do imbalanced-learn.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from checks_dq import ALVO, GRUPO

ESTRATOS = ["ocupacao", "uf", "faixa_idade"]  # covariáveis não sensíveis


def _faixa_idade(idade: pd.Series) -> pd.Series:
    return pd.cut(idade, [17, 25, 35, 50, 65, 120], labels=["18-25", "26-35", "36-50", "51-65", "65+"])


# --------------------------------------------------------------------------
# A2 (parte 1) · split estratificado por grupo x alvo
# --------------------------------------------------------------------------
def split_estratificado(
    df: pd.DataFrame, frac_teste: float = 0.2, frac_val: float = 0.1, seed: int = 0
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    partes = {"treino": [], "val": [], "teste": []}
    for _, bloco in df.groupby([GRUPO, ALVO]):
        idx = rng.permutation(bloco.index.to_numpy())
        n_teste = int(round(len(idx) * frac_teste))
        n_val = int(round(len(idx) * frac_val))
        partes["teste"].append(idx[:n_teste])
        partes["val"].append(idx[n_teste:n_teste + n_val])
        partes["treino"].append(idx[n_teste + n_val:])
    return tuple(df.loc[np.concatenate(partes[k])].copy() for k in ("treino", "val", "teste"))


# --------------------------------------------------------------------------
# A1 · imputação estratégica com flag
# --------------------------------------------------------------------------
class ImputadorRenda:
    """Mediana de renda por estrato não sensível, ajustada SÓ no treino.

    - Nunca usa `genero` como covariável.
    - Sempre cria `renda_ausente_flag`, para o modelo e a auditoria saberem
      que o valor não foi observado (a ausência é informação, lição de Wald).
    """

    def __init__(self, coluna: str = "renda_declarada"):
        self.coluna = coluna
        self.medianas_: pd.Series | None = None
        self.mediana_global_: float | None = None

    def _com_faixa(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()
        out["faixa_idade"] = _faixa_idade(out["idade"])
        return out

    def fit(self, treino: pd.DataFrame) -> "ImputadorRenda":
        t = self._com_faixa(treino)
        self.medianas_ = t.groupby(ESTRATOS, observed=True)[self.coluna].median()
        self.mediana_global_ = float(t[self.coluna].median())
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        assert self.medianas_ is not None, "chame fit() no split de treino antes"
        out = self._com_faixa(df)
        out["renda_ausente_flag"] = out[self.coluna].isna().astype(int)
        chave = pd.MultiIndex.from_frame(out[ESTRATOS])
        estimada = pd.Series(self.medianas_.reindex(chave).to_numpy(), index=out.index)
        out["renda_tratada"] = out[self.coluna].fillna(estimada).fillna(self.mediana_global_)
        return out.drop(columns="faixa_idade")


# --------------------------------------------------------------------------
# A2 (parte 2) · reponderação com alvo na população do funil
# --------------------------------------------------------------------------
def pesos_reweighing(treino: pd.DataFrame, funil: pd.DataFrame | None = None) -> pd.Series:
    """w = P_alvo(grupo) * P(y) / P_treino(grupo, y).

    Com `funil=None` é o reweighing clássico (Kamiran & Calders, AIF360),
    que torna grupo e alvo independentes. Passando o funil, P_alvo(grupo) é a
    participação do grupo nas propostas, o que também corrige a
    representatividade (índice efetivo).
    """
    n = len(treino)
    p_y = treino[ALVO].value_counts(normalize=True)
    p_gy = treino.groupby([GRUPO, ALVO]).size() / n
    if funil is None:
        p_g = treino[GRUPO].value_counts(normalize=True)
    else:
        p_g = funil[GRUPO].value_counts(normalize=True)
    w = [p_g[g] * p_y[y] / p_gy[(g, y)] for g, y in zip(treino[GRUPO], treino[ALVO])]
    return pd.Series(w, index=treino.index, name="sample_weight")
