# 07 · Feature Engineering e Feature Store

> Aulas 13 e 14

## Feature Engineering

**Feature** é um dado usado como sinal de entrada do modelo. *Feature engineering* é criar variáveis úteis a partir dos dados existentes para melhorar previsões. **O contexto importa mais que o valor isolado.**

Exemplo (fraude em transações): em vez de `valor = 8.000`, criar `valor_acima_da_media_do_cliente`; em vez de `hora`, `compra_de_madrugada`; em vez de `cidade`, `cidade_incomum`.

| Família | Exemplos |
|---|---|
| Financeiras | Valor relativo ao histórico, % do saldo consumido |
| Temporais | Horário comercial, madrugada, **tempo desde a última compra** |
| Geográficas | Distância da última compra (SP e Recife em 15 min é impossível), localização inédita |
| Comportamentais | Device novo, mudança brusca de canal, local com histórico de fraude |

Etapas: dimensionamento/normalização, codificação de não numéricos, agregação por tempo/entidade, união de fontes.

Por que importa: melhora o modelo, **reduz overfitting** (menos variáveis irrelevantes ou correlacionadas), facilita interpretação e aumenta robustez.

### Técnicas

| Técnica | O que faz | Cuidado |
|---|---|---|
| **Binning** | Numérico em faixas (idade: jovem/adulto/sênior) | Faixas podem ser por cliente |
| **One-hot encoding / dummies** | Categórico em colunas binárias | **Nunca** codificar app=1, web=2, store=3: cria hierarquia falsa |
| **PCA** | Combina variáveis correlacionadas em componentes (renda + consumo → poder aquisitivo); maximiza variância | Não usa rótulo |
| **LDA** | Como PCA, mas maximiza a **separação entre classes** | Usa rótulo |
| Clusterização | Perfil/cluster vira nova feature | |
| **Wrapper** (forward selection / backward elimination) | Testa subconjuntos de features pela performance do modelo | Custo computacional |

Desafio que leva à Feature Store: retrabalho entre áreas, regras duplicadas e **lógica de treino diferente da de produção**.

## Feature Store

Repositório centralizado para **armazenar, versionar e disponibilizar features** com metadados e controle de acesso. Define a transformação **uma vez** e serve valores consistentes para treino (histórico) e produção (inferência). Feature registrada fica disponível para reuso imediato.

### Cinco componentes

| Componente | Papel |
|---|---|
| **Serving** | Entrega a mesma feature, calculada do mesmo jeito, para treino (histórico) e produção (último valor via API) |
| **Storage** | *Online* (valor mais recente, decisão em tempo real) e *offline* (histórico para treino, ex.: 24 meses) |
| **Transform** | Batch (receita 30 dias), streaming (pedidos nos últimos 10 min) e on-demand (cliente na área de entrega agora?) |
| **Monitoring** | Saúde das features: **drift** (o mundo mudou, ex.: vendas migram para o digital) e **training-serving skew** (treino com gasto de 30 dias, produção com 60); disponibilidade, latência, taxa de erro, jobs |
| **Registry** | Catálogo central: definições, metadados, quem pode acessar, como servir |

## Ligação com o artefato

O terceiro gate do plano fica no **pré-treino / feature store**: representatividade, drift (PSI < 0,2 por grupo), teste KS pós-imputação e bloqueio de linhas `is_synthetic` no teste. O modelo só consome o snapshot aprovado e versionado. Atributos sensíveis não viram feature; são usados só para medir e estratificar.
