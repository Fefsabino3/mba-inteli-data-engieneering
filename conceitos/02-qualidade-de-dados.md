# 02 · Qualidade de dados: custo do *bad data* e pilares

> Aulas 3 e 4

## O custo do bad data

Qualidade de dados deixa de ser um problema técnico e passa a ser um **ofensor do P&L**. O impacto raramente aparece no momento da falha: surge depois, como perda de receita, ineficiência, risco de compliance e oportunidade perdida.

| Caso | O que houve | Impacto |
|---|---|---|
| Unity (2022) | Dados externos incorretos de um cliente ingeridos sem validação contaminaram o modelo de *audience pinpointer* (bidding de anúncios) | ~US$ 110 mi de receita, ações −37% |
| **Equifax (2022)** | Erro de código na transformação do histórico em variáveis do score (ex.: *inquiries within one month*, *age of oldest tradeline*) | 300 mil+ clientes com score errado em ≥ 20 pontos, ações coletivas |
| Uber (2017) | Comissão calculada sobre tarifa bruta em vez de líquida por 2,5 anos | US$ 45 mi em reembolsos |

Pesquisas citadas: 43% dos COOs apontam problemas de qualidade (IBM IBV 2025); 25% das organizações perdem mais de US$ 5 mi/ano (Data Culture Survey 2023).

O caso Equifax é o mais próximo do mini-case: erro na **transformação de features de crédito** que distorce o score de milhões de pessoas.

### Como mitigar

1. **Data Testing**: valida acurácia, completude e consistência ao longo do pipeline (nulos, ranges, dados desatualizados).
2. **Testes unitários e de integração**: garantem que dados estejam corretos isoladamente e integrados.
3. **Data Governance**: regras de uso, acesso, *ownership* e padrões, alinhando o que é "dado confiável".
4. **Data Observability**: monitoramento contínuo, anomalias, causa raiz via linhagem.

## Os seis pilares (dimensões) da qualidade

| Pilar | Pergunta | Exemplo da fábrica | Exemplo em crédito |
|---|---|---|---|
| **Atualidade** | O dado está atualizado? | Dado chega 2h atrasado; máquina parou e painel mostra "OK" | Bureau de crédito defasado |
| **Precisão** | O dado está correto? | Sensor envia 300 °C, máquina opera entre 70–90 °C | Renda digitada com zeros a mais |
| **Completude** | O dado está completo? | `product_id` vazio, volume por SKU errado | `renda_declarada` nula concentrada num grupo |
| **Consistência** | Os números batem entre si? | Mesma máquina com nomes diferentes, produção duplicada | Rótulo de inadimplência que não bate com dias de atraso |
| **Conformidade** | Existe um padrão? | `timestamp` em formatos diferentes | CPF/UF fora de formato |
| **Integridade** | É possível conectar a outros dados? | `product_id` inexistente no cadastro (registro órfão) | Proposta sem cliente correspondente |

> Escolha as dimensões úteis para o seu caso de uso e defina métricas para elas. Não é preciso aplicar todas de uma vez, nem da mesma forma para todos os ativos.

## Ligação com o artefato

O barema pede "3 métricas exatas de DQ (ex.: Completude, Consistência)" e alerta para **não confundir métricas de qualidade de dados com métricas do modelo** (AUC, acurácia, paridade). As três métricas do plano vêm destes pilares: completude segmentada, representatividade (cobertura/completude da população) e consistência do rótulo.
