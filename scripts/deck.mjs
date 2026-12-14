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
const {base,refinement} = JSON.parse(await fs.readFile("results/study.json","utf8"));
const f = v=>v.toFixed(4);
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
  txt(s,"FINA4150 PROJECT 4  /  "+chapter,72,43,1120,36,{size:20,color:green,bold:true});
  txt(s,title,72,104,1140,80,{size:49,bold:true});
  if(subtitle) txt(s,subtitle,73,192,1135,56,{size:25,color:green});
  txt(s,"SPX up-and-out call   •   Illustrative market inputs",72,654,1030,30,{size:17,color:green});
  txt(s,String(d.slides.items.length).padStart(2,"0"),1160,648,48,35,{size:18,color:green,bold:true});
  s.speakerNotes.text=voice+(source?"\n\nSources: "+source:"");
  script.push(voice);
  return s;
}
function item(s,label,content,y) {
  txt(s,label,74,y,240,52,{size:24,color:green,bold:true});
  txt(s,content,330,y,862,70,{size:26});
}
function table(slide, rows, widths) {
  const native=slide.tables.add({rows:rows.length,columns:rows[0].length,
    left:74,top:283,width:1132,height:235,columnWidths:widths,values:rows});
  for(let r=0;r<rows.length;r++){
    for(let c=0;c<rows[0].length;c++){
      const cell=native.getCell(r,c);
      cell.fill=r===0?dark:r%2?"#E3EEE5":"#EDF3EA";
      cell.text.style={typeface:"Arial",fontSize:23,color:r===0?"#FFFFFF":ink,bold:r===0};
    }
  }
}
const p4="https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223237_1?view=content&state=view";
const bgk="https://www.columbia.edu/~mnb2/broadie/Assets/bgk_mf.pdf";
const bbg="https://business.columbia.edu/sites/default/files-efs/pubfiles/4336/monte_carlo_methods_security_pricing.pdf";
const gs="https://pubsonline.informs.org/doi/10.1287/opre.49.6.923.10018";
const lv="https://emanuelderman.com/wp-content/uploads/2013/09/smile-lecture7.pdf";
const intro="Project four asks us to price a six-month up and out call on the S and P five hundred. We price each of the three assigned barrier schedules under constant and local volatility, and compare three Monte Carlo estimators. The brief leaves the trade date blank, so this rehearsal uses normalized spot and illustrative inputs.";
let s=d.slides.add();s.background.fill=dark;
txt(s,"FINA4150  /  PROJECT 4",72,55,1110,40,{size:22,color:mint,bold:true});
txt(s,"Pricing an SPX\nup-and-out call",72,150,1100,230,{size:92,color:"#FFFFFF",bold:true});
txt(s,"Three barrier schedules under two volatility models",76,448,1130,60,{size:34,color:mint});
txt(s,"First edition  •  Group review  •  Narrated rehearsal",76,632,1110,40,{size:22,color:"#D0E9DB"});
s.speakerNotes.text=intro+"\n\nSource: "+p4;script.push(intro);
s=frame("Contract","Three assigned observation schedules",
  "Six months  /  Strike 105% of initial SPX spot  /  Zero rebate",
  "The payoff is a European call if every active observation is below its barrier. Case one watches the last three months only, with a fixed one hundred and fifteen percent barrier. Case two watches daily for the full period, moving from one hundred and fifteen to one hundred and twenty-five percent at the midpoint. Case three moves linearly between those levels and watches weekly. At an active close, reaching the barrier knocks the option out.",
  p4);
table(s,[["Case","Observation dates","Barrier (% of initial spot)"],
  ["Case 1","Daily closes in months 4–6","115%"],["Case 2","Daily closes in months 1–6","115% first half; 125% second half"],
  ["Case 3","Weekly closes in months 1–6","Linear increase from 115% to 125%"]],[170,500,462]);
txt(s,"V1 uses 126 daily or 26 weekly close dates, including expiry.",75,555,1120,45,{size:23,color:green});
s=frame("Dynamics","Constant volatility and downside skew",
  "Normalized spot 100  /  r = 4%  /  q = 1%  /  initial σ = 20%",
  "Under the pricing measure the spot drift is the risk-free rate less dividend yield. In log spot, Itô's formula removes half the variance rate. With constant volatility the Gaussian transition is exact. The local model uses a bounded downside skew and freezes volatility within each of two log Euler substeps. The price depends on the state reached at every contractual observation. The local-volatility function is illustrative and would need a dated market surface to be calibrated.",
  lv);
item(s,"Risk-neutral dynamics","dS / S = (r − q) dt + σ(t,S) dW",276);
item(s,"Constant model","Exact Gaussian increments of log spot at the observation grid.",367);
item(s,"Local model","σ = 20% × clip[1 − 0.35 tanh(log(S/S₀)/0.20), 0.4, 1.8]",459);
s=frame("Estimators","Three estimates per model",
  "65,536 target payoff evaluations each; a separate 8,192-path pilot for the control.",
  "For plain Monte Carlo we average independent discounted payoffs. With antithetic variates we pair each Gaussian path with its negative and use the average of each pair as one observation. The control uses a continuously monitored constant-volatility companion. Brownian bridge survival and shared shocks produce a simulated value whose mean is known independently from the reflection formula. We fit a coefficient on a separate pilot and use the companion's deviation from its known mean to correct the target payoff.",
  bbg+" ; "+bgk+" ; "+gs);
