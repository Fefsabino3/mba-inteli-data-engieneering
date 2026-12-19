"""Gera uma base sintética de propostas de crédito que reproduz o mini-case.

Não existe dataset no artefato: esta base só serve para provar que as regras
de validação disparam (e deixam de disparar depois das ações). Os números são
ilustrativos e seguem o cenário do slide 2:

- mulheres são 48% do funil de propostas, mas só ~30% da base de treino
  (aprovados com desfecho observado);
- renda nula em ~11% das mulheres e ~4% dos homens, concentrada em autônomas
  (ausência informativa);
- uma fração pequena de rótulos inconsistentes com os dias de atraso.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

OCUPACOES = ["clt", "autonomo", "servidor", "empresario"]
UFS = ["SP", "RJ", "MG", "BA", "PE", "RS"]


def gerar_funil(n: int = 20_000, seed: int = 42) -> pd.DataFrame:
    """Todas as propostas recebidas (população de referência)."""
    rng = np.random.default_rng(seed)
    genero = rng.choice(["F", "M"], size=n, p=[0.48, 0.52])

    # Mulheres concentradas em ocupação autônoma/informal no cenário.
    p_ocup_f = [0.40, 0.42, 0.12, 0.06]
    p_ocup_m = [0.50, 0.22, 0.13, 0.15]
    ocupacao = np.where(
        genero == "F",
        rng.choice(OCUPACOES, size=n, p=p_ocup_f),
        rng.choice(OCUPACOES, size=n, p=p_ocup_m),
    )
    idade = rng.integers(18, 75, size=n)
    uf = rng.choice(UFS, size=n)
    renda = np.round(rng.lognormal(mean=8.1, sigma=0.55, size=n), 2)
    tempo_emprego = np.clip(rng.normal(6, 4, size=n), 0, None).round(1)
    historico = rng.integers(0, 13, size=n)  # meses pagos em dia nos últimos 12
    score = np.clip(rng.normal(620, 120, size=n), 0, 1000).round()

    df = pd.DataFrame(
        {
            "id_proposta": np.arange(1, n + 1),
            "id_cliente": np.arange(100_001, 100_001 + n),
            "data_proposta": pd.Timestamp("2026-01-01")
            + pd.to_timedelta(rng.integers(0, 330, size=n), unit="D"),
            "genero": genero,
            "idade": idade,
            "uf": uf,
            "ocupacao": ocupacao,
            "renda_declarada": renda,
            "tempo_emprego": tempo_emprego,
            "historico_pagamento_12m": historico,
            "score_bureau": score,
        }
    )
    return df


def gerar_base_treino(
    funil: pd.DataFrame, seed: int = 7, corrigir_rotulo: bool = False
) -> pd.DataFrame:
    """Histórico de aprovados com desfecho (viés de seleção + histórico)."""
    rng = np.random.default_rng(seed)
    df = funil.copy()

    # Política passada aprovava menos mulheres (viés histórico): só aprovados
    # têm desfecho, os recusados são os "aviões que não voltaram".
    p_aprov = np.where(df["genero"] == "F", 0.32, 0.70)
    aprovado = rng.random(len(df)) < p_aprov
    df = df[aprovado].copy()

    # Ausência de renda: MAR (autônomos) + componente MNAR nas mulheres.
    p_nulo = np.where(df["ocupacao"] == "autonomo", 0.10, 0.02)
    p_nulo = np.where(df["genero"] == "F", p_nulo + 0.05, p_nulo)
    nulo = rng.random(len(df)) < p_nulo
    df.loc[nulo, "renda_declarada"] = np.nan

    # Desfecho.
    dias = rng.choice([0, 15, 45, 95, 180], size=len(df), p=[0.70, 0.12, 0.07, 0.06, 0.05])
    df["dias_atraso_max"] = dias
    df["flag_inadimplente_90d"] = (dias >= 90).astype(int)
    df["status_contrato"] = np.where(dias >= 90, "inadimplente", "adimplente")

    if not corrigir_rotulo:
        # 1,5% de rótulos que contrariam a regra (erro de transformação).
        erro = rng.random(len(df)) < 0.015
        df.loc[erro, "flag_inadimplente_90d"] = 1 - df.loc[erro, "flag_inadimplente_90d"]
        # Desfecho não observado (contrato sem maturação/sem histórico)
        # concentrado nas mulheres.
        p_sem_rotulo = np.where(df["genero"] == "F", 0.09, 0.02)
    else:
        p_sem_rotulo = np.full(len(df), 0.02)
    sem_rotulo = rng.random(len(df)) < p_sem_rotulo
    df["flag_inadimplente_90d"] = df["flag_inadimplente_90d"].astype("Int64")
    df.loc[sem_rotulo, "flag_inadimplente_90d"] = pd.NA

    return df.reset_index(drop=True)
