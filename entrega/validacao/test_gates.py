"""Testes de CI: provam que cada gate dispara no mini-case e libera após as ações."""

import pandas as pd

from acoes import ImputadorRenda, pesos_reweighing, split_estratificado
from checks_dq import (
    ALVO,
    check_completude,
    check_representatividade,
    check_sinteticos_fora_do_teste,
    gate_bronze,
    indice_representatividade,
)
from dados_sinteticos import gerar_base_treino, gerar_funil
from pipeline import executar


def _criticos(resultados):
    return [r.regra for r in resultados if r.severidade == "critico"]


def test_mini_case_bloqueia_no_silver():
    rel = executar(corrigido=False)
    assert "pre_treino" not in rel
    criticos = _criticos(rel["silver"])
    assert any("completude" in c for c in criticos)
    assert "consistência do rótulo" in criticos


def test_mini_case_tem_representatividade_abaixo_de_0_8():
    funil = gerar_funil()
    base = gerar_base_treino(funil)
    idx = indice_representatividade(base, funil)
    assert idx["F"] < 0.8  # ~0,63 no cenário do slide 2
    assert "representatividade (índice) pior grupo" in _criticos(check_representatividade(base, funil))


def test_cenario_corrigido_libera_o_treino():
    rel = executar(corrigido=True)
    assert set(rel) == {"bronze", "silver", "pre_treino"}
    for resultados in rel.values():
        assert not _criticos(resultados)


def test_reweighing_com_funil_corrige_indice_efetivo():
    funil = gerar_funil()
    base = gerar_base_treino(funil, corrigir_rotulo=True)
    base = base[base[ALVO].notna()].astype({ALVO: int})
    treino, _, _ = split_estratificado(base)
    pesos = pesos_reweighing(treino, funil)
    idx = indice_representatividade(treino, funil, pesos=pesos)
    assert idx.min() >= 0.8


def test_imputador_ajusta_so_no_treino_e_cria_flag():
    funil = gerar_funil()
    base = gerar_base_treino(funil, corrigir_rotulo=True)
    base = base[base[ALVO].notna()].astype({ALVO: int})
    treino, _, teste = split_estratificado(base)
    imp = ImputadorRenda().fit(treino)
    medianas_antes = imp.medianas_.copy()
    out = imp.transform(teste)
    pd.testing.assert_series_equal(imp.medianas_, medianas_antes)  # transform não reajusta
    assert out["renda_tratada"].notna().all()
    assert (out["renda_ausente_flag"] == teste["renda_declarada"].isna().astype(int)).all()
    assert "genero" not in imp.medianas_.index.names
    assert not _criticos(check_completude(out, "renda_tratada"))


def test_bronze_pega_duplicidade_e_range():
    funil = gerar_funil(n=500)
    ruim = pd.concat([funil, funil.head(3)])
    ruim.loc[ruim.index[0], "score_bureau"] = 1200
    criticos = _criticos(gate_bronze(ruim))
    assert "id_proposta único (duplicados)" in criticos
    assert "score_bureau entre 0 e 1000 (violações)" in criticos


def test_sintetico_no_teste_bloqueia():
    teste = pd.DataFrame({"is_synthetic": [False, True]})
    assert check_sinteticos_fora_do_teste(teste).severidade == "critico"
