# 06 · ETL vs ELT e orquestração de pipelines

> Aulas 11 e 12

## ETL vs ELT

- **ETL** (Extract → Transform → Load): transforma antes de carregar.
- **ELT** (Extract → Load → Transform): carrega bruto e transforma depois, no destino.

Contexto histórico: anos 70, armazenar era caro, então só se guardava o transformado (ETL). Anos 90/2000, data warehouses (Oracle, IBM) centralizam ERP/CRM, mas toda mudança de layout exigia reescrever integrações. Pós-2010, cloud (AWS, GCP) barateia e elastiza o armazenamento, e o ELT cresce.

| Critério | ETL | ELT |
|---|---|---|
| Disponibilidade/armazenamento | Pergunta antes "quais dados e para quê?"; só parte chega ao destino | Guarda tudo (estruturado e não estruturado, logs, histórico) |
| Flexibilidade | Regras rígidas, mudar exige refazer | Novas perguntas rápidas, o bruto continua disponível |
| Acessibilidade | Relatórios fechados, controle com TI | Democratização (ex.: Genie no Databricks, consulta por prompt) |
| Escalabilidade | Mais difícil (transformar antes de guardar) | Maior (ex.: Black Friday 10x) |
| Velocidade | Carga mais lenta, consumo pronto | Carga rápida, transformação depois |
| Manutenção | Legado on-premise, mais esforço | Cloud, escala em poucos cliques |
| **Conformidade** | Mais simples (ex.: CPF já mascarado) | Risco maior: bruto completo exige controle rígido de acesso |
| Melhor para | Ambientes regulados (LGPD, auditoria bancária), relatórios previsíveis | Grandes volumes, múltiplas fontes, **IA/ML** |

Na prática o modelo é **híbrido**, até dentro de um mesmo produto.

## Orquestração

Um produto real (um dashboard, um modelo) depende de muitos pipelines interdependentes. Se uma tarefa do pipeline A falha, ou roda 2 segundos atrasada, o pipeline D quebra.

| Conceito | O que é |
|---|---|
| Scheduling | Disparar tarefa num horário |
| Automação | Eliminar intervenção manual, por horário ou **evento** (trigger) |
| **Orquestração** | Coordenar, agendar, monitorar e gerenciar tarefas interdependentes, respeitando dependências |

### DAG (Directed Acyclic Graph)

"Checklist inteligente": **nós** são tarefas e **arestas** são dependências. Exemplo: carregar vendas → separar por moeda → converter EUR/GBP para USD → consolidar por país → relatório global. Não dá para consolidar antes de converter.

No Airflow, a DAG é Python: nome, `start_date`, `schedule` (ex.: diário à meia-noite), tarefas (ex.: `BashOperator`) e dependência `t1 >> t2`.

Benefícios: automação, **rastreabilidade** (qual etapa parou), reprodutibilidade e eficiência.

### Boas práticas

1. Tarefas **idempotentes** (mesmo input, mesmo resultado; facilita retry e reprocessamento).
2. Falha é fluxo normal: políticas de **retry, alertas, timeouts e fallbacks**.
3. Monitorar: alertas e dashboard de status.
4. **Versionar tudo** no Git (DAGs, configs, schemas, transformações) para permitir rollback.
5. Documentar dependências e **donos** de cada etapa.
6. Começar simples e iterar.

### Ferramentas

| Ferramenta | Destaque |
|---|---|
| **Apache Airflow** | Padrão open source, DAGs em Python, comunidade grande |
| Prefect | Mais "pythônico", bom com erros dinâmicos |
| Dagster | Orientado a *software-defined assets*, forte em qualidade de dados |
| **dbt** | Não é orquestrador completo; foco em transformação no warehouse, com testes |

## Ligação com o artefato

Os gates de validação do plano rodam **dentro da DAG** (GX Checkpoint, dbt tests após o build). Se o gate falha, a tarefa seguinte (publicar a tabela, treinar) não executa. Regras versionadas no Git e testadas em CI.
