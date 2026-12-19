# Validação executável do plano

Prova de conceito do slide 3: os três gates rodando sobre uma base **sintética** que reproduz o mini-case (o artefato não usa dataset externo). Serve para mostrar que cada regra dispara no cenário com viés e libera depois das ações.

| Arquivo | O que faz |
|---|---|
| [`dados_sinteticos.py`](dados_sinteticos.py) | Gera o funil de propostas e a base de treino com o viés do mini-case (mulheres 30% no treino vs 48% no funil; renda nula 11% vs 4%; 1,5% de rótulos inconsistentes) |
| [`checks_dq.py`](checks_dq.py) | As 3 métricas (completude segmentada, representatividade, consistência do rótulo), gate bronze, PSI e severidade ok / atenção / crítico |
| [`acoes.py`](acoes.py) | A1 imputação estratégica com flag (fit só no treino) e A2 split estratificado + reweighing |
| [`pipeline.py`](pipeline.py) | Encadeia bronze → silver → pré-treino; se um gate é crítico, os seguintes não rodam |
| [`test_gates.py`](test_gates.py) | Testes de CI |

## Como rodar

```bash
cd entrega/validacao
pip install -r requirements.txt
python pipeline.py              # mini-case: bloqueia no silver (exit 1)
python pipeline.py --corrigido  # rótulo corrigido na origem + A1/A2: libera (exit 0)
pytest -q
```

Resultado esperado do mini-case:

```
== Gate silver ==
  [XXX] completude[renda_declarada] pior grupo     0.8881  (threshold >= 98%)
  [XXX] completude[renda_declarada] gap            0.0717  (threshold <= 2 p.p.)
  [XXX] consistência do rótulo                     0.9847  (threshold >= 99.5%)
  [XXX] gap de cobertura do rótulo                 0.0617  (threshold <= 5 p.p.)
Resultado: pipeline BLOQUEADO
```

E o índice de representatividade das mulheres no treino é 0,62 (abaixo de 0,8), que o reweighing com alvo no funil leva a 1,0.

## Mapeamento para ferramentas de produção

| Aqui | Em produção |
|---|---|
| `gate_bronze` | Great Expectations / Soda Core a cada carga |
| `check_completude`, `check_consistencia_rotulo` | dbt tests após o build da camada silver |
| `check_representatividade`, `check_drift` | Pandera + GX Checkpoint como tarefa da DAG antes do treino |
| `ImputadorRenda` | `KNNImputer` / `IterativeImputer` (MICE) do scikit-learn, versionado como artefato |
| `pesos_reweighing` | `Reweighing` do IBM AIF360, passado como `sample_weight` |
| `pytest` no GitHub Actions | CI que roda as regras contra o dataset sintético a cada mudança |

Limitação assumida: os dados e números são ilustrativos. O objetivo é testar a lógica das regras, não estimar o viés real.
