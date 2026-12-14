import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const root = process.cwd(),
  build = path.join(root, ".build"),
  out = path.join(root, ".build", "market-deliverables");
const skill = process.env.FINA_SLIDES_SKILL;
const { makeSpeakerNotesParagraphs, finalizePresentation } = await import(
  pathToFileURL(path.join(skill, "container_tools/artifact_tool_utils.mjs"))
    .href
);
const {
  rows,
  contract: c,
  diagnostics: d,
  weekly: w,
  vanilla,
  date,
} = JSON.parse(await fs.readFile(path.join(build, "market.json"), "utf8"));
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const ink = "#102F28",
  green = "#156451",
  paper = "#F8F8F2",
  mint = "#A7E9C4";
const fmt = (x) => x.toFixed(2),
  pct = (x) => fmt(100 * x) + "%",
  stat = (v) => fmt(v.price) + " (" + fmt(v.se) + ")";
const gap = (r) => r.paired_model_gap,
  ci = (v) => "[" + v.ci95.map(fmt).join(", ") + "]";
const brief =
  "CUHK FINA4150A, Project 4, barrier option specifications, page 1";
const chains =
  "Team SPX option chains, Worksheet rows 3 onward, call and put bids and asks in C:D and J:K";
const study =
  "Project 4 simulation, market.py and pricing.py, full run, market.json";
const ssvi =
  "Gatheral and Jacquier, Arbitrage-free SVI volatility surfaces, https://arxiv.org/abs/1204.0646";
const notes = [],
  tables = [];
