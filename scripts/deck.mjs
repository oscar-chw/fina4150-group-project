import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const root = process.cwd();
const build = path.join(root, ".build");
const skill = process.env.FINA_SLIDES_SKILL;
const { finalizePresentation } = await import(pathToFileURL(
  path.join(skill, "container_tools", "artifact_tool_utils.mjs"),
).href);
const {base:b,two:t,grid} = JSON.parse(await fs.readFile("results/study.json","utf8"));
const f = v=>v.toFixed(4);
const ratio=(b.plain.se/b.cv.se).toFixed(1);
const worst=grid.reduce((a,c)=>Math.abs(a.matched-a.cv.price)>Math.abs(c.matched-c.cv.price)?a:c);
const d = Presentation.create({slideSize:{width:1280,height:720}});
const ink="#172D26", green="#25654F", paper="#F7F6EF", dark="#10352B", mint="#B7EAC8";
const script=[];
function txt(s,text,x,y,w,h,opts={}) {
  const box=s.shapes.add({name:opts.name??text.slice(0,48),geometry:"textbox",
    position:{left:x,top:y,width:w,height:h},
    fill:"none",line:{fill:"none",width:0}});
  box.text=text;
  box.text.style={typeface:"Arial",fontSize:opts.size??27,
    color:opts.color??ink,bold:opts.bold??false,wrap:"wrap",
    verticalAlignment:"middle",insets:{left:0,right:0,top:0,bottom:0}};
}
function frame(chapter,title,subtitle,voice,source="") {
  const s=d.slides.add(); s.background.fill=paper;
  txt(s,"FINA4150  /  "+chapter,72,43,1120,36,{size:20,color:green,bold:true});
  txt(s,title,72,104,1140,80,{size:55,bold:true});
  if(subtitle) txt(s,subtitle,73,192,1135,56,{size:25,color:green});
  txt(s,"Arithmetic Asian call   •   Synthetic scenarios",72,654,1030,30,{size:17,color:green});
  txt(s,String(d.slides.items.length).padStart(2,"0"),1160,648,48,35,{size:18,color:green,bold:true});
  s.speakerNotes.text=voice+(source?"\n\nSources: "+source:"");
  script.push(voice);
  return s;
}
function item(s,label,content,y) {
  txt(s,label,74,y,240,52,{size:24,color:green,bold:true});
  txt(s,content,320,y,874,61,{size:26});
}
const bs="https://www.journals.uchicago.edu/doi/abs/10.1086/260062";
const kv="https://www.sciencedirect.com/science/article/pii/0378426690900395";
const bbg="https://business.columbia.edu/sites/default/files-efs/pubfiles/4336/monte_carlo_methods_security_pricing.pdf";
const vec="https://www.risk.net/journal-of-computational-finance/2160453/a-new-pde-approach-for-pricing-arithmetic-average-asian-options";
const tw="https://doi.org/10.2307/2331213";
const cme="https://www.cmegroup.com/content/dam/cmegroup/rulebook/NYMEX/3/341.pdf";
const intro="How much should a call on the average of monthly prices cost? We price an arithmetic Asian option under a simple risk-neutral model. We compare three methods and ask whether a geometric control can make the simulation precise enough to see approximation error. This is a synthetic contract, and this video is a narrated rehearsal.";
let s=d.slides.add();s.background.fill=dark;
txt(s,"FINA4150  /  FIRST EDITION",72,55,1110,40,{size:22,color:mint,bold:true});
txt(s,"Pricing an arithmetic\nAsian call",72,150,1100,230,{size:92,color:"#FFFFFF",bold:true});
txt(s,"65,536 evaluation paths. One analytic control.",76,448,1070,60,{size:37,color:mint});
txt(s,"Group review  •  Synthetic contract  •  Narrated rehearsal",76,632,1100,40,{size:22,color:"#D0E9DB"});
s.speakerNotes.text=intro;script.push(intro);
s=frame("01 / Contract","Same final price, different payout",
  "European fixed strike · Average of 12 equally spaced spot fixings",
  "The contract pays the excess of the arithmetic average over the strike, or zero. Take two fixing paths with the same final price of one hundred and twenty. The first starts at eighty and pays zero. The second starts at one hundred and ten and pays fifteen. Our base contract has spot and strike of one hundred, twelve monthly fixings, one year to maturity, four percent rate, one percent dividend yield, and twenty-five percent volatility. A related, real example is the New York Mercantile Exchange average price option on crude oil futures. Its underlying and fixing conventions differ from ours.",cme+" ; "+kv);
