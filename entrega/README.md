# Entrega · Artefato da Eletiva Data Engineering (Nível 2)

**Desafio:** construir um plano de Data Quality que ataque o viés de um modelo de crédito sem depender de dataset externo, cobrindo métricas, ações de engenharia e validação automatizada.

**Mini-case:** um modelo de IA de risco de crédito apresenta vieses contra um grupo demográfico; a auditoria aponta dados históricos de treino incompletos e desbalanceados. Não há dataset: o plano trabalha sobre a estrutura lógica de uma base de concessão (perfil demográfico, renda, histórico de pagamento, score, inadimplência/aprovado).

| Item | Detalhe |
|---|---|
| Formato | Exatamente 3 slides (.ppt ou .pdf) |
| Submissão | Pasta do Drive via Adalove (upload feito pelo aluno) |
| Prazo | Semana 10 (20/12/2026) |

## Arquivos

| Arquivo | O que é |
|---|---|
| [`Plano_Data_Quality_Credito.pdf`](Plano_Data_Quality_Credito.pdf) | **Versão para submeter** |
| [`Plano_Data_Quality_Credito.pptx`](Plano_Data_Quality_Credito.pptx) | Versão editável |
| [`plano-data-quality-credito.md`](plano-data-quality-credito.md) | Conteúdo dos slides em texto |
| [`validacao/`](validacao) | Gates executáveis com dados sintéticos e testes de CI |
| [`fonte/build_deck.js`](fonte/build_deck.js) | Gerador do PPTX (pptxgenjs). Usa caminhos do ambiente onde foi gerado (`/mnt/...`); ajuste `out` e o `require` do tema para rodar localmente |

## Como o plano atende ao barema

| Dimensão (peso) | Critério "Excepcional" | Onde está |
|---|---|---|
| Métricas de DQ (25%) | 3 métricas exatas de DQ, explicando o impacto de cada uma no modelo de crédito; sem confundir com métricas do modelo | Slide 1: completude segmentada, representatividade, consistência do rótulo, cada uma com campo, ligação com o viés e threshold. Rodapé separa DQ de fairness do modelo |
| Mitigação de viés (30%) | 2 ações técnicas claras (reamostragem, imputação estratégica) que atacam a raiz do viés no dataset | Slide 2: A1 imputação por mecanismo de ausência com flag; A2 split estratificado + reweighing; trade-offs e guardrails explícitos |
| Validação automatizada (30%) | Arquitetura lógica para validação contínua no pipeline, com testes antes do treino | Slide 3: 3 gates (bronze, silver, pré-treino), frequência, ação na falha, matriz de alertas e fluxo de exceção. Prova executável em `validacao/` |
| Formatação e síntese (15%) | Exatamente 3 slides, linguagem técnica com postura executiva de plano de ação | 3 slides, títulos-mensagem, sem código solto |

## Conceitos de cada aula usados

Ver [`../conceitos`](../conceitos). Os principais: pilares de qualidade (aula 4), tipos de viés (5–6), regras de validação e GX (7–8), MCAR/MAR/MNAR e imputação (9–10), orquestração em DAG (12), feature store, drift e skew (14), observabilidade e DataOps (15–16).

## Checklist antes de submeter

- [ ] Conferir que o PDF tem exatamente 3 páginas
- [ ] Revisar nome e dados do aluno no rodapé, se exigido
- [ ] Subir o PDF na pasta do Drive indicada na Adalove
