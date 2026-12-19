"""Roda os três gates do plano sobre a base sintética e imprime o relatório.

Uso:
    python pipeline.py            # cenário do mini-case (deve bloquear)
    python pipeline.py --corrigido # rótulo corrigido na origem + ações A1/A2

Em produção cada função `gate_*` seria uma tarefa da DAG (Airflow/Dagster):
GX/Soda no bronze, dbt tests no silver e Pandera + GX Checkpoint no
pré-treino. Se um gate tem resultado crítico, as tarefas seguintes não rodam.
"""

from __future__ import annotations

import argparse
import sys

import pandas as pd

from acoes import ImputadorRenda, pesos_reweighing, split_estratificado
from checks_dq import (
    ALVO,
    Resultado,
    check_completude,
    check_consistencia_rotulo,
    check_drift,
    check_representatividade,
    check_sinteticos_fora_do_teste,
    gate_bronze,
)
from dados_sinteticos import gerar_base_treino, gerar_funil


def executar(corrigido: bool = False, aplicar_acoes: bool | None = None) -> dict[str, list[Resultado]]:
    if aplicar_acoes is None:
        aplicar_acoes = corrigido
    funil = gerar_funil()
    base = gerar_base_treino(funil, corrigir_rotulo=corrigido)
    relatorio: dict[str, list[Resultado]] = {}

    # Gate 1 · bronze (ingestão)
    relatorio["bronze"] = gate_bronze(base)
    if not all(r.passou for r in relatorio["bronze"]):
        return relatorio  # lote vai para quarentena

    # Silver · A2 parte 1 (split) antes de ajustar qualquer coisa, sem leakage
    rotulada = base[base[ALVO].notna()].copy()
    rotulada[ALVO] = rotulada[ALVO].astype(int)
    treino, val, teste = split_estratificado(rotulada)

    if aplicar_acoes:
        imp = ImputadorRenda().fit(treino)  # fit SÓ no treino
        treino, val, teste = (imp.transform(d) for d in (treino, val, teste))
        coluna_renda = "renda_tratada"
    else:
        coluna_renda = "renda_declarada"

    # Gate 2 · silver (transformação)
    relatorio["silver"] = check_completude(treino, coluna_renda) + check_consistencia_rotulo(base)
    if not all(r.passou for r in relatorio["silver"]):
        return relatorio  # tabela não é publicada

    # Gate 3 · pré-treino / feature store
    pesos = pesos_reweighing(treino, funil) if aplicar_acoes else None
    relatorio["pre_treino"] = (
        check_representatividade(treino, funil, pesos=pesos)
        + check_drift(treino, teste, coluna_renda)
        + [check_sinteticos_fora_do_teste(teste)]
    )
    return relatorio


def imprimir(relatorio: dict[str, list[Resultado]]) -> bool:
    icone = {"ok": "OK ", "atencao": "ATN", "critico": "XXX"}
    ok_geral = True
    for gate, resultados in relatorio.items():
        print(f"\n== Gate {gate} ==")
        for r in resultados:
            print(f"  [{icone[r.severidade]}] {r.regra:<45} {r.valor:>10.4f}  (threshold {r.threshold})")
        ok_geral &= all(r.passou for r in resultados)
    for proximo in ("bronze", "silver", "pre_treino"):
        if proximo not in relatorio:
            print(f"\n== Gate {proximo} == não executado (gate anterior bloqueou)")
    print("\nResultado:", "dados liberados para o treino" if ok_geral and "pre_treino" in relatorio
          else "pipeline BLOQUEADO: alerta crítico para Eng. de Dados on-call e Data Owner")
    return ok_geral and "pre_treino" in relatorio


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--corrigido", action="store_true")
    args = p.parse_args()
    pd.set_option("display.width", 120)
    sys.exit(0 if imprimir(executar(corrigido=args.corrigido)) else 1)