item(s,"At maturity","Pay max(A − K, 0), where A is the mean of the fixings.",281);
item(s,"Two-fixing example","(80, 120) → payoff 0     •     (110, 120) → payoff 15",385);
item(s,"Why average?","A buyer exposed to an average purchase price can hedge that average.",489);
s=frame("02 / Pricing model","Simulate only the contractual dates",
  "Spot 100  /  Strike 100  /  1 year  /  r 4%  /  q 1%  /  σ 25%",
  "Under the pricing measure, the ex-dividend spot drift equals the risk-free rate minus the dividend yield. Itô's formula subtracts half the variance rate when we move into log spot. The resulting Gaussian increments are exact under this model. Accumulating them on the same path preserves Brownian covariance. We average the twelve simulated spot levels, apply the payoff, and discount from maturity.",bs+" ; "+bbg);
item(s,"Risk-neutral drift","dS / S = (r − q) dt + σ dW",281);
item(s,"Exact log increment","Δ log S = (r − q − ½σ²)Δt + σ√Δt Z",385);
item(s,"Discount to today","Price = exp(−rT) × expected arithmetic call payoff under Q",489);
s=frame("03 / Estimators","The geometric call anchors the price",
  "Same paths for the two payoffs; separate paths to estimate β.",
  "The arithmetic average is a sum of correlated lognormal prices, so we do not replace it with a lognormal variable in our Monte Carlo estimate. The geometric average is different: its logarithm is an average of jointly Gaussian log prices. We can therefore calculate its call price exactly. On each evaluation path we use the geometric payoff's deviation from the known mean to correct the arithmetic payoff. Fitting beta on separate pilot paths preserves the conditional expectation. Our third method fits a lognormal to the first two arithmetic moments; it is fast but can have approximation error.",kv+" ; "+bbg+" ; "+tw);
item(s,"Plain Monte Carlo","Average the discounted arithmetic payoffs X.",279);
item(s,"Geometric control","Average X + β(E[Y] − Y), where Y is the geometric payoff.",385);
item(s,"Two-moment fit","Match E[A] and E[A²] with a lognormal surrogate.",491);
s=frame("04 / Base result",ratio+"× smaller standard error",
  "Same 65,536 evaluation paths; geometric control has an additional 8,192-path pilot.",
  "The plain Monte Carlo estimate is "+f(b.plain.price)+". With the geometric control it is "+f(b.cv.price)+", with a standard error of "+f(b.cv.se)+". The approximate ninety-five percent interval runs from "+f(b.cv.ci95[0])+" to "+f(b.cv.ci95[1])+". The moment fit is "+f(b.matched)+", above this interval. The reduction compares estimated sampling errors for the same number of evaluation paths. It does not measure wall-clock speed or the accuracy of the market model.",bbg);