function text(
  s,
  name,
  t,
  x,
  y,
  width,
  height,
  size,
  color = ink,
  bold = false,
) {
  if (["Title", "Subtitle"].includes(name) && t.endsWith(".")) throw Error(t);
  const box = s.shapes.add({
    name,
    geometry: "textbox",
    position: { left: x, top: y, width, height },
    fill: "none",
    line: { fill: "none", width: 0 },
  });
  box.text = t;
  box.text.style = {
    typeface: "Arial",
    fontSize: size,
    color,
    bold,
    wrap: "wrap",
    verticalAlignment: "middle",
    insets: { left: 0, right: 0, top: 0, bottom: 0 },
  };
}
function speak(s, title, cues, sources) {
  s.speakerNotes.text = makeSpeakerNotesParagraphs({ cues, sources });
  notes.push([title, cues]);
}
function page(
  title,
  sub,
  cues,
  sources,
  source = "Project 4 calculations from the team’s SPX option chains",
) {
  const s = deck.slides.add();
  s.background.fill = paper;
  text(s, "Title", title, 70, 60, 1140, 70, 46, ink, true);
  text(s, "Subtitle", sub, 72, 143, 1135, 67, 26, green);
  text(s, "Source", source, 72, 652, 1136, 29, 14, green);
  speak(s, title, cues, sources);
  return s;
}
function table(s, values, widths) {
  tables.push(deck.slides.items.length);
  const t = s.tables.add({
    rows: values.length,
    columns: widths.length,
    left: 72,
    top: 245,
    width: 1136,
    height: 252,
    columnWidths: widths,
    values,
  });
  values.forEach((row, i) =>
    row.forEach((_, j) => {
      const cell = t.getCell(i, j);
      cell.fill = i === 0 ? ink : i % 2 ? "#DBEDE3" : "#EBF3EE";
      cell.text.style = {
        typeface: "Arial",
        fontSize: 24,
        bold: i === 0,
        color: i === 0 ? "#FFFFFF" : ink,
        alignment: j ? "right" : "left",
        verticalAlignment: "middle",
      };
    }),
  );
}
function point(s, t) {
  text(s, "Interpretation", t, 72, 536, 1132, 82, 26, green, true);
}
function lines(s, items) {
  items.forEach(([label, body], i) => {
    text(s, label, label, 72, 240 + 125 * i, 245, 91, 26, green, true);
    text(s, "Explanation " + i, body, 330, 240 + 125 * i, 872, 91, 26);
  });
}
let s = deck.slides.add();
s.background.fill = ink;
text(
  s,
  "Course",
  "FINA4150A    /    PROJECT 4",
  74,
  65,
  1100,
  38,
  22,
  mint,
  true,
);
text(
  s,
  "Title",
  "Pricing an SPX\nup-and-out call",
  70,
  166,
  1130,
  226,
  88,
  "#FFFFFF",
  true,
);
text(
  s,
  "Subtitle",
  "How the barrier schedule and volatility smile affect a six-month option",
  75,
  430,
  1130,
  96,
  32,
  mint,
);
text(
  s,
  "Date",
  "Option chain snapshot    " + date,
  76,
  614,
  1100,
  50,
  22,
  "#DBEDE3",
);
speak(
  s,
  "SPX up-and-out call",
  [
    "An ordinary call benefits from a rising index. This call can lose its entire payoff when the index rises too far. How much does the monitoring rule matter?",
  ],
  [brief, chains],
);
s = page(
  "Three ways to knock out the same call",
  "A touch at a monitored close cancels the call. Strike 105% of spot, zero rebate",
  [
    "For a surviving path we discount the positive part of the final index minus " +
      fmt(c.strike) +
      ". All levels here refer to initial spot.",
    "We assume equal time intervals and include expiry. The first weekly check is at 115% plus one twenty-sixth of the ten percentage point rise.",
  ],
  [brief, "pricing.py, grid and payoffs"],
  "CUHK FINA4150A Project 4 and the team’s observation conventions",
);
table(
  s,
  [
    ["Case", "Monitoring dates", "Barrier (% of initial spot)"],
    ["1   Late start", "Daily closes 64 to 126", "115%"],
    ["2   Step up", "Daily closes 1 to 63, then 64 to 126", "115%, then 125%"],
    ["3   Linear rise", "Weekly closes 1 to 26", "115% + 10% × week / 26"],
  ],
  [230, 488, 418],
);
point(
  s,
  "A path that reaches 116% in month two can survive Case 1 but knocks out in Case 2.",
);
s = page(
  "The implied six-month forward is " + fmt(d.forward),
  "The expiry dates and days remaining in all 11 files imply a common valuation date of " +
    date,
  [
    "The brief leaves the trade date open. We infer the snapshot from the files and use a half-year maturity.",
    "The six-week chain has no usable common strikes. The eight-week chain needs a strike join. We reject crossed quotes and zero bids.",
  ],
  [chains, "market.py, read, parity and fit"],
);
lines(s, [
  [
    "Spot proxy",
    fmt(c.spot) +
      " index points from the median of strike plus call minus put across five near-parity same-day pairs.",
  ],
  [
    "Forward and rates",
    "We fit call minus put against strike, then interpolate log forwards and discounts between 176 and 196 days.",
  ],
  [
    "Six-month inputs",
    "The discount factor is " +
      d.discount.toFixed(5) +
      ". Continuous annual rates are " +
      pct(c.rate) +
      " for interest and " +
      pct(c.dividend) +
      " for dividends.",
  ],
]);
s = page(
  "The smile fits best near six months",
  "The flat benchmark uses " +
    pct(c.vol) +
    " volatility. The local model converts the fitted implied smile into a diffusion using Dupire’s formula",
  [
    "We fit the SSVI volatility model to " +
      d.training +
      " alternating strikes between 85% and 120% of forward at the two bracketing terms. We invert out-of-the-money midpoints and reserve the other strikes for validation.",
    "The smile uses rho " +
      c.rho.toFixed(3) +
      " and phi " +
      c.phi.toFixed(3) +
      ". Its shape stays fixed across maturities. Parity uses both halves, so the holdout tests only smile fitting.",
  ],
  [chains, ssvi, "market.py, Smile.sigma and fit"],
);
table(
  s,
  [
    ["Expiry", "Validation quotes", "Implied volatility RMSE (pp)"],
    ...[176, 196, 21].map((t) => [
      t + " days",
      String(d.errors[t].n),
      fmt(d.errors[t].rmse_pp),
    ]),
  ],
  [280, 365, 491],
);
point(
  s,
  "The three-week error matters because Cases 2 and 3 can knock out early.",
);
s = page(
  "How the three estimators use the paths",
  "Each method uses 65,536 payoffs. The control adds 8,192 pilot paths",
  [
    "Log Euler uses two substeps each day and eight each week. We check the target barrier only at the specified close.",
    "The control uses a flat-volatility continuous barrier at 115% for Case 1 and 120% otherwise. A Brownian bridge supplies survival weights. Reflection gives the mean. We estimate beta on separate paths.",
  ],
  [study, "Glasserman and Staum, https://doi.org/10.1287/opre.49.6.923.10018"],
  "Project 4 Monte Carlo design and variance reduction methods",
);
lines(s, [
  [
    "Plain Monte Carlo",
    "Average discounted payoffs. A knocked-out path contributes zero.",
  ],
  [
    "Antithetic pairs",
    "Pair each shock with its negative. Estimate uncertainty from 32,768 independent pair averages.",
  ],
  [
    "Control variate",
    "Use X + β(E[Y] − Y). A related continuous barrier call Y offsets part of the sampling error in the target payoff X.",
  ],
]);
const methods = ["plain", "antithetic", "control"];
for (const model of ["constant", "local"]) {
  const flat = model === "constant";
  s = page(
    flat
      ? "Constant volatility agrees with quadrature"
      : "Local volatility raises all three estimates",
    "SPX points (standard errors). " +
      (flat
        ? "Quadrature uses the same dates"
        : "The gap uses paired control estimates"),
    flat
      ? [
          "Backward integration uses 256 Gaussian quadrature nodes per observation. All three references lie inside the control estimates’ approximate 95% intervals.",
          "The control cuts Case 1 sampling error by " +
            fmt(
              100 *
                (1 -
                  rows[0].models.constant.control.se /
                    rows[0].models.constant.plain.se),
            ) +
            "%. Its companion has the same barrier level, although it monitors continuously from inception.",
        ]
      : [
          "Lower upside volatility can keep more profitable paths below the barrier. The sign and size depend on the assumed smile dynamics.",
          "Antithetic pairs give the lowest measured local standard error in Cases 2 and 3. The control works best in Case 1. The paired gaps use controls consistently across models.",
        ],
    [study, flat ? "pricing.py, discrete_reference" : "market.py, Smile.sigma"],
  );
  table(
    s,
    [
      [
        "Case",
        "Plain MC",
        "Antithetic",
        "Control",
        flat ? "Quadrature" : "Paired gap",
      ],
      ...rows.map((r) => [
        String(r.case),
        ...methods.map((k) => stat(r.models[model][k])),
        flat ? fmt(r.reference) : stat(gap(r)),
      ]),
    ],
    [112, 256, 256, 256, 256],
  );
  point(
    s,
    flat
      ? "The control has the lowest standard error in all three constant-volatility cases."
      : "Antithetic pairs give the smallest local-volatility standard errors in Cases 2 and 3.",
  );
}
s = page(
  "How sensitive are the local prices?",
  "Vanilla calls test the diffusion against the fitted smile. A separate experiment doubles the weekly simulation steps",
  [
    "The independent vanilla run has 252 time steps and no knockout. Agreement checks implementation against the fitted surface, not the quality of short-term market prices.",
    "For Case 3 we aggregate the same Brownian increments on 4, 8 and 16 substeps without changing the 26 observations. The interval includes zero. Smaller effects remain possible.",
  ],
  [study, "market.py, vanilla and pricing.py, local_refinement"],
);
table(
  s,
  [
    ["Strike / spot", "Smile price", "Simulation (SE)", "Error in SE units"],
    ...vanilla.map((v) => [
      pct(v.strike / c.spot),
      fmt(v.model),
      stat(v),
      fmt((v.price - v.model) / v.se),
    ]),
  ],
  [240, 256, 325, 315],
);
point(
  s,
  "Moving from 8 to 16 steps per week changes Case 3 by " +
    fmt(w.gap_16_minus_8.price) +
    " points. The paired 95% interval is " +
    ci(w.gap_16_minus_8) +
    ".",
);
s = page(
  "The weekly schedule has the highest value",
  "Paired intervals measure Monte Carlo uncertainty in the model difference. They exclude uncertainty about the fitted smile",
  [
    "Case 1 has the tightest late barrier and the lowest value. In Case 3 the rising barrier and weekly checks change together, so we cannot attribute the difference solely to frequency.",
    "The model difference exceeds the sampling noise in every case. A better short-term smile and exact trading dates would be the next refinements.",
    "AI assisted with programming, numerical checks and presentation drafting.",
  ],
  [study, brief],
);
table(
  s,
  [
    [
      "Case",
      "Flat control",
      "Local control",
      "Local minus flat (95% interval)",
    ],
    ...rows.map((r) => [
      String(r.case),
      fmt(r.models.constant.control.price),
      fmt(r.models.local.control.price),
      fmt(gap(r).price) + "  " + ci(gap(r)),
    ]),
  ],
  [130, 235, 235, 536],
);
point(
  s,
  "Both models rank the cases in the same order. Switching to local volatility adds about 51 to 55 points to the estimates.",
);
await fs.mkdir(out, { recursive: true });
await fs.writeFile(
  path.join(out, "Video-outline.md"),
  "# Project 4 recording outline\n\nSuggested handoffs for a five-minute recording. Each speaker can adapt the cues.\n\n" +
    notes
      .map(
        ([title, cues], i) =>
          "## " +
          [
            "0:00",
            "0:20",
            "0:55",
            "1:30",
            "2:05",
            "2:45",
            "3:15",
            "3:45",
            "4:25",
          ][i] +
          "   Speaker " +
          [1, 1, 2, 2, 3, 3, 4, 4, 4][i] +
          "   " +
          title +
          "\n\n" +
          cues.join("\n\n"),
      )
      .join("\n\n") +
    "\n",
);
for (const [i, slide] of deck.slides.items.entries()) {
  const img = await deck.export({ slide, format: "png", scale: 0.65 });
  await fs.writeFile(
    path.join(build, "market-" + (i + 1) + ".png"),
    new Uint8Array(await img.arrayBuffer()),
  );
}
const candidate = path.join(build, "market-candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidate);
await finalizePresentation({
  workspaceDir: root,
  candidatePath: candidate,
  finalPath: path.join(out, "Project4.pptx"),
  explicitTotalSlideCount: 9,
  requiredNativeTableOwnerSlides: tables,
  fontPolicy: { basis: "design", families: ["Arial"] },
  pythonExecutable: process.env.FINA_RUNTIME_PYTHON,
  integrityValidatorPath: path.join(
    skill,
    "container_tools",
    "inspect_presentation_package_integrity.py",
  ),
  layoutValidatorPath: path.join(
    skill,
    "container_tools",
    "inspect_presentation_layout_geometry.py",
  ),
  layoutArgs: [
    "--expected-slide-size-emu",
    "12192000,6858000",
    ...tables.flatMap((i) => ["--require-native-table-slide", String(i)]),
  ],
  verifyArtifactToolImport: true,
  receiptPath: path.join(build, "market-verification.json"),
});
