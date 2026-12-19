const path = require("path");
process.chdir(__dirname);
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");

const THEME = {
  name: "Credito DQ",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1E2A2A", lt1: "FFFFFF", dk2: "0B4F4A", lt2: "EAF3F1",
    accent1: "0B4F4A", accent2: "E39B2D", accent3: "C2533B", accent4: "5E8C84",
    accent5: "FBF1DF", accent6: "6B7775", hlink: "0B4F4A", folHlink: "5E8C84",
  },
};
const H = THEME.colors;

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = "Plano de Melhoria de Data Quality - Modelo de Risco de Crédito";
  pres.author = "Felipe";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  pres.defineSlideMaster({
    title: "CONTEUDO",
    background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: 0.5, y: 0.28, w: 12.3, h: 0.32, fontSize: 12, bold: true, color: C.accent2, margin: 0, charSpacing: 2 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.58, w: 12.3, h: 0.6, fontSize: 28, bold: true, color: C.text2, fontFace: THEME.headFontFace, margin: 0, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "sub", type: "body", x: 0.5, y: 1.22, w: 12.3, h: 0.4, fontSize: 13, color: C.accent6, margin: 0, valign: "top" }, text: "" } },
      { text: { text: "Plano de Melhoria de Data Quality · Modelo de risco de crédito  |  MBA Inteli · Eletiva Data Engineering – Nível 2", options: { x: 0.5, y: 7.08, w: 10.5, h: 0.25, fontSize: 9, color: C.accent6, margin: 0 } } },
    ],
    slideNumber: { x: 12.4, y: 7.08, w: 0.43, h: 0.25, fontSize: 9, color: C.accent6, align: "right", margin: 0 },
  });

  // ---------------- Slide 1: Métricas ----------------
  pres.addSection({ title: "Métricas" });
  let s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Métricas" });
  s.addText("1 · MÉTRICAS DE DATA QUALITY", { placeholder: "kicker" });
  s.addText("Três métricas que medem o dado onde o viés nasce", { placeholder: "title" });
  s.addText([
    { text: "Problema: ", options: { bold: true, color: C.text2 } },
    { text: "o modelo penaliza mulheres (grupo afetado, premissa ilustrativa) porque o histórico de treino está incompleto e desbalanceado. Base lógica propostas_credito, sem dataset externo." },
  ], { placeholder: "sub" });

  const metrics = [
    {
      ic: fa.FaChartPie, name: "Completude segmentada",
      campos: "renda_declarada, tempo_emprego, historico_pagamento_12m",
      mede: "% de não nulos e válidos por segmento de genero, não só na média, com diagnóstico do mecanismo da ausência (MCAR, MAR ou MNAR).",
      vies: "Renda não comprovada e informalidade se concentram nas mulheres: a ausência é informativa (MNAR). Descartar ou penalizar o nulo exclui o grupo.",
      thr: "≥ 98% em cada segmento e gap máx. de 2 p.p. entre mulheres e homens",
    },
    {
      ic: fa.FaBalanceScale, name: "Representatividade",
      campos: "genero × flag_inadimplente_90d (target)",
      mede: "Índice = % do grupo no dataset de treino ÷ % do grupo no funil de propostas; mais o volume de eventos por grupo.",
      vies: "Com mulheres sub-representadas, o modelo aprende o padrão da maioria e erra mais no grupo (viés de seleção e amostragem), como no caso Apple Card.",
      thr: "Índice ≥ 0,8 (regra dos 4/5), com ≥ 1.000 registros e ≥ 100 inadimplências por grupo",
    },
    {
      ic: fa.FaTags, name: "Consistência do rótulo",
      campos: "flag_inadimplente_90d vs dias_atraso_max e status_contrato",
      mede: "% de registros em que o rótulo segue a regra (atraso ≥ 90 dias ⇒ inadimplente = 1) e cobertura do rótulo por grupo.",
      vies: "Só aprovados têm desfecho: os recusados são os “aviões que não voltaram” (Wald). O rótulo herda decisões passadas (viés histórico).",
      thr: "≥ 99,5% consistente e diferença de cobertura de rótulo ≤ 5 p.p. entre grupos",
    },
  ];
  const cw = 3.95, cg = 0.225, cy = 1.85, ch = 4.75;
  for (let i = 0; i < 3; i++) {
    const m = metrics[i];
    const x = 0.5 + i * (cw + cg);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: cy, w: cw, h: ch, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: `card${i + 1}` });
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: cy + 0.22, w: 0.55, h: 0.55, fill: { color: C.accent1 }, line: { type: "none" } });
    s.addImage({ data: await icon(m.ic, "FFFFFF"), x: x + 0.38, y: cy + 0.35, w: 0.29, h: 0.29, altText: m.name });
    s.addText(m.name, { x: x + 0.95, y: cy + 0.22, w: cw - 1.1, h: 0.55, fontSize: 17, bold: true, color: C.text2, fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
    s.addText([
      { text: "Campo(s): ", options: { bold: true, color: C.text2 } },
      { text: m.campos, options: { italic: true, breakLine: true } },
      { text: "O que mede: ", options: { bold: true, color: C.text2 } },
      { text: m.mede, options: { breakLine: true } },
      { text: "Ligação com o viés: ", options: { bold: true, color: C.text2 } },
      { text: m.vies },
    ], { x: x + 0.25, y: cy + 0.95, w: cw - 0.5, h: 2.6, fontSize: 13, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.2, y: cy + 3.65, w: cw - 0.4, h: 0.9, rectRadius: 0.06, fill: { color: C.accent5 }, line: { color: C.accent2, width: 1 } });
    s.addText([
      { text: "THRESHOLD OPERACIONAL", options: { bold: true, fontSize: 9, color: C.accent3, charSpacing: 1, breakLine: true } },
      { text: m.thr, options: { bold: true, fontSize: 12, color: C.text1 } },
    ], { x: x + 0.35, y: cy + 3.7, w: cw - 0.7, h: 0.8, valign: "middle", margin: 0, isTextBox: true });
  }
  s.addText([
    { text: "Fronteira clara: ", options: { bold: true, color: C.text2 } },
    { text: "são métricas do DADO, medidas antes do treino. Métricas de fairness do MODELO (paridade demográfica, igualdade de oportunidade) ficam no monitoramento pós-treino." },
  ], { x: 0.5, y: 6.68, w: 12.3, h: 0.32, fontSize: 11, color: C.accent6, margin: 0, isTextBox: true });
  s.addNotes("Três métricas de DQ escolhidas porque cada uma ataca um dos sintomas do mini-case: completude (dados incompletos), representatividade (desbalanceamento) e consistência do rótulo (viés histórico no target). Todas são medidas por segmento demográfico, porque a média geral esconde o problema. Thresholds são premissas operacionais iniciais, a calibrar com o Data Owner. Conexões com as aulas: mecanismos de ausência (Aula 9), caso Equifax de erro de score (Aula 3), viés de seleção e Apple Card (Aulas 5 e 6).");

  // ---------------- Slide 2: Ações ----------------
  pres.addSection({ title: "Ações" });
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Ações" });
  s.addText("2 · AÇÕES DE ENGENHARIA DE DADOS", { placeholder: "kicker" });
  s.addText("Duas ações que corrigem a base, e o preço de cada uma", { placeholder: "title" });
  s.addText("Aplicadas no pipeline, sem arquivo pré-existente: regras de imputação e de amostragem sobre o esquema, testadas com amostras sintéticas.", { placeholder: "sub" });

  const actions = [
    {
      ic: fa.FaFillDrip, tag: "CAMADA SILVER · TRANSFORMAÇÃO", name: "A1 · Imputação estratégica com flag de ausência",
      how: [
        "Diagnosticar o mecanismo antes de imputar: MCAR (< 1% da base) pode ser excluído; MAR usa imputação multivariada (KNN ou MICE) com covariáveis não sensíveis, nunca com genero.",
        "MNAR (renda não comprovada, thin-file): não imputar às cegas. Criar renda_ausente_flag e a categoria “sem_historico”, com features alternativas (contas pagas, tempo de conta).",
        "Imputador ajustado só no split de treino e versionado como artefato do pipeline.",
      ],
      cost: [
        "Imputação univariada reduz a variância e enfraquece correlações; MICE é mais fiel, mas custa mais processamento. Mitigação: flag + teste KS antes/depois.",
        "Ajustar no dataset inteiro gera data leakage. Mitigação: fit apenas no treino.",
      ],
    },
    {
      ic: fa.FaBalanceScaleLeft, tag: "PRÉ-TREINO · FEATURE STORE", name: "A2 · Amostragem estratificada e reponderação",
      how: [
        "Split treino/validação/teste estratificado por genero × target, garantindo mulheres nos três conjuntos.",
        "Reweighing: peso w = P(grupo)·P(y) ÷ P(grupo, y), passado ao treino como sample_weight. Oversampling (SMOTE-NC) só no treino e só se o grupo tiver < 1.000 registros.",
        "Linhas sintéticas marcadas is_synthetic e proibidas nos conjuntos de teste.",
      ],
      cost: [
        "Oversampling repete padrões: risco de overfitting e distorção das distribuições conjuntas.",
        "Probabilidades ficam descalibradas: recalibrar a PD antes de usar em provisão. Guardrail: queda de AUC ≤ 1 p.p.",
      ],
    },
  ];
  const aw = 6.0, ay = 1.8, ah = 4.0;
  for (let i = 0; i < 2; i++) {
    const a = actions[i];
    const x = 0.5 + i * (aw + 0.3);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: ay, w: aw, h: ah, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: `acao${i + 1}` });
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: ay + 0.22, w: 0.6, h: 0.6, fill: { color: C.accent1 }, line: { type: "none" } });
    s.addImage({ data: await icon(a.ic, "FFFFFF"), x: x + 0.39, y: ay + 0.36, w: 0.32, h: 0.32, altText: a.name });
    s.addText([
      { text: a.tag, options: { fontSize: 9, bold: true, color: C.accent2, charSpacing: 1, breakLine: true } },
      { text: a.name, options: { fontSize: 16, bold: true, color: C.text2, fontFace: THEME.headFontFace } },
    ], { x: x + 1.0, y: ay + 0.18, w: aw - 1.2, h: 0.7, valign: "middle", margin: 0, isTextBox: true });
    s.addText("Como aplicar", { x: x + 0.25, y: ay + 1.0, w: 2.5, h: 0.25, fontSize: 11, bold: true, color: C.text2, margin: 0, isTextBox: true });
    s.addText(a.how.map((t, j) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: j < a.how.length - 1 } })),
      { x: x + 0.25, y: ay + 1.27, w: aw - 0.5, h: 1.45, fontSize: 11, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 3, isTextBox: true });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.2, y: ay + 2.78, w: aw - 0.4, h: 1.08, rectRadius: 0.06, fill: { color: C.accent5 }, line: { color: C.accent2, width: 1 } });
    s.addText([{ text: "O QUE SE PERDE (TRADE-OFF)", options: { bold: true, fontSize: 9, color: C.accent3, charSpacing: 1, breakLine: true } }]
      .concat(a.cost.map((t, j) => ({ text: t, options: { bullet: { indent: 14 }, fontSize: 11, color: C.text1, breakLine: j < a.cost.length - 1 } }))),
      { x: x + 0.35, y: ay + 2.82, w: aw - 0.7, h: 1.0, valign: "middle", margin: 0, paraSpaceAfter: 2, isTextBox: true });
  }
  // scenario strip
  const sy = 6.0;
  s.addText("CENÁRIO SIMULADO (ILUSTRATIVO)", { x: 0.5, y: sy, w: 2.2, h: 0.85, fontSize: 10, bold: true, color: C.text2, charSpacing: 1, valign: "middle", margin: 0, isTextBox: true });
  const stats = [
    ["30% vs 48%", "mulheres no treino vs no funil: índice 0,63 (< 0,8)"],
    ["11% vs 4%", "renda nula em mulheres vs homens: gap de 7 p.p."],
    ["Meta pós-ações", "índice efetivo ≥ 0,8, gap ≤ 2 p.p., AUC −1 p.p. no máx."],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 2.8 + i * 3.4;
    s.addText([
      { text: stats[i][0], options: { fontSize: 20, bold: true, color: i === 2 ? C.accent1 : C.accent3, fontFace: THEME.headFontFace, breakLine: true } },
      { text: stats[i][1], options: { fontSize: 10.5, color: C.accent6 } },
    ], { x, y: sy, w: 3.2, h: 0.85, valign: "middle", margin: 0, isTextBox: true });
  }
  s.addNotes("A1 ataca a incompletude sem excluir o grupo; A2 ataca o desbalanceamento sem coletar dados novos. Ambas agem no dado (raiz do viés), não na regra de negócio. Grupo afetado (mulheres) é premissa ilustrativa, inspirada no caso Apple Card discutido na Aula 6. Os números do cenário são simulados para demonstrar como os thresholds disparam; não vêm de dataset externo. Trade-off de negócio: aprovação mais equilibrada pode reduzir levemente a performance agregada, por isso o guardrail de AUC e a recalibração da PD.");

  // ---------------- Slide 3: Validação ----------------
  pres.addSection({ title: "Validação" });
  s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Validação" });
  s.addText("3 · VALIDAÇÃO AUTOMATIZADA", { placeholder: "kicker" });
  s.addText("Nenhum dado chega ao modelo sem passar por três gates", { placeholder: "title" });
  s.addText("Cobre os 5 pilares de observabilidade (frescor, volume, esquema, distribuição, linhagem). Regras em Git, testadas em CI com dataset sintético.", { placeholder: "sub" });

  const gates = [
    { ic: fa.FaDatabase, layer: "BRONZE · INGESTÃO", tool: "Great Expectations / Soda Core", freq: "A cada carga (D-1, diária)",
      checks: ["Esquema, tipos e id_proposta único", "Frescor (carga D-1 chegou) e volume", "Ranges: renda ≥ 0, score 0–1000"], fail: "Lote vai para quarentena" },
    { ic: fa.FaFilter, layer: "SILVER · TRANSFORMAÇÃO", tool: "dbt tests", freq: "Diária, após o build",
      checks: ["Completude por genero ≥ 98%, gap ≤ 2 p.p.", "Consistência do rótulo ≥ 99,5%", "Distribuição por grupo, não só a média"], fail: "Tabela não é publicada" },
    { ic: fa.FaLayerGroup, layer: "PRÉ-TREINO · FEATURE STORE", tool: "Pandera + GX Checkpoint no DAG", freq: "A cada retreino + semanal",
      checks: ["Representatividade ≥ 0,8 e N mínimo", "Drift PSI < 0,2 e skew treino × produção", "is_synthetic fora do teste"], fail: "Treino não executa" },
  ];
  const gw = 3.15, gy = 1.78, gh = 2.85, gap = 0.4;
  for (let i = 0; i < 3; i++) {
    const g = gates[i];
    const x = 0.5 + i * (gw + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: gy, w: gw, h: gh, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: `gate${i + 1}` });
    s.addShape(pres.shapes.OVAL, { x: x + 0.2, y: gy + 0.18, w: 0.5, h: 0.5, fill: { color: C.accent1 }, line: { type: "none" } });
    s.addImage({ data: await icon(g.ic, "FFFFFF"), x: x + 0.32, y: gy + 0.3, w: 0.26, h: 0.26, altText: g.layer });
    s.addText([
      { text: g.layer, options: { fontSize: 10, bold: true, color: C.text2, breakLine: true } },
      { text: g.tool + " · " + g.freq, options: { fontSize: 9.5, color: C.accent6 } },
    ], { x: x + 0.82, y: gy + 0.12, w: gw - 0.95, h: 0.62, valign: "middle", margin: 0, isTextBox: true });
    s.addText(g.checks.map((t, j) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: j < g.checks.length - 1 } })),
      { x: x + 0.2, y: gy + 0.85, w: gw - 0.35, h: 1.4, fontSize: 11, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 3, isTextBox: true });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.2, y: gy + 2.3, w: gw - 0.4, h: 0.4, rectRadius: 0.05, fill: { color: C.accent3 }, line: { type: "none" } });
    s.addText("Se falhar: " + g.fail, { x: x + 0.2, y: gy + 2.3, w: gw - 0.4, h: 0.4, fontSize: 10.5, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
    // arrow
    s.addShape(pres.shapes.RIGHT_ARROW, { x: x + gw + 0.07, y: gy + gh / 2 - 0.15, w: 0.28, h: 0.3, fill: { color: C.accent2 }, line: { type: "none" } });
  }
  // model box
  const mx = 0.5 + 3 * (gw + gap);
  const mw = 12.83 - mx;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: mx, y: gy, w: mw, h: gh, rectRadius: 0.08, fill: { color: C.accent1 }, line: { type: "none" }, objectName: "modelo" });
  s.addImage({ data: await icon(fa.FaRobot, "FFFFFF"), x: mx + mw / 2 - 0.25, y: gy + 0.3, w: 0.5, h: 0.5, altText: "Modelo" });
  s.addText([
    { text: "Modelo de crédito", options: { bold: true, fontSize: 12, breakLine: true } },
    { text: "Consome só o snapshot aprovado e versionado. Fairness do modelo é medida no pós-treino.", options: { fontSize: 10 } },
  ], { x: mx + 0.12, y: gy + 0.95, w: mw - 0.24, h: 1.8, color: C.background1, align: "center", valign: "top", margin: 0, isTextBox: true });

  // bottom: alerts + exception flow
  const by = 4.85, bh = 2.05;
  s.addText("Quem é alertado", { x: 0.5, y: by, w: 5.5, h: 0.3, fontSize: 13, bold: true, color: C.text2, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  const hdr = { bold: true, color: C.background1, fill: { color: C.accent4 }, fontSize: 10.5 };
  s.addTable([
    [{ text: "Severidade", options: hdr }, { text: "Gatilho", options: hdr }, { text: "Canal e responsável", options: hdr }],
    [{ text: "Atenção", options: { bold: true, color: C.accent2 } }, "A até 1 p.p. do threshold", "Teams/Slack #dq-credito → Data Steward de Crédito; ticket em 24h"],
    [{ text: "Crítico", options: { bold: true, color: C.accent3 } }, "Threshold estourado", "Pipeline bloqueado + PagerDuty → Eng. de Dados on-call e Data Owner"],
  ], { x: 0.5, y: by + 0.38, w: 6.0, colW: [1.05, 1.85, 3.1], fontSize: 10.5, color: C.text1, border: { type: "solid", pt: 0.5, color: "C9D9D6" }, valign: "middle", margin: 0.05, rowH: [0.3, 0.5, 0.5] });

  s.addText("Quem aprova exceção", { x: 6.95, y: by, w: 5.8, h: 0.3, fontSize: 13, bold: true, color: C.text2, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  const steps = [
    ["1", "Eng. de Dados abre o pedido com causa raiz e impacto por grupo"],
    ["2", "Data Owner (Head de Risco de Crédito) decide, com parecer de Risco de Modelo e Compliance (LGPD)"],
    ["3", "Exceção vale no máx. 30 dias; a causa raiz vira item no backlog de DataOps e atualiza a documentação"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = by + 0.4 + i * 0.52;
    s.addShape(pres.shapes.OVAL, { x: 6.95, y: y + 0.04, w: 0.36, h: 0.36, fill: { color: C.accent2 }, line: { type: "none" } });
    s.addText(steps[i][0], { x: 6.95, y: y + 0.04, w: 0.36, h: 0.36, fontSize: 11, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(steps[i][1], { x: 7.45, y, w: 5.38, h: 0.44, fontSize: 11, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  }
  s.addNotes("Validação contínua em três pontos do fluxo: ingestão (bronze), transformação (silver) e pré-treino (feature store). O último gate é bloqueante: o DAG de treino no orquestrador só segue se o checkpoint passar. Alertas têm dois níveis, com dono definido, e toda exceção tem aprovador, parecer e prazo de validade. Conexões: 5 pilares de observabilidade (Aula 15), skew treino x produção na feature store (Aula 14), backlog e causa raiz em DataOps (Aula 16), DAG e idempotência na orquestração (Aula 12).");

  const out = "/mnt/project-files/entrega/Plano_Data_Quality_Credito.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("ok", out);
})();
