from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = "/Users/lalithmachavarapu/Downloads/hmaos/HMAOS_referee_report.docx"

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.75)
sec.bottom_margin = Inches(0.72)
sec.left_margin = Inches(0.86)
sec.right_margin = Inches(0.86)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Aptos"
normal.font.size = Pt(9.5)
normal.font.color.rgb = RGBColor(25, 30, 37)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.12
for name, size, before, after in [("Title", 17, 0, 7), ("Heading 1", 12, 13, 5), ("Heading 2", 10, 9, 3)]:
    s = styles[name]
    s.font.name = "Aptos"
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = RGBColor(0, 0, 0)
    s.paragraph_format.space_before = Pt(before)
    s.paragraph_format.space_after = Pt(after)
    s.paragraph_format.keep_with_next = True
    # The built-in Title style can carry a themed bottom border.
    ppr = s.element.pPr
    if ppr is not None:
        for border in ppr.findall(qn("w:pBdr")):
            ppr.remove(border)

def para(text, bold_lead=None, style=None):
    p = doc.add_paragraph(style=style)
    if bold_lead and text.startswith(bold_lead):
        p.add_run(bold_lead).bold = True
        p.add_run(text[len(bold_lead):])
    else:
        p.add_run(text)
    return p

def heading(text, level=1):
    return doc.add_paragraph(text, style=f"Heading {level}")

def comment(num, title, observation, request):
    heading(f"{num}  {title}", 2)
    para("Evidence. " + observation, "Evidence. ")
    para("Required action. " + request, "Required action. ")

doc.add_paragraph("Independent Referee Report on HMAOS", style="Title")
p = para("Manuscript  HMAOS A Hierarchical Multi Agent Agricultural Operating System for Autonomous Precision Organic Farming")
p.paragraph_format.space_after = Pt(2)
p = para("Target journal  Computers and Electronics in Agriculture")
p.paragraph_format.space_after = Pt(2)
p = para("Assessment date  29 September 2026")
p.paragraph_format.space_after = Pt(9)

heading("Recommendation")
para("Reject in its present form. The topic fits the journal, but the present evidence does not establish agronomic validity, superiority over competing systems, or a field-validated autonomous digital twin. Several headline results directly conflict with the manuscript's own tables and figures. These problems require corrected experiments and a fully auditable results set, beyond a textual revision. This is an independent pre-submission assessment, not a decision issued by the journal.")

heading("Summary for the authors")
para("The manuscript proposes a 1 m² grid soil simulator, an 18-agent hierarchy, and a retrieval-augmented language-model layer for organic crop management. The attempt to integrate spatial simulation, decisions, and explanation is relevant, and the manuscript reports ablations and multi-site input data. However, key outputs are internally inconsistent, the so-called real-world validation has no observed yield or soil outcomes, the soil and crop equations are insufficient to reproduce the results, and several comparisons are structurally unequal. The following numbered points are ordered by their effect on the conclusions.")

heading("Major comments")
comment(1, "Reconcile all primary results before drawing conclusions",
        "Table 6 (p. 7) reports 0.847 versus 0.643 kg m-2 and 312 versus 531 deficiency events for HMAOS and No-Agent. Figures 1 and 2 (p. 8) use a 36 x 36 grid, show No-Agent yield at zero, and plot 748 versus 853 deficiency events. Figure 1 also places 3-Layer MAS above HMAOS (3,847 versus 3,820 kg), whereas Figure 2 places it below HMAOS on deficiency events (392 versus 748). Thus the text and Figure 1 caption claiming HMAOS is superior to all systems are contradicted by the plotted means. Table 10 (p. 11) gives No-Agent yield as 0.204 kg m-2, a third incompatible value for the stated normal 12-week comparison. Figure 6 (p. 10) again plots zero No-Agent yield despite Table 7's positive No-Agent yields.",
        "Provide one machine-generated master results table with grid size, horizon, scenario, seed, units, and exact baseline definition for every panel. Recreate all figures, tables, abstract percentages, and significance statements from that table. Explain whether any panels represent different experiments; if so, label them unambiguously and remove invalid cross-panel comparisons. Do not retain a superiority claim unless the corrected data support it.")
comment(2, "Do not label simulations with observed inputs as real-world validation",
        "Section 9 (pp. 13-16) uses soil survey initial values and NASA POWER climatology to drive a simulated 5 x 5 grid. It reports simulated, not measured, final nitrogen, yield, and deficiency events; there is no held-out field outcome against which model predictions are tested. NASA describes its climatology product as multi-year monthly summaries, not a measured 12-week weather sequence. The paper's assertion that 18.9% final-N difference validates or demonstrates generalisability is therefore unsupported.",
        "Rename this experiment a location-conditioned simulation unless actual field observations are added. For validation, state site coordinates, survey identifiers, sampling dates and depths, weather dates and aggregation, management histories, observed outcomes, and independent calibration/validation splits. Compare predictions with observations using error metrics and uncertainty. Restrict claims to input-data compatibility if such observations are unavailable.")