for(const [i,label,price,se] of [[0,"Plain Monte Carlo",b.plain.price,f(b.plain.se)],[1,"Geometric control",b.cv.price,f(b.cv.se)],[2,"Two-moment fit",b.matched,"—"]]){
  const x=72+i*390;
  txt(s,label,x,288,370,43,{size:25,color:green,bold:true});
  txt(s,f(price),x,349,370,105,{size:72,bold:true});
  txt(s,"Estimated SE  "+se,x,469,370,42,{size:25,color:green});
}
txt(s,"Control 95% interval: ["+b.cv.ci95.map(f).join(", ")+"] · Currency units per unit of underlying",74,559,1130,45,{size:25});
s=frame("05 / Verification","Independent checks pin down the result",
  "Two fixings at 45% volatility: integrate over the first fixing.",
  "The simplest check makes a single fixing at maturity. Both averages then become terminal spot, and the controlled estimate equals the analytic Black Scholes price. The zero-volatility case is deterministic. With two fixings, we condition on the first price. That leaves a scaled call on the second fixing with transformed strike twice the original strike minus the first fixing. Quadrature gives "+f(t.quadrature)+". The separate simulation gives "+f(t.cv.price)+", and its interval includes that value. For any fixing count, there are also lower and upper bounds from the arithmetic-geometric mean inequality and convexity.",bs+" ; "+bbg);
item(s,"One fixing","Analytic Black–Scholes check; arithmetic = geometric = terminal.",279);
item(s,"Two fixings","Quadrature "+f(t.quadrature)+" · Control "+f(t.cv.price)+" · 95% ["+t.cv.ci95.map(f).join(", ")+"]",385);
item(s,"Any fixing count","Geometric and Jensen bounds; deterministic check when σ = 0.",491);
s=frame("06 / Stress test","The approximation gap moves with terms",
 "60 scenarios across three strikes, five volatilities and four fixing counts.",
 "We changed strike, annual volatility, and the number of fixings. The largest gap between the moment fit and the simulation occurred at strike "+worst.contract.k+", volatility "+(100*worst.contract.sigma)+" percent, and "+worst.contract.n+" fixings. This is an observed gap against an estimated price, not a known exact error. A different fixing count is a different contract. The model also assumes constant volatility and no costs. A narrow simulation interval offers no protection against using the wrong path dynamics.",tw+" ; "+vec);
item(s,"Grid","Strike 85 / 100 / 115 · Volatility 10%–60% · 1 / 4 / 12 / 52 fixings",279);
item(s,"Largest gap",f(worst.matched-worst.cv.price)+" per unit: moment fit minus control estimate.",385);
item(s,"Model limits","Constant volatility and idealized terms; no calibration or hedge test.",491);
s=frame("07 / Conclusion","Use geometric control for the base case",
 "Use the moment fit for fast comparisons, and validate it where accuracy matters.",
 "Within the stated model, the geometric-control simulation gives the most precise estimate among the methods we tested. Its base price is "+f(b.cv.price)+" currency units per unit. The moment fit is a useful quick approximation, but we would not treat it as exact. Next, we should compare the twelve-fixing price with a separately implemented discrete-fixing solver, rerun the study independently, and record the group presentation. The research notes link the literature and the reproducible scenario data.",kv+" ; "+bbg+" ; "+vec);
item(s,"Result","Base model price: "+f(b.cv.price)+" currency units per unit.",279);
item(s,"Next benchmark","Cross-check twelve fixings against a discrete-observation PDE.",385);
item(s,"Further reading","Kemna–Vorst (1990) · Boyle et al. (1997) · Večeř (2001)",491);
await fs.writeFile(path.join(build,"narration.json"),JSON.stringify(script,null,2));
for (const [i, slide] of d.slides.items.entries()){
  const png=await d.export({slide,format:"png",scale:1});
  await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(build,"candidate.pptx");
await (await PresentationFile.exportPptx(d)).save(candidate);
await finalizePresentation({
  workspaceDir:root,candidatePath:candidate,finalPath:path.join(root,"deliverables","FINA4150-v1.pptx"),
  explicitTotalSlideCount:8,fontPolicy:{basis:"design",families:["Arial"]},
  pythonExecutable:process.env.FINA_RUNTIME_PYTHON,
  integrityValidatorPath:path.join(skill,"container_tools","inspect_presentation_package_integrity.py"),
  layoutValidatorPath:path.join(skill,"container_tools","inspect_presentation_layout_geometry.py"),
  layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit"],
  verifyArtifactToolImport:true,receiptPath:path.join(build,"deck-verification.json")
});