item(s,"Plain","Average the discounted payoff X on independent paths.",276);
item(s,"Antithetic","Pair Z and −Z; calculate standard error from the pair averages.",367);
item(s,"Control","Average X + β(E[Y] − Y); use bridge survival for the GBM companion.",459);
const cell = stat=>f(stat.price)+"  ("+f(stat.se)+")";
const tableHeader = ["Case","Plain MC","Antithetic","Control","Quadrature"];
s=frame("Constant volatility","The simulation matches quadrature",
  "Prices with standard errors in parentheses. Units are index points per 100 initial spot.",
  "For the constant volatility targets, we also priced the same discrete schedules by backward Gaussian quadrature. The references for cases one, two and three are "+base.map(r=>f(r.constant_reference)).join(", ")+". Each is inside its control estimate's approximate ninety-five percent sampling interval. The reference integration uses only active observation dates and therefore skips the inactive period in case one.",
  bgk);
table(s,[tableHeader,...base.map(r=>["Case "+r.case,...["plain","antithetic","control"].map(k=>cell(r.models.constant[k])),f(r.constant_reference)])],[145,246,246,246,249]);
txt(s,"Each quadrature reference falls inside its control estimate’s 95% sampling interval.",75,555,1120,45,{size:23,color:green});
s=frame("Local volatility","Downside skew raised all three prices",
  "Same contract and initial volatility. Paired gap = local minus constant.",
  "In this illustrative local model, upside volatility falls as spot moves closer to the upper barrier. All three estimated local prices exceed their constant-volatility counterparts in this run. The paired differences use common shocks and have their own sampling errors. No single estimator has the smallest estimated standard error in every case. In case three under local volatility the antithetic estimate was slightly more precise than the control estimate.",
  lv+" ; "+bbg);
table(s,[["Case","Plain MC","Antithetic","Control","Paired gap"],...base.map(r=>["Case "+r.case,...["plain","antithetic","control"].map(k=>cell(r.models.local[k])),cell(r.paired_model_gap)])],[145,246,246,246,249]);
txt(s,"The local Case 3 antithetic SE is slightly lower than its control SE.",75,555,1120,45,{size:23,color:green});
const weekly=refinement.find(r=>r.case===3).gap_4_minus_2;
s=frame("Verification","Weekly monitoring needs finer Euler steps",
  "Paired 1, 2 and 4 substep experiment on 32,768 shared Brownian paths.",
  "For local volatility we recomputed each payoff with one, two and four substeps per grid interval. The barrier schedule did not change. In case three, switching from two to four substeps moved the estimate by "+f(weekly.price)+". The paired sampling interval excludes zero for this run. The weekly grid is coarser, and this signal merits another refinement check before treating the local estimate as stable.",
  lv);
table(s,[["Case","Two substeps","Four substeps","Paired 4 − 2","95% interval"],...refinement.map(r=>["Case "+r.case,
  f(r.values[1].price),f(r.values[2].price),f(r.gap_4_minus_2.price),"["+r.gap_4_minus_2.ci95.map(f).join(", ")+"]"])],[145,246,246,246,249]);
txt(s,"The base local-volatility results use two substeps. Time-stepping adds uncertainty.",75,555,1120,45,{size:23,color:green});
s=frame("Group review","What to verify before the final recording",
  "Confirm the trade date, model inputs and observation calendar.",
  "The three structures respond to both the timing and the level of their barriers. The estimates demonstrate how to compare methods on the assigned terms. To turn this rehearsal into the final submission, first fix the trade date and observation convention. Then replace model assumptions with dated inputs if available, confirm the weekly local-volatility refinement, and have a teammate independently rerun the code. Submit the PowerPoint, the group's recording, and the code.",
  p4);
item(s,"Contract","Check date, trading calendar and close conventions against the brief.",276);
item(s,"Market inputs","Obtain dated rates, dividend forwards and an SPX volatility surface.",367);
item(s,"Reproduce","Re-run the benchmarks and test a finer weekly local-volatility grid.",459);
await fs.writeFile(path.join(build,"narration.json"),JSON.stringify(script,null,2));
for (const [i, slide] of d.slides.items.entries()){
  const png=await d.export({slide,format:"png",scale:1});
  await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(build,"project4-candidate.pptx");
await (await PresentationFile.exportPptx(d)).save(candidate);
const nativeTableSlides=[2,5,6,7];
await finalizePresentation({
  workspaceDir:root,candidatePath:candidate,finalPath:path.join(root,"presentation","FINA4150-project4-v1.pptx"),
  explicitTotalSlideCount:8,requiredNativeTableOwnerSlides:nativeTableSlides,fontPolicy:{basis:"design",families:["Arial"]},
  pythonExecutable:process.env.FINA_RUNTIME_PYTHON,
  integrityValidatorPath:path.join(skill,"container_tools","inspect_presentation_package_integrity.py"),
  layoutValidatorPath:path.join(skill,"container_tools","inspect_presentation_layout_geometry.py"),
  layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit",
    ...nativeTableSlides.flatMap(slide=>["--require-native-table-slide",String(slide)])],
  verifyArtifactToolImport:true,receiptPath:path.join(build,"project4-deck-verification.json")
});