comment(3, "Replace the No-Agent counterfactual with a fair agricultural baseline",
        "Table 12 (p. 14) assigns every No-Agent site zero yield because no crops are planted, while HMAOS actively plants and harvests. That setup tests cultivation against uncultivated land, not the benefit of autonomous management. In the same table, mean deficiency events are 114 for HMAOS versus 99 for No-Agent, so this measure is about 15% worse for HMAOS, not improved. HMAOS is also below No-Agent in final N at Hassan (55.5 versus 56.3 kg ha-1). The reported 14.4% real-data deficiency reduction and broad consistency claim do not follow from the table.",
        "Use the same initial crop, planting calendar, crop area, and realistic resource constraints for all systems. Include a conventional organic-management or fixed-schedule policy and matched single-agent/rule-based baselines. Report all site outcomes, including adverse ones, and recompute the cross-regime comparison from the corrected values.")
comment(4, "Make the soil and crop simulator physically interpretable and testable",
        "Sections 4-5 (pp. 3-6) give only a few updates. Moisture is defined as volumetric percent, yet rainfall in mm is added through 0.6R without soil depth or a unit conversion; 500 mm of irrigation budget has no clear area and time basis. Carbon loses a fixed 0.0002 percentage points per week despite being described as CENTURY-based. The engine omits mineralisation lag, denitrification, runoff, and nutrient sub-cycles while claiming N retention and organic-management gains. No complete N/P/K or crop growth/yield equations, initial distributions, or conservation tests are supplied. The claim that removing moisture/K lateral coupling collapses N variance also needs a causal explanation because no lateral N flux is specified.",
        "Publish all state-transition and crop-yield equations, units, parameter definitions, boundary conditions, initialization rules, and management action effects. Show water and nutrient mass-balance checks, calibration against measured trajectories, and sensitivity/uncertainty analysis including interacting parameters and omitted processes. Describe the system as an open-loop simulator until physical synchronization is demonstrated.")
comment(5, "Recalculate inference from the run-level data",
        "Table 6 (p. 7) labels intervals as 95% CIs with n = 10 per arm. If these are ordinary t-based CIs on independent runs, the listed means and half-widths imply approximate Cohen's d values of 3.75 for final N, 7.33 for deficiency events, and 3.89 for yield, rather than the reported 1.87, 2.14, and 1.65. The statistical unit, pairing of seeds, variance estimator, and multiplicity family are not defined. An ANOVA across seven systems does not account for the additionally stated MPC baseline; the cited F(6,63) corresponds to only seven groups.",
        "Release the ten run-level results for every configuration, define the experimental unit and seed pairing, and regenerate CIs, effect sizes, tests, and adjusted p-values from a documented script. State exactly which comparisons enter ANOVA and Tukey or Bonferroni procedures. Treat locations and weather scenarios as factors where relevant; do not infer field generalisation from ten runs of a deterministic simulator.")
comment(6, "Demonstrate a clean incremental effect of the language-model layer",
        "Section 6.2 (p. 6) says removing GenAI also removes the rotation planner, so the 8.3% yield change cannot be attributed specifically to an LLM. The random-context comparison lacks numerical run-level results, and Section 10.2 (p. 16) gives informal agronomist ratings without sample size, protocol, rubric, or blinding. The manuscript does not show how generated suggestions become verified actions or how unsafe recommendations are blocked.",
        "Keep the rotation algorithm and action budget fixed while changing only retrieval/LLM components. Report a no-LLM deterministic planner, retrieval-only, random-context, and full-system comparison with prompts, corpus versions, retrieval labels, model settings, output acceptance rules, errors, latency, and cost. Evaluate explanations with a preregistered or clearly specified independent agronomist protocol and report failures as well as averages.")
comment(7, "Substantiate the 18-agent and hierarchy novelty claims",
        "The roster (p. 5) lists several functions that may be passive calculations rather than autonomous agents; no per-agent observations, actions, messages, state, or policy objectives are documented. Table 10 (p. 11) is a nested removal sequence, so its marginal percentages depend on removal order and cannot isolate each layer's contribution. The seemingly simpler 3-Layer MAS outperforms the proposed full system in Figure 1 and Figure 2, undermining the claimed advantage of the full hierarchy. The 87.3% automation score (abstract and Figure 8) has no operational denominator.",
        "Define each agent's input, state, decision policy, output, and interaction; identify which agents affect the measured agronomic outcomes. Compare matched systems that differ only in hierarchy, coordination, or agent count and report per-layer ablations in a common full-system context. Define automation as an observable ratio with denominator, exclusions, and independent audit method.")
