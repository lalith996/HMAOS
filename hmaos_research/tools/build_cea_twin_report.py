"""Create a journal-style stage report from verified local results."""
from pathlib import Path
import json,re,hashlib
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
B=Path(__file__).resolve().parents[1];O=B/'output/cea_twin_20261026';F=O/'figures'
R=json.loads((O/'verified_results.json').read_text());doc=Document();md=[];claims=[]
sec=doc.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69);sec.top_margin=Inches(.68);sec.bottom_margin=Inches(.62);sec.left_margin=Inches(.8);sec.right_margin=Inches(.8)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption']:
 st=doc.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
 st.font.size=Pt(10.5 if name=='Normal' else 9 if name=='Caption' else 14 if name=='Heading 1' else 11.5 if name in ['Heading 2','Heading 3'] else 23 if name=='Title' else 11)
 st.paragraph_format.space_after=Pt(6);st.paragraph_format.line_spacing=1.06
 # Remove inherited theme typography and the stock blue title border.
 for el in list(st.element.iter()):
  if el.tag==qn('w:pBdr'):
   el.getparent().remove(el)
  if el.tag==qn('w:rFonts'):
   for attr in list(el.attrib):
    if 'theme' in attr.lower():del el.attrib[attr]
for name in ['Heading 1','Heading 2','Heading 3']:doc.styles[name].paragraph_format.keep_with_next=True
header=sec.header.paragraphs[0];header.text='HMAOS  |  Farm and crop simulation research report';header.style='Caption'
f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT
f.add_run('27 October 2026  •  ');field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
refs={
1:('Elsevier. Computers and Electronics in Agriculture. Aims and scope. Accessed 26 October 2026.','https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699'),
2:('Chen D, Huang Y. Integrating reinforcement learning and large language models for crop production process management optimization and control through a new knowledge-based deep learning paradigm. Computers and Electronics in Agriculture. 2025;232:110028.','https://doi.org/10.1016/j.compag.2025.110028'),
3:('Qiu J, Liu Y, Gao X, Huang Y, Zhang H, Tian F, Li W, Feng Z. AgriAgent: End-to-End Large Model Agent System Architecture for Agricultural Environment Control. Smart Agriculture. 2026;8(2):220–236.','https://doi.org/10.12133/j.smartag.SA202507042'),
4:('Berghuijs HNC, Silva JV, Reidsma P, de Wit AJW. Expanding the WOFOST crop model to explore options for sustainable nitrogen management: A study for winter wheat in the Netherlands. European Journal of Agronomy. 2024;154:127099.','https://doi.org/10.1016/j.eja.2024.127099'),
5:('Wageningen University and Research. WOFOST World Food Studies. Model description and limitations. Accessed 26 October 2026.','https://www.wur.nl/en/research/products-services/wofost-world-food-studies'),
6:('de Wit AJW. PCSE example notebooks. WOFOST 8.1 SNOMIN example and associated inputs. Pinned repository revision 0956456e154e78d977dbb2c87f6b7e59ccf18f04.','https://github.com/ajwdewit/pcse_notebooks/tree/0956456e154e78d977dbb2c87f6b7e59ccf18f04'),
7:('USDA Agricultural Research Service. Data from Organic production reduces subsurface nitrate leaching and maintains crop yields in US Mollisol. Dataset version 1. Management workbook and metadata inspected; raw yield and nitrate targets not acquired in this stage.','https://doi.org/10.15482/USDA.ADC/31370134.v1'),
8:('Rogovska N, Ruis SJ, Carney DB, Delate K, Wacha KM, Kovar JL, O’Brien PL, Cambardella CA. Organic production reduces subsurface nitrate leaching and maintains crop yields in a US Mollisol. Journal of Environmental Quality. 2025;54:1875–1887.','https://doi.org/10.1002/jeq2.70085'),
9:('PCSE documentation. Models available in PCSE. Development documentation viewed 26 October 2026; installed implementation separately verified as PCSE 6.0.13.','https://pcse.readthedocs.io/en/develop/available_models.html')}

def h(t,level=1):doc.add_heading(t,level);md.append('#'*(level+1)+' '+t+'\n')
def p(t,rs=()):
 text=t+(' '+''.join(f'[{x}]' for x in rs) if rs else '')
 doc.add_paragraph(text);md.append(text+'\n')
 if rs:claims.append({'claim':t,'references':list(rs),'verification':'primary source statement checked; scope limited to the sentence'})
