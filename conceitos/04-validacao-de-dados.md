# 04 · Validação de dados e automação

> Aulas 7 e 8

## Conceito

| Conceito | O que significa | Exemplo |
|---|---|---|
| Qualidade de dados | **Estado** do dado | Dados incompletos ou inconsistentes |
| Validação de dados | **Processo** de controle | Regra que impede ou detecta o erro |

A validação garante que os dados atendam a critérios antes do processamento, como a checagem de documentos na entrada. Não existe validação única para todos os casos: **validação é sobre contexto**.

Problemas comuns: duplicados, incompletos, formatação inconsistente, desatualizados/obsoletos, erros de entrada humana. Somam-se a isso migrações massivas e até **envenenamento de dados**.

## Traduzir risco de negócio em regra

Estrutura de uma regra de validação:

- **Variável**: o que está sendo validado
- **Condição**: regra lógica
- **Threshold** (opcional): tolerância
- **Ação**: o que acontece se violar

| Problema abstrato | Regra objetiva |
|---|---|
| "Volume estranho" | volume ≥ 0 |
| "Entrega inconsistente" | entregue ≤ enviado |
| "Datas erradas" | data_entrega ≥ data_pedido |
| "Cliente duplicado" | ID único por cliente |

## Tipos de teste (testes unitários de dados)

| Verificação | Garante | Exemplo |
|---|---|---|
| Alcance (range) | Valores dentro de limites | Idade 0–120; valor financeiro não negativo |
| Tipo | Tipo correto | Data é data; numérico sem "N/A" |
| Formato | Padrão definido | E-mail com "@"; telefone regional |
| Consistência | Coerência entre campos | País = França ⇒ cidade ≠ Tóquio |
| Unicidade | Sem duplicidade | ID de cliente único |
| Existência | Obrigatórios não nulos | Pedido tem valor |
| Integridade referencial | Relações válidas entre tabelas | Pedido ligado a cliente existente |

## Como escrever os testes

- **Planilhas** (Excel/Sheets): validação básica de células.
- **SQL**: consulta agendada (ex.: Snowflake de seg. a sex. às 8h verifica se chegaram linhas nas últimas 24h; se não, alerta).
- **Great Expectations (GX)**: *expectations* como `expect_column_values_to_not_be_null` na coluna `user_id`. Regras centralizadas, versionadas, documentadas e reutilizáveis. Atua após a ingestão, durante transformações e **antes de alimentar dashboards ou modelos**, impedindo que dado incorreto avance.

Outras ferramentas recomendadas no guia do artefato: **Pandera** (schemas tipados para DataFrames), **Soda Core** (checks com alertas) e **dbt tests** (testes declarativos no warehouse).

## Automação e maturidade (Aula 8)

> "Sem validação, não existe escala em dados, só escala de erro."

Curva de maturidade: Nível 1 dados inconsistentes → 2 correção manual → 3 **regras automatizadas** → 4 **monitoramento contínuo** → 5 data observability + IA.

Benefícios: precisão, eficiência, escalabilidade e tempo real. Aplicações em finanças e compliance (validar alocações, dados de clientes e de terceiros conforme regulação).

Ferramentas de mercado citadas: Numerous.ai (planilhas com IA), Astera, Talend, Datameer (Snowflake), Informatica, Alteryx.

## Ligação com o artefato

O slide 3 do plano é essa aula aplicada: regras com variável, condição, threshold e **ação** (quarentena, bloquear publicação, bloquear treino), versionadas em Git e executadas automaticamente em cada camada. A pasta [`entrega/validacao`](../entrega/validacao) tem uma versão executável.