comment(8, "Make comparison systems and code reproducible",
        "Section 7.2 (p. 7) names MADDPG-Farm, DQN-FMS, CropSyst, a rule-based model, and an MPC irrigation baseline without implementation source, parameterization, training budget, reward design, crop/soil inputs, or calibration. The MPC system is absent from the seven-system plots and ANOVA. The code-and-data URL in the abstract and p. 17 returned HTTP 404 on 29 September 2026; no repository DOI is provided despite the archival claim in Section 10.3.",
        "Provide a public versioned repository or anonymous review archive containing all model code, configurations, training runs, frozen input datasets, run-level outputs, and figure-generation scripts. Specify access dates and exact queries for external datasets. Give each baseline the same information and resource budget, document tuning, and include the MPC results or remove it from the stated comparisons. A private or later-to-be-released repository should be described accurately.")
comment(9, "Correct outcome names and the economic calculation",
        "The manuscript calls final mean soil N 'N retention' (abstract; Tables 6 and 12), but retention is not established without an N input-output budget and loss terms. Section 7.4 defines profit as revenue minus inputs and water. For Table 6's 10 x 10 m grid, 0.847 kg m-2 yields 84.7 kg; at INR 45/kg the gross revenue is INR 3,811.50, yet the table reports gross profit of INR 3,820 before any costs. Figure 1's 3,820 kg numerical yield also matches this profit number while having different units and grid size.",
        "Rename the endpoint to final soil N until a nitrogen balance is measured. Recalculate revenue, all costs, and net profit from documented quantities and consistent area units. Separate aggregate yield from per-area yield and identify exactly what each figure displays.")

heading("Minor and presentation comments")
for item in [
    "The PDF contains black replacement glyphs in equations, units, currency symbols, and subscripts (pp. 3-7), and literal HTML entities appear in multiple table headings. Regenerate the manuscript from a reliable source with embedded fonts; verify each equation and table in the exported PDF.",
    "Section 5.3 is headed 'Core Action Agents - Layer 3' but discusses irrigation and nutrient amendment, which Table 3 places in Layer 2 (pp. 5-6). Agent names also vary between roster and prose. Align terminology and layer numbering.",
    "Table 6 states a 10 x 10 grid while Section 7.2 identifies 36 x 36 as the primary grid; Figure 5 and Table 8 use additional grid sizes. State one primary analysis and label every secondary analysis explicitly.",
    "Figure 3 is described as 'seed = 42' and simultaneously as having shaded 95% CIs from n = 10 (p. 9). Explain whether the line is a single run or a ten-run mean and ensure the caption matches the plotted data.",
    "Figure 7 calls HMAOS Pareto-dominant (p. 12), but the 3-Layer MAS has higher plotted yield in Figure 1; Pareto dominance also requires no worse latency. Provide exact plotted coordinates and a correct non-dominated set.",
    "The related-work claims that no prior system has lateral coupling or farm-to-market hierarchy are too broad without a reproducible search and a feature-by-feature comparison. Narrow the claims or support them with a current, comprehensive review."
]:
    p=doc.add_paragraph(style="Normal")
    p.style = styles["Normal"]
    p.paragraph_format.left_indent = Inches(0.19)
    p.paragraph_format.first_line_indent = Inches(-0.16)
    p.add_run("• ").bold=True
    p.add_run(item)

heading("Minimum standard for a new submission")
para("A credible new version would need a corrected and internally consistent result set; a fair planted-crop baseline; complete and calibrated water, nutrient, and yield equations; observed field outcomes if validation is claimed; transparent statistics; isolated GenAI and hierarchy experiments; and accessible code/data. If field measurements are not yet available, the paper should be framed as a simulation prototype and its claims reduced accordingly.")

heading("External standards consulted")
para("The journal's published scope emphasizes methodological novelty and rigorous datasets: https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699. Elsevier's reviewer guidance calls for evidence-backed, structured comments: https://www.elsevier.com/reviewer/how-to-review. NASA POWER documents climatology as a monthly long-term summary rather than a weekly observed sequence: https://power.larc.nasa.gov/docs/services/api/temporal/. These sources informed the review standard; all manuscript-specific findings above refer to the supplied 18-page PDF.")

# Keep tables/paragraphs from splitting awkwardly.
for p in doc.paragraphs:
    p.paragraph_format.widow_control = True

doc.save(OUT)
print(OUT)
