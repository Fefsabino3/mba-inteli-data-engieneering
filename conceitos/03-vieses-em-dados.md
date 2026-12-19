# 03 · Vieses em dados: tipos, identificação e mitigação

> Aulas 5 e 6

## O que é viés de dados

Modelos de ML **não são objetivos por natureza**: humanos coletam, curam e rotulam os dados de treino. Viés de dados ocorre quando os dados **não representam corretamente a realidade**. Impactos típicos: crédito negado injustamente, campanhas que não performam para certos públicos, churn enviesado.

- **Viés algorítmico**: resultado distorcido do sistema. Não vem do algoritmo em si, mas de como os dados foram coletados e codificados.
- **Viés de dados**: uma das causas do viés algorítmico; a natureza não representativa dos dados de treino.

## Tipos de viés

| Tipo | Definição | Exemplo da aula | Em crédito |
|---|---|---|---|
| **Relatório** | Frequência no dataset ≠ frequência no mundo real | Avaliações de e-commerce só com opiniões extremas | Só inadimplências graves são registradas |
| **Histórico** | Dados refletem desigualdades da época da coleta | IA de contratação com pessoas pretas sub-representadas em cargos altos | Aprovações passadas que já discriminavam um grupo viram o "rótulo" |
| **Automação** | Confiar no sistema automático independentemente da taxa de erro | Trocar peça só pela indicação do sensor | Aceitar o score sem revisão humana |
| **Seleção** (cobertura, participação, amostragem) | Base pouco representativa, pequena ou incompleta | Carro autônomo treinado só com direção diurna | Só clientes aprovados têm desfecho observado |
| **Confirmação** | Incluir dados para confirmar crenças | Gestor analisa só a linha que acha melhor | Selecionar variáveis que confirmam a política atual |
| **Exclusão** | Dados importantes deixados de fora | Paradas < 5 min não são registradas | Descartar propostas com renda nula exclui informais |
| **Medição** | Instrumento mede de forma diferente por grupo | Sensor descalibrado | Renda comprovada em uns, declarada em outros |

**Riscos:** discriminação e desigualdade, decisões imprecisas, consequências legais/éticas (multas, não conformidade), perda de confiança e **ciclos de feedback** (o modelo nega crédito, o grupo não gera histórico, o modelo "confirma" que é arriscado).

## Identificação proativa (Aula 6)

Exercício-chave: 30% dos registros sem vibração. É fonte de viés se faltar **numa planta específica**, **mais em máquinas antigas** ou **mais no turno da noite**. Só não indica viés se faltar de forma **completamente aleatória**. Esse é o mesmo raciocínio de MCAR/MAR/MNAR (ver [05](05-limpeza-e-valores-ausentes.md)).

Também: valores fisicamente impossíveis (vibração −2,0 mm/s) ou fora do range (450 °C) ensinam ao modelo padrões inexistentes.

### Checklist para avaliar viés

1. O dado representa a realidade? (lacunas, faltantes, outliers, grupos sub-representados)
2. O modelo performa igual entre grupos? (avaliar **por grupo**, não só a média)
3. Onde está o problema? (dado, modelo ou regra de decisão)
4. A mitigação é viável? (trade-off entre reduzir viés e manter performance)
5. Como evitar recorrência? (monitoramento contínuo, governança, documentação)

## Mitigação

> "Mitigar viés não é corrigir um modelo no fim. É desenhar melhor a coleta, a avaliação e a governança desde o início."

Frentes de governança: coleta de dados representativos, auditorias e avaliações contínuas, transparência (documentar decisões), ferramentas de detecção de viés, equipes inclusivas e **dados sintéticos** para cobrir grupos sub-representados.

### Métricas de imparcialidade (do **modelo**, não do dado)

| Métrica | O que mede |
|---|---|
| Paridade demográfica | Taxa de decisões positivas semelhante entre grupos |
| Igualdade de oportunidade | Acerto (recall) semelhante entre grupos quando o evento ocorre |
| Imparcialidade contrafactual | A decisão muda se só o atributo sensível mudar? |

Ferramenta citada: **IBM AI Fairness 360** (métricas e algoritmos de mitigação, como *reweighing*).

## Ligação com o artefato

O mini-case combina **viés histórico + seleção/amostragem + exclusão**. As ações do plano atacam a raiz no dado (imputação estratégica e reamostragem/reponderação), e as métricas de fairness do modelo ficam explicitamente no pós-treino, para não confundir com métricas de DQ.