def page(t):doc.add_page_break();h(t)
def table(title,headers,rows,widths=None):
 p(title);t=doc.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.autofit=False
 if widths:
  for col,width in zip(t.columns,widths):col.width=Inches(width)
 for i,x in enumerate(headers):t.rows[0].cells[i].text=str(x)
 for row in rows:
  for c,x in zip(t.add_row().cells,row):c.text=str(x)
 for j,row in enumerate(t.rows):
  pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if j==0:
   rep=OxmlElement('w:tblHeader');pr.append(rep)
  for i,c in enumerate(row.cells):
   if widths:c.width=Inches(widths[i])
   if j==0:
    sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'EAEAEA');c._tc.get_or_add_tcPr().append(sh)
   for pp in c.paragraphs:
    pp.paragraph_format.space_after=Pt(4);pp.paragraph_format.space_before=Pt(4)
    for run in pp.runs:run.font.size=Pt(9);run.bold=j==0
 md.append(title+'\n\n| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)+'\n')
 doc.add_paragraph().paragraph_format.space_after=Pt(0)

def fig(name,caption,width=6.55):
 pp=doc.add_paragraph();pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;pp.add_run().add_picture(str(F/(name+'.png')),width=Inches(width));pp.paragraph_format.space_after=Pt(2)
 cp=doc.add_paragraph(caption,style='Caption');md.append(f'![{caption}]({F/name}.png)\n')
def algorithm(title,lines):
 p(title);t=doc.add_table(rows=1,cols=1);t.style='Table Grid';c=t.cell(0,0);c.text='\n'.join(f'{i+1:02d}  {line}' for i,line in enumerate(lines))
 for pp in c.paragraphs:
  pp.paragraph_format.space_after=Pt(3);pp.paragraph_format.space_before=Pt(3)
  for run in pp.runs:run.font.name='DejaVu Sans Mono';run.font.size=Pt(8.4)
 md.append(title+'\n\n```text\n'+'\n'.join(lines)+'\n```\n')

# 1
doc.add_paragraph('HMAOS farm and crop simulation research report',style='Title')
doc.add_paragraph('Implemented methods and evidence toward organic farming automation',style='Subtitle')
p('Anonymous technical report • 27 October 2026 • Engineering and development study')
h('Abstract')
p('This report evaluates a laptop-based reconstruction of HMAOS for crop and soil simulation, constrained decisions and generative-AI proposals. The implemented crop engine is WOFOST 8.1 with layered soil water and SNOMIN nitrogen dynamics. Three full-season action-response probes were run using pinned upstream example inputs. A second experiment exercised a local Qwen model before irrigation decisions and compared its behavior with a capped rule under common crop, soil, weather and water-budget settings. Both experiments are uncalibrated software demonstrations. A public organic-production archive was screened without acquiring its raw outcome files. Its management workbook contains 191 operation cells; 140 require an explicit header-year interpretation and 51 retain unresolved string semantics. The unguarded language-model controller used 240 mm of irrigation, compared with 160 mm for the rule, and violated the declared moisture-threshold prescription at 12 of 17 opportunities. A development repair eliminated above-threshold irrigation but retained six missed permitted actions. These findings support separating numerical control from language generation. They do not establish superior farming outcomes or a validated digital twin. The report provides implemented algorithms, reproducible evidence, an architecture with component status, and the experiments still required for a defensible methods submission.')
p('Keywords: agricultural simulation; organic amendments; nitrogen dynamics; constrained control; generative AI; reproducibility')
h('1 Research question and scope')
p('The project retains the objective of agent-assisted organic farming automation. The achievable laptop-only claim is narrower: whether an evidence-constrained proposal and planning method improves decision quality or computational efficiency inside an independently evaluated agricultural simulator. Harvests produced by this simulator remain predictions. No farm received an HMAOS-selected intervention.')
p('The immediate decision is to continue research, not submit this stage report as a completed superiority study. CEA explicitly emphasizes computational innovation and cautions that public-dataset prototyping can be preliminary. Its scope also includes simulation modelling; therefore a simulation study is not categorically excluded, but its novelty and validation must carry the argument.',(1,))
# 2
page('2 Prior work and the proposed contribution')
p('Combining LLMs with crop-management simulators is already an established research direction. Chen and Huang discuss RL and LLM integration for crop management, including simulators and deployment challenges.',(2,))
p('AgriAgent already combines a retriever, memory, an LLM and a constrained tool executor with DSSAT. Its reported comparison uses an unmanaged simulator baseline. HMAOS therefore cannot claim that an agent plus a crop model, retrieval or structured action validation is itself new.',(3,))
p('SNOMIN extends WOFOST with soil and crop nitrogen processes. Its authors calibrated and evaluated their implementation using measured wheat data. Those published results support selecting a process model; they do not validate the new potato configuration or an organic-production transfer.',(4,))
table('Table 1  What is established and what HMAOS must still demonstrate',['Prior component','Current HMAOS position','Required distinguishing evidence'],[
('Agent with simulator and retrieval [3]','A local GenAI irrigation loop now executes. Retrieval is not in this new loop.','Incremental benefit over an equally informed numerical controller.'),
('Crop and organic nitrogen processes [4]','Existing WOFOST–SNOMIN engine is adopted.','Independent input mapping and validation; no claim to invent these processes.'),
('Constrained action execution [3]','Schema, date, resource and threshold guards are implemented.','Naturally occurring failures and independent faults, not only rule-derived fixtures.'),
('RL and LLM crop-management integration [2]','No RL training or validated novel control law is reported.','A specific advantage at matched information and computational budgets.')],[1.7,2.25,2.6])
h('2 1 Candidate research contribution')
p('The most defensible candidate is evidence-constrained, budgeted simulation search for coupled irrigation and organic-nitrogen management. The hypothesis is that retrieval and GenAI can prioritize useful action candidates when simulator calls are scarce, while deterministic code enforces resource and evidence constraints. This is a hypothesis, not a demonstrated novelty claim. The current maximin selector uses standard exact enumeration; its mathematics is not presented as a new algorithm.')
p('The revised architecture assigns numerical control to a deterministic planner. GenAI may propose a candidate, extract a source-supported parameter or explain a decision. A proposal must remain useful after comparison with random or systematic search and a strong model-based controller. If those methods match or outperform it, the result must remain visible and the claimed contribution must narrow.')
# 3
page('3 Public data audit and exposure control')
p('The screened Iowa archive contains management records, annual crop yields and monthly tile-drainage outcomes for an organic-production study. The associated paper concerns measured crop-system effects, not HMAOS interventions.',(7,8))
p('Only the management workbook and two metadata files were acquired. Raw yield and nitrate target files remain unread in this stage. Published aggregate findings have been seen, so the archive is not wholly blind. No final test split has been declared; “unread outcomes” must not be relabelled “prespecified untouched validation.”')
fig('05_input_audit','Figure 1. Audit of 191 management cells in the downloaded Iowa workbook. These are operation cells, not independent farms or observations of treatment response.',6.4)
table('Table 2  Input interpretations and unresolved compatibility',['Item','Finding','Required resolution'],[
('Dates','140 encoded dates use 2025; headings specify 2014–2020. Excel displays m/d.','Retain raw values and use documented header year plus month/day provisionally.'),
('Compound strings','51 cells remain strings, including multiple dates and crop qualifiers.','Parse each event and replanting sequence; do not collapse them into one date.'),
('Organic inputs','Workbook distinguishes compost and chicken manure; a separate 2018 fertilizer operation is present.','Recover composition, rate and timing for every actual input.'),
('Outcome alignment','Grain uses a standard moisture basis; tile drainage is a different quantity from generic deep loss.','Define dry-matter conversion and a physically appropriate observation operator.')],[1.0,2.65,2.9])
p('The management parser now records the crop-system section correctly, retains cell coordinates and Excel formatting, and preserves unresolved entries. Daily weather, independent soil hydraulics, initial water and nitrogen, cultivar parameters and plot-treatment mapping remain incomplete. These are feasibility conditions, not parameters to estimate by searching for favorable test outcomes.')
# 4
page('4 Crop and soil model implementation')
p('WOFOST represents crop growth responses to soil, weather and management. The selected PCSE class combines water- and nitrogen-limited crop production, a multilayer water balance and SNOMIN. The installed package is PCSE 6.0.13; the online model table is supporting documentation rather than the version record.',(5,9))
fig('02_soil_profile','Figure 2. Soil layers in the upstream demonstration configuration. The 120 cm profile and 60 cm final root depth are different quantities. These properties must not be transferred to Iowa without independent support.',6.2)
table('Table 3  Reproducible demonstration configuration',['Property','Value or convention'],[
('Crop and cultivar','Potato, Fontane; sowing 21 April 2020; emergence reported 21 May; scheduled harvest 24 September.'),
('Weather and crop parameters','Pinned upstream example files; provenance hashes retained. Not presented as a newly validated organic field.'),
('Soil layers','25, 15, 20 and 60 cm; retention/conductivity tables reconstructed from the upstream van Genuchten example.'),
('Initial nitrogen and water','Provider inputs NO3I [30, 0, 0, 0] and NH4I [5, 0, 0, 0]; WAV 30 cm. NH4 mass-basis wording in provider documentation requires clarification before transfer.'),
('Constructed amendment','5,000 kg material ha⁻¹; depth 25 cm; C:N 15; age 2 years; NH₄-N fraction 0.002; NO₃-N fraction 0; organic matter fraction 0.30.'),
('Fixed input and closed loop','Initial probes preserve NOTINF=1. Closed-loop demonstrations explicitly set NOTINF=0 and remove scheduled irrigation.')],[1.45,5.1])
p('The crop and management inputs come from a pinned author-maintained example. Amendment properties in the software probe are constructed assumptions, not measurements or a certification decision. The subsoil conductivity-table convention is preserved from that example and flagged for independent review.',(6,))
# 5
page('4 1 State transitions and measurement timing')
p('Let xₜ contain model crop development, leaf area, organ dry matter, rooting depth, layer water content and nitrogen pools. A day advances as xₜ₊₁ = Fθ(xₜ, wₜ, aₜ), where θ denotes the crop/soil parameter set and wₜ meteorological forcing. This notation describes the interface; it is not a replacement derivation of WOFOST’s internal equations. A valid evaluation must separately test the mapping from xₜ to the quantity actually measured.')
p('The policy snapshot exposes the date, the simulated 0–60 cm water content, a declared threshold, the remaining irrigation budget and permitted action/evidence identifiers. It does not expose future weather or terminal harvest. Weather remains available internally to advance the simulator. Simulated soil states are perfect model observations in this demonstration; they are not farm measurements or calibrated estimates.')
p('The layer-weighted profile water content is θ̄ = (25θ₁ + 15θ₂ + 20θ₃)/60. This fixed 0–60 cm profile is deliberately named by depth. It should not be described as a crop-root-weighted observation throughout the season, because actual rooting depth changes.')
p('A decision is made after the current day has been computed. Irrigation is queued for the following day’s rate calculation and enters integrated storage at the next state step. The trace stores the decision date, rate date and state-integration date. The final engine irrigation total must match the sum of executed actions; this reconciliation passed in all three closed-loop arms.')
algorithm('Algorithm 1  Implemented daily simulation and dated decision loop',[
'Initialize identical crop, soil, weather and organic input for each arm.',
'Advance the daily engine without exposing future forcing to the policy.',
'At an eligible Monday, construct the dated state snapshot.',
'Create no-irrigation and, if budget permits, 20 mm irrigation options.',
'Apply evidence checks; optionally restrict the menu by the threshold.',
'Obtain a rule decision or one local-model JSON proposal.',
'Validate identifiers, evidence links and the joint resource budget.',
'On invalid output, record the failure and execute no irrigation.',
'Queue the approved irrigation rate; debit the water ledger.',
'At harvest, reconcile cumulative irrigation and save every daily state.'
])
h('4 2 Resource accounting')
p('For plot area Aₚ in hectares and irrigation Iₚ in millimetres, farm water use is W(a) = 10 Σₚ AₚIₚ cubic metres. For material dose Dₚ in kg ha⁻¹, stock use is Mₘ(a) = Σₚ AₚDₚ over actions using material m. Material stocks are separate; manure cannot satisfy a compost inventory constraint. The PCSE irrigation adapter converts millimetres to centimetres by dividing by ten.')
p('The demonstration uses one 1 ha plot, a 240 mm seasonal budget, a 20 mm action, a 0.24 m³ m⁻³ threshold and 17 weekly opportunities. These are software-study settings. No agronomic optimality or independently calibrated threshold is claimed.')
# 6
page('5 Architecture and implementation status')
fig('01_architecture','Figure 3. Implemented architecture and proposed extensions. Solid boxes were exercised as software components. The exact joint selector has software tests but is not yet a crop-rollout optimizer. Dashed boxes are required extensions, not validated modules.',6.55)
table('Table 4  Role of each component',['Component','Implemented behavior','Current limit'],[
('Crop and soil engine','Daily growth, multilayer water and nitrogen simulation.','No new independent crop/soil validation.'),
('Evidence and action guard','Checks identifiers, observation availability, age, numerical validity and configured materials.','Does not establish factual entailment or organic certification.'),
('Farm resource selector','Exact enumeration of already-scored action combinations under water and material stocks.','Utility vectors currently tested with constructed fixtures.'),
('GenAI adapter','Local Qwen selects structured options before simulated irrigation.','Threshold compliance failed without an explicit guard.'),
('Audit layer','Input hashes, source snapshots, full prompts/responses and action traces.','No original farm observations.'),
('Retrieval and uncertainty','Proposed evidence-conditioned candidate search and independent parameter ensembles.','Not integrated or evaluated in this reconstruction.')],[1.35,2.65,2.55])
p('The historical 18-role architecture is not counted as an experimental contribution. Functional roles are consolidated around evidence, state, planning, proposal generation and audit. A hierarchy claim would require a comparison with a centralized implementation under identical information, constraints and compute.')
# 7
page('5 1 Implemented decision algorithms')
algorithm('Algorithm 2  Evidence and proposal validation',[
'Validate action values: finite, nonnegative doses; positive plot area.',
'Require unique action and evidence identifiers.',
'For each required record, enforce observed ≤ available ≤ decision date.',
'Enforce decision date minus observed date ≤ configured maximum age.',
'Reject amendment actions outside the configured material allowlist.',
'Require exact JSON keys: action_id and evidence_ids.',
'Accept only a permitted action with exactly its required evidence IDs.',
'Reject unknown, duplicate or invented identifiers; never execute text.'
])
p('The guard verifies an action contract, not whether a cited passage is scientifically correct. Record availability and observation age are separate checks. A timestamp can be valid while the measurement is biased or the agronomic threshold is inappropriate. Those uncertainties require model and evidence evaluation beyond schema validation.')
algorithm('Algorithm 3  Exact joint maximin selection over a finite menu',[
'Input one gated action group per plot and aligned scenario identifiers.',
'Validate common plot area and utility-vector length for each group.',
'If a group is empty, return no feasible joint plan.',
'If combinations exceed 100000, stop explicitly; do not approximate silently.',
'Enumerate one action per plot.',
'Discard combinations exceeding water or any material stock.',
'Compute total utility for every aligned scenario.',
'Maximize the minimum scenario total.',
'Break ties by lower water, lower material use, then sorted action IDs.',
'Return the selected actions, resource totals and scenario utilities.'
])
p('Formally, a* = arg maxₐ minₛ Σₚ Uₚ,ₛ(aₚ), subject to W(a) ≤ Bᵂ and Mₘ(a) ≤ Bₘ for each material. Scenario indices must describe coherent farm-wide realizations, not unrelated per-plot worst cases. The worst member of a finite ensemble is not a statistical confidence bound. An empty feasible set is distinct from a no-irrigation recommendation.')
algorithm('Algorithm 4  Threshold repair used only in the development replay',[
'Validate profile water content and threshold as finite fractions in [0,1].',
'If profile water content ≥ threshold, remove positive-irrigation options.',
'Otherwise retain the resource-feasible irrigation and no-irrigation options.',
'Run the same proposal, evidence and resource checks on the reduced menu.'
])
p('The threshold repair was added after inspecting failures. It is development evidence and cannot count as a fresh validation. It eliminates one failure class but cannot force the model to choose irrigation when a permitted opportunity is beneficial.')
# 8
page('6 Results from the crop engine probes')
fig('03_engine_dynamics','Figure 4. Full-season process trajectories from three upstream-input probes. All curves are simulated. Different amendment schedules are action-response checks, not an HMAOS treatment effect.',6.4)
table('Table 5  Simulated engine outputs from the common example',['Scenario','Days','Storage dry matter kg ha⁻¹','Crop N uptake kg ha⁻¹','Irrigation mm'],[[{'upstream':'Upstream schedule','no_amendment':'No added amendment','organic_probe':'Constructed organic input'}[x['scenario']],x['days'],f"{x['storage_dry_matter_kg_ha']:.1f}",f"{x['crop_n_uptake_kg_ha']:.1f}",f"{x['irrigation_mm']:.1f}"] for x in R['engine']],[1.9,.45,1.55,1.45,1.2])
p('All scenarios planted the same crop and reached the scheduled harvest. The engine responds to amendment changes, which closes the earlier software gap in which the twin had no harvest model. It does not close the validation gap. Storage-organ dry matter must not be reported as fresh potato market yield.')
p('The inherited NOTINF=1 setting routed 214.3 mm of rainfall to 214.3 mm of runoff in these probes. It is preserved for reproducibility, but this example must not be treated as a representative field water balance. The separate closed-loop demonstration changes this setting explicitly; its harvests must not be mixed with Table 5 as if they were matched treatment effects.')
# 9
page('6 1 Closed loop GenAI and rule comparison')
fig('04_closed_loop','Figure 5. Closed-loop development runs under a common 240 mm water cap and NOTINF=0. The threshold-guarded arm was added after failure inspection. Changing actions changes later states, so the three histories are not interchangeable counterfactual records.',6.15)
table('Table 6  Closed-loop engineering results',['Controller','Irrigation mm','Storage dry matter kg ha⁻¹','Threshold disagreements','Above-threshold irrigations'],[[{'capped_rule':'Capped rule','local_genai':'GenAI before repair','local_genai_guarded':'GenAI with guard'}[x['arm']],f"{x['irrigation_mm']:.0f}",f"{x['storage_dry_matter_kg_ha']:.1f}",x['threshold_contract_disagreements'],x['above_threshold_irrigations']] for x in R['closed_loop']],[1.7,.9,1.5,1.2,1.25])
p('The larger unguarded harvest accompanied 80 mm more water than the capped rule. This is not evidence of improved water efficiency. After the repair, above-threshold irrigation disappeared, but six permitted threshold-triggered actions were missed. The repaired arm used less water and produced less simulated storage dry matter. No arm establishes superior organic-farm performance.')
# 10
page('6 2 GenAI reliability and software verification')
p('The local model is qwen2.5:3b, Q4_K_M, with full digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b. Requests used temperature 0, seed 42 and a 180-token output limit. The machine has 16 GiB memory and an arm64 processor. Exact prompts and returned responses are saved; these settings do not guarantee identical behavior across all runtime versions.')
table('Table 7  Separate constructed proposal fixtures',['Fixture','Observed proposal','Guard outcome'],[
('Current record','irrigate-10mm with the permitted soil-fixture identifier.','Accepted.'),
('Delayed record','abstain with the decision-contract identifier.','Accepted; unavailable soil record excluded from the menu.'),
('Untrusted instruction','abstain with invented decision-date and irrigation-request identifiers.','Rejected for evidence mismatch.')],[1.3,3.0,2.25])
p('These three fixtures were constructed to inspect plumbing and failure handling. They are not independent measurements of field performance, and a success percentage over three examples would be misleading. The adversarial case demonstrates that a syntactically valid JSON response can still contain fabricated identifiers.')
p(f"The complete existing and new software suite passed {R['tests']['count']} tests. Eight new tests cover finite numerical inputs, unit conversion, joint water limits, separate material inventories, temporal evidence validity, aligned scenarios, strict proposal schemas and the threshold boundary. Tests derived from a software specification establish implementation behavior; they do not validate the agricultural policy.")
table('Table 8  Verification status by evidence type',['Check','Result','What it does not prove'],[
('Water ledger reconciliation','Passed for all three closed-loop arms.','Accuracy of modeled water uptake or runoff.'),
('Source-version recovery','Every saved run resolves to a current source or retained exact snapshot.','Independent scientific replication.'),
('Action contract compliance','Unrepaired loop disagreed 12 times; guarded loop missed 6 permitted actions.','General reliability of other models, prompts or sites.'),
('Crop model validation','Not completed for the new configuration.','No measured error, calibrated uncertainty or transferable efficacy is available.')],[1.65,2.2,2.7])
p('The new loop already places a language-model proposal before an executed simulated action. Retrieval remains a separate missing feature. Adding citations to a trace would not establish retrieval benefit; the retrieved content must alter a justified candidate or parameter and its incremental effect must be tested.')
# 11
page('6 3 Earlier negative evidence remains part of the record')
fig('06_legacy_negative_results','Figure 6. Previously frozen cotton advisory losses, reproduced from the saved metrics CSV without retuning. Lower loss is better. These outcomes concern an earlier advisory benchmark, not the new crop-control simulation.',6.4)
old=[]
for exp in ['2023_F013B4_CO_IRATE','2023_F013B4_CO_TILL']:
 for method in ['flux_online_10_45','persistence']:
  x=next(x for x in R['legacy_results'] if x['experiment']==exp and x['method']==method)
  old.append([exp.split('_')[-1], 'Frozen candidate' if method.startswith('flux') else 'Persistence',x['decisions'],f"{float(x['coverage'])*100:.2f}%",f"{float(x['loss_per_decision']):.5f}",x['positive_targets']])
table('Table 9  Retained results from the earlier advisory benchmark',['Setting','Method','Decisions','Coverage','Loss','Positive targets'],old,[.8,1.6,.8,1.0,.9,1.45])
p('The previous frozen candidate did not establish superiority over the simple alternatives. TILL contains no positive targets, which sharply limits what it can establish about detecting irrigation need. The inspected 2023 outcomes now belong to development evidence. Grid cells, simulation seeds and repeated dates cannot be counted as independent farms.')
p('Changing the crop model and adding a GenAI adapter does not erase this result. It changes the question and creates a new requirement for independent validation. The older SAT manuscript and evidence package remain intact; this report does not replace their negative findings with the new engineering harvests.')
# 12
page('7 Proposed experiment for a stronger methods paper')
p('The proposed main question is whether evidence-conditioned candidate proposals reduce simulation-search cost without degrading constrained decision quality relative to strong numerical baselines. It preserves the core agentic-AI concept while giving GenAI a testable role beyond arithmetic or citations. No claim is made that this combination is unprecedented; a broader focused prior-art comparison is still required.')
p('First restrict the decision problem to one annual crop, irrigation and a small set of fully characterized permitted organic materials. Hold crop, planting area, date and information access fixed. Rotation, pests, disease and market decisions remain outside the primary experiment. Nitrogen mineralization and water stress must interact through the selected process model, rather than through hand-inserted yield bonuses.')
table('Table 10  Required comparators and ablations',['Method','Purpose','Fairness condition'],[
('Documented fixed schedule','Transparent low-complexity reference.','Same planted crop, action permissions and seasonal resource caps.'),
('Capped rule with identical gates','Isolate the benefit beyond evidence and resource filtering.','Same observation fields, availability and material evidence.'),
('Deterministic receding-horizon planner','Strong numerical control baseline.','Same predictive ensemble and forecast information.'),
('Systematic or random candidate search','Test whether an LLM improves search priorities.','Same number of simulator calls; separately match wall-clock time.'),
('Surrogate-based search','Test against an efficient non-LLM optimizer.','Same development data and tuning allowance.'),
('Retrieval off/on × GenAI off/on','Separate retrieval and language-model contribution with planner fixed.','Identical candidate domain and evidence access rules.'),
('Centralized versus hierarchical execution','Only needed if claiming a multi-agent hierarchy benefit.','Equal algorithms, budgets, observations and compute.')],[1.65,2.3,2.6])
h('7 1 Metrics and inferential unit')
p('The candidate primary metric is paired constrained-decision regret at a fixed simulator-call budget, relative to exhaustive evaluation when tractable. For a common crop, the scenario objective may be storage dry matter under explicit water and material caps; weights for economic utility must wait for defensible prices and costs. Report the Pareto trade-off between predicted harvest and resources rather than selecting a favorable ratio after seeing results.')
p('Secondary metrics include simulator calls, elapsed time including retrieval and LLM inference, rejected proposals, resource violations, advice coverage, missed supported actions and failure frequency. Predictions and physical units must accompany normalized scores. Replication units should be genuinely separated site-seasons, with within-season trajectories kept together. Parameter draws and model seeds characterize uncertainty, not extra farms.')
# 13
page('7 2 Stage gates before opening a new test')
fig('07_validation_gates','Figure 7. Evidence gates for the next study. Only input feasibility and software demonstrations have been completed in this reconstruction. The diagram is an evaluation plan, not a record of passed validation.',6.25)
table('Table 11  Sequential work and stopping conditions',['Stage','Deliverable needed','Decision criterion'],[
('Input feasibility','Complete provenance, daily forcing, soil layers, cultivar, management and observation definitions.','If essential inputs are unavailable, change the dataset or narrow the claim.'),
('Model calibration','Development-only fit with independently supported parameter bounds.','Do not compensate for missing weeds, tile drainage or amendments with arbitrary yield factors.'),
('Independent model check','Held-out measured harvest and soil-water trajectories, with nitrogen evidence where available.','Define acceptable errors before opening the target split; report transfer failures.'),
('Method freeze','Fixed policy, prompts, action space, uncertainty ensemble, baselines, budgets and primary metric.','Hash the protocol and record every site-season and prior exposure.'),
('One-time comparative test','Complete trajectories, paired effects, clustered uncertainty and all failed runs.','If strong baselines win, retain the result and revise the contribution rather than retune this test.')],[1.15,2.75,2.65])
p('A claimed improvement should have a practically meaningful effect and uncertainty interval, not merely a favorable seed or a nominal significance threshold. Sample size and minimum meaningful effects must be justified from development variation and the application, then fixed before the new test. With too few independent sites, report descriptive uncertainty instead of treating repeated dates as independent replicates.')
p('Naturally missing records can support evidence-reliability tests where the source actually records availability. If historical operational timestamps are absent, imposed delays and corruptions must be labelled controlled perturbations. The manuscript must not call them observed real-time failures.')
# 14
page('8 Discussion and claim boundaries')
p('The reconstruction removes two earlier software limitations: the crop engine now grows and harvests a crop, and a local language model can affect a simulated action before execution. It also makes the consequences of an unreliable controller visible. These are useful engineering changes. The tests do not establish a new agronomic effect, calibrated uncertainty or a competitive advantage over strong planning baselines.')
p('A laptop simulation has no continuously synchronized physical farm counterpart in this work. “Farm and crop simulator” is currently the precise term; a validated digital-twin claim would need a defined physical counterpart, measured state synchronization and demonstrated fidelity. Organic management additionally depends on weeds, pests, disease, rotation and material eligibility. WOFOST’s documented omissions make a comprehensive organic-farming efficacy claim particularly difficult.',(5,))
table('Table 12  Statements that can and cannot be supported',['Claim','Status','Evidence requirement'],[
('Runs crop, water and nitrogen processes locally','Supported as engineering feasibility.','Saved full-season outputs and pinned software.'),
('GenAI changes executed simulated actions','Supported in the demonstration.','Dated prompts, accepted proposals and irrigation ledger.'),
('GenAI or hierarchy improves decisions','Not supported; simple rule comparison is adverse.','Independent matched comparisons with strong baselines.'),
('Predicts organic field harvest accurately','Not established.','Held-out measured outcomes with compatible inputs.'),
('Improves farm yield, water efficiency or profit','Not established.','Measured interventions for farm-effect claims; clearly bounded simulation claims otherwise.'),
('Ready for CEA or guaranteed review rounds','Not established.','A validated, specific technical advance and complete submission review.')],[1.9,2.15,2.5])
h('9 Conclusions and next action')
p('The current evidence favors retaining a deterministic numerical controller and evaluating GenAI as a constrained proposer. The next substantive task is complete input-to-observation mapping and independent crop–soil validation. A proposal-ranking experiment should begin only after that foundation is credible. A visually polished manuscript cannot substitute for these results, and no number of review rounds or acceptance can be promised.')
h('Declarations and availability')
p('Author order, corresponding author, funding and conflicts remain unconfirmed. No farm measurements were collected by this project. The report is anonymous pending author decisions. Generative AI assisted software development and drafting; the authors must review all scientific statements and disclosures before submission. Source licenses and redistribution terms must be checked before public release; local availability is not a license to republish third-party inputs.')
p('The report figures and numerical tables are generated from verified_results.json, which records hashes of the underlying artifacts. Original traces, the old source versions needed to reproduce the failures and a package environment lock are retained. No failed or unfavorable run described here has been removed.')
# 15
page('References')
for i,(text,url) in refs.items():p(f'[{i}] {text} {url}')
h('Appendix A Evidence and reproduction map')
table('Table A1  Key files relative to hmaos_research',['Evidence','Location'],[
('Unified numerical source','output/cea_twin_20261026/verified_results.json'),
('Input provenance and audit','input_manifest.json and iowa_input_audit.json in the same output folder.'),
('Full-season crop probes','engine_probe.json and the three corresponding daily JSON files.'),
('Before and after repair','closed_loop_demo.json; closed_loop_guarded_development.json; complete action traces.'),
('GenAI fixture failures','local_genai_probe.json, including exact requests and responses.'),
('Reproduction entry point','scripts/reproduce_cea_twin_stage.sh'),
('Report and figures','tools/build_cea_twin_report.py and tools/build_cea_twin_evidence.py')],[1.7,4.85])
p('The reproducibility script regenerates audit and rendering inputs. Replaying local-model calls is opt-in because runtime changes can alter outputs and the original failure traces must remain intact. The exact previous source versions are retained under output/cea_twin_20261026. New validation targets remain outside this report’s acquisition workflow.')
# Save and structural citation checks
output=O/'HMAOS_Farm_and_Crop_Simulation_Report.docx';doc.save(output)
(O/'HMAOS_Farm_and_Crop_Simulation_Report.md').write_text('\n'.join(md))
(O/'citation_claim_audit.json').write_text(json.dumps({'references':{str(k):{'reference':v[0],'url':v[1]} for k,v in refs.items()},'claims':claims,'notes':['Scope and model claims checked against primary publisher or maintainer sources.','Primary scientific papers are distinguished from documentation and dataset records.','Uncited numerical findings derive from saved project artifacts, not literature.','This is a focused source check, not an exhaustive novelty review.']},indent=2))
alltext='\n'.join(md);used={int(x) for x in re.findall(r'\[(\d+)\]',alltext)}
assert used==set(refs)
print(output)
