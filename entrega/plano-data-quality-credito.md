# Plano de Melhoria de Data Quality · Modelo de risco de crédito

> Versão em texto dos 3 slides entregues ([PDF](Plano_Data_Quality_Credito.pdf) · [PPTX](Plano_Data_Quality_Credito.pptx)). Os slides são a fonte oficial; este arquivo facilita leitura e revisão.

**Problema:** o modelo penaliza mulheres (grupo afetado, premissa ilustrativa) porque o histórico de treino está incompleto e desbalanceado. Base lógica `propostas_credito`, sem dataset externo.

## Slide 1 · Métricas de Data Quality

| Métrica | Campo(s) | O que mede | Ligação com o viés | Threshold operacional |
|---|---|---|---|---|
| **Completude segmentada** | `renda_declarada`, `tempo_emprego`, `historico_pagamento_12m` | % de não nulos e válidos **por segmento de `genero`**, com diagnóstico do mecanismo (MCAR/MAR/MNAR) | Renda não comprovada e informalidade se concentram nas mulheres: a ausência é informativa (MNAR). Descartar ou penalizar o nulo exclui o grupo | ≥ 98% em cada segmento e gap máx. de 2 p.p. entre mulheres e homens |
| **Representatividade** | `genero` × `flag_inadimplente_90d` | Índice = % do grupo no treino ÷ % do grupo no funil de propostas, mais volume de eventos por grupo | Com mulheres sub-representadas o modelo aprende o padrão da maioria e erra mais no grupo (viés de seleção e amostragem), como no caso Apple Card | Índice ≥ 0,8 (regra dos 4/5), ≥ 1.000 registros e ≥ 100 inadimplências por grupo |
| **Consistência do rótulo** | `flag_inadimplente_90d` vs `dias_atraso_max` e `status_contrato` | % de registros em que o rótulo segue a regra (atraso ≥ 90 dias ⇒ inadimplente = 1) e cobertura do rótulo por grupo | Só aprovados têm desfecho: os recusados são os "aviões que não voltaram" (Wald). O rótulo herda decisões passadas (viés histórico) | ≥ 99,5% consistente e diferença de cobertura ≤ 5 p.p. entre grupos |

Fronteira clara: são métricas do **dado**, medidas antes do treino. Métricas de fairness do **modelo** (paridade demográfica, igualdade de oportunidade) ficam no monitoramento pós-treino.

## Slide 2 · Ações de engenharia de dados

### A1 · Imputação estratégica com flag de ausência (camada silver)

- Diagnosticar o mecanismo antes de imputar: MCAR (< 1% da base) pode ser excluído; MAR usa imputação multivariada (KNN ou MICE) com covariáveis não sensíveis, nunca com `genero`.
- MNAR (renda não comprovada, thin-file): não imputar às cegas. Criar `renda_ausente_flag` e a categoria `sem_historico`, com features alternativas (contas pagas, tempo de conta).
- Imputador ajustado só no split de treino e versionado como artefato do pipeline.

**Trade-off:** imputação univariada reduz a variância e enfraquece correlações; MICE é mais fiel, mas custa mais processamento (mitigação: flag + teste KS antes/depois). Ajustar no dataset inteiro gera *data leakage* (mitigação: fit apenas no treino).

### A2 · Amostragem estratificada e reponderação (pré-treino / feature store)

- Split treino/validação/teste estratificado por `genero` × target, garantindo mulheres nos três conjuntos.
- Reweighing: `w = P(grupo)·P(y) ÷ P(grupo, y)`, passado ao treino como `sample_weight`. Oversampling (SMOTE-NC) só no treino e só se o grupo tiver < 1.000 registros.
- Linhas sintéticas marcadas `is_synthetic` e proibidas nos conjuntos de teste.

**Trade-off:** oversampling repete padrões (risco de overfitting e distorção das distribuições conjuntas); probabilidades ficam descalibradas (recalibrar a PD antes de usar em provisão). Guardrail: queda de AUC ≤ 1 p.p.

**Cenário simulado (ilustrativo):** 30% de mulheres no treino vs 48% no funil (índice 0,63 < 0,8); renda nula 11% nas mulheres vs 4% nos homens (gap de 7 p.p.). Meta pós-ações: índice efetivo ≥ 0,8, gap ≤ 2 p.p., AUC −1 p.p. no máximo.

## Slide 3 · Validação automatizada

Nenhum dado chega ao modelo sem passar por três gates. Cobre os 5 pilares de observabilidade (frescor, volume, esquema, distribuição, linhagem). Regras em Git, testadas em CI com dataset sintético ([`validacao/`](validacao)).

| Gate | Ferramenta e frequência | Checks | Se falhar |
|---|---|---|---|
| **Bronze · ingestão** | Great Expectations / Soda Core, a cada carga (D-1, diária) | Esquema, tipos, `id_proposta` único; frescor e volume; ranges (renda ≥ 0, score 0–1000) | Lote vai para quarentena |
| **Silver · transformação** | dbt tests, diária após o build | Completude por `genero` ≥ 98%, gap ≤ 2 p.p.; consistência do rótulo ≥ 99,5%; distribuição por grupo, não só a média | Tabela não é publicada |
| **Pré-treino · feature store** | Pandera + GX Checkpoint no DAG, a cada retreino + semanal | Representatividade ≥ 0,8 e N mínimo; drift PSI < 0,2 e skew treino × produção; `is_synthetic` fora do teste | Treino não executa |

O modelo consome só o snapshot aprovado e versionado. Fairness do modelo é medida no pós-treino.

### Quem é alertado

| Severidade | Gatilho | Canal e responsável |
|---|---|---|
| Atenção | A até 1 p.p. do threshold | Teams/Slack `#dq-credito` → Data Steward de Crédito; ticket em 24h |
| Crítico | Threshold estourado | Pipeline bloqueado + PagerDuty → Eng. de Dados on-call e Data Owner |

### Quem aprova exceção

1. Eng. de Dados abre o pedido com causa raiz e impacto por grupo.
2. Data Owner (Head de Risco de Crédito) decide, com parecer de Risco de Modelo e Compliance (LGPD).
3. Exceção vale no máximo 30 dias; a causa raiz vira item no backlog de DataOps e atualiza a documentação.
