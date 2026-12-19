# 01 · Ciclo de vida da Engenharia de Dados e pipelines

> Aulas 1 e 2 · Prof. Wescley Trajano

## Ideia central

A IA que aparece para o usuário (recomendação da Netflix, playlists do Spotify, resumo de avaliações no Mercado Livre) é só a ponta do iceberg. Por baixo existe uma pirâmide:

| Camada | O que acontece |
|---|---|
| IA e Deep Learning | Aplicações finais |
| Machine Learning e experimentação | Testes A/B, algoritmos |
| Analytics | Métricas, segmentações, agregações, **features**, dados de treino |
| Preparação de dados | Limpeza, detecção de anomalias |
| **Engenharia de Dados** | Fluxo confiável, infraestrutura, pipelines, ETL, armazenamento |
| Fontes de dados | Sistemas, logs, sensores, dados externos, dados de usuários |

> Engenharia de Dados **não é sobre ferramentas, é sobre processo**: garantir que os dados certos cheguem, no formato certo e no tempo certo, para suportar decisões e aplicações de negócio.

## Pipeline de dados

- **Pipeline** é o caminho que o dado percorre da origem (máquinas, sistemas, usuários) até o destino (dashboard, modelo de IA, sistema operacional).
- Um pipeline de dados pode conter vários **pipelines ETL**, além de enriquecimento, gestão de metadados e **linhagem (lineage)**.
- Opera em **batch** (lote) ou **streaming** (tempo real).

### Ciclo de vida (Reis & Housley, *Fundamentos de Engenharia de Dados*)

`Geração → Ingestão → Transformação → Disponibilização (Analytics / ML)`, com armazenamento atravessando tudo e as *undercurrents*: segurança, gerenciamento de dados, DataOps, arquitetura, orquestração e engenharia de software.

## Caso prático: fábrica com manutenção preditiva

Objetivo: prever falhas de máquinas antes que ocorram. Cada máquina gera, por hora, um TXT de ~1 MB (produção, horário, velocidade, paradas, alertas, parâmetros).

| Etapa | O que faz | Resultado |
|---|---|---|
| 1. Fonte | Máquinas com sensores | Arquivos TXT |
| 2. Ingestão | Processo monitora a pasta, identifica arquivo por máquina/data/hora, copia para camada central, registra log | Camada **raw/bruta** preservada para auditoria e reprocessamento |
| 3. Validação | Formato, colunas obrigatórias, padrão de nome, horário coerente, campos críticos vazios, duplicidade | Válidos seguem; inválidos vão para **quarentena** |
| 4. Transformação e enriquecimento | Estruturar TXT em tabela, padronizar datas/tipos, tratar nulos, deduplicar, adicionar contexto (cadastro de máquina, turno, planta) | Tabela confiável |
| 5. Armazenamento | Bruto → limpo/padronizado → pronto para negócio (equivale a **bronze / silver / gold**) | Governança por uso |
| 6. Consumo analítico | Dashboards de produção, utilização, paradas | Gestão proativa |
| 7. Aplicações de IA | Features: paradas nas últimas 24h, MTBF, variação de velocidade | Probabilidade de falha, manutenção preventiva |

**Riscos da arquitetura:** perda de arquivos, duplicidade (estoque inflado), falta de padronização entre máquinas, falta de monitoramento (erro passa dias despercebido) e baixa escalabilidade.

## Ligação com o artefato

O plano de crédito usa a mesma lógica de camadas: **bronze** (ingestão), **silver** (transformação) e **pré-treino / feature store**, com quarentena para o que falha.
