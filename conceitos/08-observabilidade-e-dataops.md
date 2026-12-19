# 08 · Observabilidade de dados e DataOps

> Aulas 15 e 16

## Observabilidade de dados

Origem na engenharia de software (disponibilidade de aplicações). Em 2019, Barr Moses (Monte Carlo) cunha **data downtime**: período em que os dados estão parciais, errados, ausentes ou imprecisos (o e-mail da manhã seguinte dizendo "esses números não parecem certos").

> Observabilidade é monitorar, gerenciar e manter os dados garantindo qualidade, disponibilidade e confiabilidade, para sair do modelo **reativo** para o **preventivo**.

### Cinco pilares

| Pilar | Pergunta | Exemplo |
|---|---|---|
| **Freshness** | Quão recente e com que frequência atualiza? | Fraude em cartão: minutos de atraso aprovam compras fraudulentas |
| **Distribution** | Os valores estão num intervalo confiável? | Hospital: média de atendimento esconde aumento de casos muito longos |
| **Volume** | A quantidade gerada/ingerida está no perfil? | Streaming: queda repentina de eventos de play/pausa indica falha de captura |
| **Schema** | A estrutura mudou? | Seguros: `valor_sinistro` dividido em bruto/líquido quebra a precificação |
| **Lineage** | Por onde o dado passou? | Varejo: margem errada no painel, rastrear do ERP ao cálculo |

### Linhagem (lineage)

Mapa do ciclo de vida: origem, lógica de transformação, sequência de sistemas, hora/versão e destino. Responde quem, o quê, quando e onde.

Níveis de granularidade: **tabela** → **coluna** (`customer_id` vira `user_key` e depois compõe `final_report`) → **relatório** (quais painéis usam a métrica) → **end-to-end** (do cadastro do cliente até a previsão do modelo).

## DataOps

Aplicação de **DevOps** a pipelines de dados. Observabilidade de software tem três pilares: **logs** (eventos), **métricas** (séries numéricas) e **traces** (eventos correlacionados).

DataOps elimina barreiras entre produtores e consumidores de dados. Ciclo: planejar (requisitos e **SLAs** com produto e engenharia) → desenvolver → integrar → testar (lógica de negócio) → release (teste) → deploy (produção) → operar → monitorar.

Escopo holístico: qualidade de dados, pipelines (schema, volume, frequência, tempo), infraestrutura (compute, rede, storage), linhagem e **FinOps** (custo de processamento).

### Do reativo ao preventivo

Fluxo comum: produto roda → detecta → registra → prioriza → diagnostica → comunica. O salto é **antecipar**: monitorar execução e qualidade, criar **backlog de oportunidades** a partir de cada incidente, analisar **causa raiz** e retroalimentar a documentação.

Exemplos do professor (área de DataOps que liderou):

- BI de saúde das pipelines em tempo real (taxa de sucesso de execução).
- **Agente de IA** lendo execuções do Azure Data Factory, notificando no Teams com resumo do erro, causa provável e sugestão de correção.
- Linhagem construída de dashboards até tabelas, medidas, colunas e partições.
- Checks de DQ em produtos críticos: range de conformidade, histórico de erros, quantidade de bases esperadas, alerta quando o valor do dia foge da média.

## Ligação com o artefato

A matriz de alertas do plano segue DataOps: severidade **atenção** (a 1 p.p. do threshold, Slack + ticket em 24h para o Data Steward) e **crítico** (threshold estourado, pipeline bloqueado + PagerDuty para Eng. de Dados on-call e Data Owner), com fluxo de exceção documentado, prazo de 30 dias e plano de correção.
