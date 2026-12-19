# Conceitos · Eletiva Data Engineering (Nível 2)

Resumos das 16 videoaulas (Prof. Wescley Trajano), organizados na ordem do ciclo de vida do dado. Fontes: slides das aulas 1 a 8 e transcrições das videoaulas 1 a 16 na Adalove.

| # | Tema | Aulas | Usa no artefato |
|---|---|---|---|
| [01](01-ciclo-de-vida-e-pipelines.md) | Ciclo de vida da Engenharia de Dados e pipelines | 1–2 | Camadas bronze/silver/gold, quarentena |
| [02](02-qualidade-de-dados.md) | Custo do bad data e os 6 pilares da qualidade | 3–4 | **Slide 1 · Métricas** |
| [03](03-vieses-em-dados.md) | Tipos de viés, identificação e mitigação | 5–6 | **Slides 1 e 2** |
| [04](04-validacao-de-dados.md) | Validação de dados e automação | 7–8 | **Slide 3 · Validação** |
| [05](05-limpeza-e-valores-ausentes.md) | Data cleansing, MCAR/MAR/MNAR e imputação | 9–10 | **Slide 2 · Ação A1** |
| [06](06-etl-elt-e-orquestracao.md) | ETL vs ELT e orquestração (DAGs) | 11–12 | Gates dentro da DAG |
| [07](07-feature-engineering-e-feature-store.md) | Feature engineering e feature store | 13–14 | Gate pré-treino, drift |
| [08](08-observabilidade-e-dataops.md) | Observabilidade de dados e DataOps | 15–16 | Alertas e exceções |

## Fio condutor da disciplina

1. A IA é a ponta do iceberg; a base é um **pipeline confiável** (aulas 1–2).
2. Dado ruim custa dinheiro e reputação, e se mede por **pilares de qualidade** (3–4).
3. Dado também pode ser **enviesado** mesmo sem estar "errado" (5–6).
4. Riscos viram **regras de validação automatizadas** (7–8).
5. O que falha é **limpo/imputado** conforme o mecanismo da ausência (9–10).
6. As transformações rodam em **ETL/ELT orquestrados** (11–12).
7. O dado vira **feature**, servida de forma consistente pela **feature store** (13–14).
8. Tudo é **observado** continuamente e operado por **DataOps** (15–16).

## Glossário rápido

| Termo | Significado |
|---|---|
| Bronze / Silver / Gold | Camadas bruta, limpa/padronizada e pronta para negócio |
| Quarentena | Área para dados que falharam na validação |
| Threshold | Tolerância de uma regra de validação |
| MCAR / MAR / MNAR | Ausência completamente aleatória / explicada por outras variáveis / dependente do próprio valor |
| Data leakage | Informação do teste (ou do futuro) vazando para o treino |
| Reweighing | Reponderar amostras para equilibrar grupo × rótulo |
| DAG | Grafo acíclico dirigido de tarefas e dependências |
| Idempotência | Rodar de novo com o mesmo input dá o mesmo resultado |
| Drift | Mudança no comportamento/distribuição do mundo real |
| Training-serving skew | Feature calculada de um jeito no treino e de outro em produção |
| PSI | Population Stability Index, medida de drift (< 0,1 estável, 0,1–0,2 atenção, > 0,2 drift) |
| Data downtime | Período em que o dado está ausente, parcial ou errado |
| Lineage | Linhagem: caminho do dado da origem ao consumo |
| Data Owner / Steward | Dono do dado (decide) / guardião operacional da qualidade |
