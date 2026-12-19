# MBA Inteli · Data Engineering (Nível 2)

Conceitos e entrega da Eletiva **Data Engineering · Nível 2** do MBA em IA e Dados para Negócios do Inteli.

```
.
├── conceitos/   resumos das 16 aulas, organizados pelo ciclo de vida do dado
└── entrega/     artefato avaliado: Plano de Melhoria de Data Quality (3 slides)
    └── validacao/  gates de validação executáveis com dados sintéticos
```

## Conceitos

| # | Tema | Aulas |
|---|---|---|
| [01](conceitos/01-ciclo-de-vida-e-pipelines.md) | Ciclo de vida da Engenharia de Dados e pipelines | 1–2 |
| [02](conceitos/02-qualidade-de-dados.md) | Custo do bad data e pilares da qualidade | 3–4 |
| [03](conceitos/03-vieses-em-dados.md) | Vieses em dados: tipos, identificação e mitigação | 5–6 |
| [04](conceitos/04-validacao-de-dados.md) | Validação de dados e automação | 7–8 |
| [05](conceitos/05-limpeza-e-valores-ausentes.md) | Limpeza de dados e valores ausentes | 9–10 |
| [06](conceitos/06-etl-elt-e-orquestracao.md) | ETL vs ELT e orquestração | 11–12 |
| [07](conceitos/07-feature-engineering-e-feature-store.md) | Feature engineering e feature store | 13–14 |
| [08](conceitos/08-observabilidade-e-dataops.md) | Observabilidade e DataOps | 15–16 |

Índice e glossário: [`conceitos/README.md`](conceitos/README.md).

## Entrega

**Plano de Melhoria de Data Quality para um modelo de risco de crédito com viés** ([PDF](entrega/Plano_Data_Quality_Credito.pdf) · [texto](entrega/plano-data-quality-credito.md) · [como atende ao barema](entrega/README.md)).

1. **Métricas:** completude segmentada, representatividade e consistência do rótulo, com thresholds operacionais.
2. **Ações:** imputação estratégica com flag de ausência e amostragem estratificada com reponderação, com trade-offs.
3. **Validação:** três gates automatizados (bronze, silver, pré-treino) com alertas e fluxo de exceção.

Para rodar a validação:

```bash
cd entrega/validacao && pip install -r requirements.txt && pytest -q
```

## Observação sobre o material do curso

Os PDFs do guia, do barema, das aulas e as transcrições das videoaulas são material do Inteli e não estão versionados aqui. Os resumos em `conceitos/` são anotações pessoais de estudo.
