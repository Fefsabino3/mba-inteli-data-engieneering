# 05 · Limpeza de dados e tratamento de valores ausentes

> Aulas 9 e 10

## Data cleansing

Processo de identificar e corrigir erros e inconsistências em dados brutos. Fica na etapa de **transformação e enriquecimento**, logo após a ingestão, e acontece em ciclo com a validação.

Técnicas:

- **Padronização**: um único formato (UF "SP", "sp", "São Paulo", "Sao Paulo" → "SP").
- **Valores discrepantes (outliers)**: erro, evento raro ou comportamento real? (ticket médio R$ 30–120 e surge um de R$ 10.000).
- **Deduplicação**: mesmo cliente com e-mails distintos.
- **Valores ausentes**: o tema mais delicado.
- **Validação**: às vezes descrita como etapa da limpeza, às vezes como etapa anterior; na prática coexistem.

## Primeiro o mecanismo, depois o tratamento

Caso Abraham Wald (2ª Guerra): os aviões que voltavam mostravam furos nas asas, mas era preciso reforçar onde **não havia** marcas, porque os aviões atingidos ali não voltaram. A ausência é informação.

> A decisão mais importante não é "média ou mediana?", é **qual suposição explica a ausência**.

| Mecanismo | Definição | Exemplo da fábrica | Risco de viés |
|---|---|---|---|
| **MCAR** (completamente aleatório) | Ausência independe de qualquer variável e do próprio valor | Oscilação de rede apaga temperatura em turnos/máquinas variados | Baixo; o risco é perder volume |
| **MAR** (aleatório condicionado) | Ausência explicada por **outras variáveis observadas** | Pressão falta no turno da noite, linha 3, operadores recém-treinados | Alto se ignorado |
| **MNAR** (não aleatório) | Ausência depende do **próprio valor** | Paradas longas não registradas para não afetar o indicador | Crítico; esconde problemas |

Como suspeitar:

- **MCAR**: ausência espalhada, sem concentração em grupos, causa técnica pontual.
- **MAR**: o missing aumenta em algum grupo (turno, linha, planta, operador)? Há relação com variáveis observáveis?
- **MNAR**: há incentivo para não registrar? A ausência esconde eventos ruins? O valor extremo desestimula o registro?

Em crédito: renda ausente concentrada em autônomos/informais de um grupo demográfico é **MAR** (explicável por ocupação/segmento) ou até **MNAR** (quem tem renda baixa evita declarar).

## Técnicas de imputação

| Técnica | Como funciona | Quando usar | Trade-off |
|---|---|---|---|
| **Listwise deletion** | Remove a linha inteira com qualquer nulo | % de nulos muito baixo (ex.: 0,2–1%) e MCAR | Perda massiva de dados; se MAR/MNAR, **remove o grupo** |
| **Pairwise deletion** | Usa o máximo de dados por cálculo | Análises pontuais (correlação) | Resultados inconsistentes (matriz não positiva definida) |
| **Univariada** (média, mediana, moda) | Preenche com estatística da própria coluna | MCAR, distribuição bem comportada | Sensível a outliers (média em assimétricas), **reduz variância**, enfraquece correlações |
| **Multivariada: KNN** | Usa vizinhos mais próximos (distância euclidiana) | MAR, relações entre variáveis | Custo computacional, sensível a escala |
| **Multivariada: MICE** (imputação múltipla) | Itera modelos (ex.: random forest) prevendo cada coluna pelas outras | MAR, quando precisão importa | Custo computacional alto; mais robusta |

Exemplo da aula: base de **score de crédito** com ~32 mil linhas, uma variável com ~900 nulos e outra com ~3 mil (10%). Excluir não é opção. Compara-se média vs. mediana por coluna (média > mediana indica assimetria, então mediana). Cada coluna pode ter regra diferente.

> Desenvolver senso crítico para **quando imputar e quando não imputar**, evitando criar dados artificiais ou mudar o *shape* da base.

## Ligação com o artefato

A ação A1 do plano é uma **imputação estratégica** guiada pelo mecanismo: MCAR com menos de 1% pode ser excluído; MAR usa imputação multivariada (KNN ou MICE) com covariáveis não sensíveis, nunca com `genero`; MNAR (renda não comprovada, thin-file) não é imputado às cegas e vira `renda_ausente_flag` + categoria `sem_historico` (lição de Wald: a ausência é informação). O imputador é ajustado só no split de treino para evitar *data leakage*.
