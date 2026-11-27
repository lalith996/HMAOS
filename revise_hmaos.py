import copy, re, subprocess, tempfile, zipfile
from pathlib import Path
from xml.etree import ElementTree as E

src=Path('HMAOS_CEA_Manuscript_2026.docx')
out=Path('HMAOS_CEA_Professional_Manuscript.docx')
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
m='{http://schemas.openxmlformats.org/officeDocument/2006/math}'
z=zipfile.ZipFile(src); root=E.fromstring(z.read('word/document.xml')); body=root.find(w+'body'); ps=body.findall(w+'p')
def txt(p): return ''.join(n.text or '' for n in p.iter(w+'t'))
def el(tag,**attrs): return E.Element(w+tag,{w+k:v for k,v in attrs.items()})
def run(t,bold=False):
    r=el('r'); pr=el('rPr'); r.append(pr)
    if bold: pr.append(el('b'))
    v=el('t'); v.set('{http://www.w3.org/XML/1998/namespace}space','preserve'); v.text=t; r.append(v); return r
def settext(p,t):
    for x in list(p):
        if x.tag!=w+'pPr': p.remove(x)
    p.append(run(t))
def para(t):
    p=el('p'); p.append(run(t)); return p
def insert_after(p,items):
    i=list(body).index(p)+1
    for x in items: body.insert(i,x); i+=1

abstract='''Managing irrigation and organic amendments across heterogeneous agricultural zones requires accounting for crop water demand, delayed microbial nitrogen mineralization, nitrate leaching, and shared resource constraints. HMAOS-Twin addresses this problem through a six-layer hierarchical control architecture integrated with a coupled four-zone WOFOST 8.1–SNOMIN digital twin in PCSE 6.0.13. BM25 agronomic retrieval and a deterministic context-interaction scorer retain two active candidates per zone. Checkpointed simulations evaluate seven-day trajectories under three empirically derived organic amendment carbon-to-nitrogen scenarios using historical weather only. A finite maximin coordinator selects feasible joint actions subject to water and amendment budgets. The underlying models were evaluated against held-out field harvests from CIRAD SOERE-PRO Sénégal (294 plots; R² = 0.9028) and daily evapotranspiration from USDA-ARS Bushland (150 days; NSE = 0.9840). Nine experiments comprised 385 simulated farm-season episodes across 11 observed station years. On the Vredepeel benchmark, HMAOS-Full achieved a storage organ yield of 10,773.2 ± 765.1 kg dry matter ha⁻¹ and composite utility of 10,339.4 ± 775.0 kg dry matter equivalent ha⁻¹. Utility was noninferior to exhaustive rollout search within the prespecified 2.5% margin (p = 0.0055), while active simulator calls declined by 66.7% and unassimilated nitrogen surplus declined from 19.04 to 6.35 kg N ha⁻¹. Composite utility exceeded the gated reactive rule and constrained reinforcement learning baselines by 33.5% and 36.0%, respectively. Across nine independent Colorado station years, utility improved by 52.8% relative to reactive rules. These simulation results support computationally efficient, auditable organic crop management under resource constraints, while field deployment and broader external validation remain necessary.'''
settext(ps[4],abstract)
insert_after(ps[14],[para('Paper organization. Section 2 reviews related work and compares existing architectures. Section 3 describes the empirical data, experimental inventory, and out-of-sample physics validation. Section 4 presents the coupled crop–soil digital twin and checkpointing methodology. Section 5 specifies the hierarchical control architecture and decision algorithms. Section 6 defines the experimental setup, computational accounting, and evaluation endpoints. Section 7 reports the results and statistical analyses. Sections 8 and 9 discuss limitations and document reproducibility and data and code availability, respectively.')])

eqs=[
r'x_{p,t+1}=F_{\theta}(x_{p,t},w_t,a_{p,t})',
r'h=10^{\mathrm{pF}}',
r'\theta(\mathrm{pF})=\theta_r+\frac{\theta_s-\theta_r}{[1+(\alpha 10^{\mathrm{pF}})^n]^{1-1/n}}',
r'K(\mathrm{pF})=K_{\mathrm{sat}}\frac{[(1+(\alpha 10^{\mathrm{pF}})^n)^m-(\alpha 10^{\mathrm{pF}})^{n-1}]^2}{[1+(\alpha 10^{\mathrm{pF}})^n]^{m(\lambda+2)}}',
r'\frac{dA_{j,l}}{dt}=f_{\mathrm{pH}}(\mathrm{pH}_l)f_T(T)f_{\mathrm{SM}}(\mathrm{pF}_l)',
r'k_{\mathrm{diss},j,l}(t)=\frac{b f_{\mathrm{pH}}(\mathrm{pH}_l)f_T(T)f_{\mathrm{SM}}(\mathrm{pF}_l)A_{j,l}(t)^{-m}}{365.25}',
r'f_{\mathrm{pH}}(\mathrm{pH}_l)=[1+\exp(-1.5(\mathrm{pH}_l-4.0))]^{-1}',
r'f_{\mathrm{SM}}(\mathrm{pF}_l)=\begin{cases}1,&\mathrm{pF}_l\le2.7\\\max(0,1-(\mathrm{pF}_l-2.7)/1.5),&2.7<\mathrm{pF}_l<4.2\\0,&\mathrm{pF}_l\ge4.2\end{cases}',
r'f_T(T)=\begin{cases}0,&T\le0\\0.88(T/9),&0<T<9\\0.88\,2^{(T-9)/9},&9\le T<27\\3.52,&T\ge27\end{cases}',
r'R_{\mathrm{C,diss},j,l}=0.58k_{\mathrm{diss},j,l}\mathrm{OM}_{j,l}',
r'R_{\mathrm{N,diss},j,l}=\frac{R_{\mathrm{C,diss},j,l}}{(\mathrm{C:N})_{j,l}}',
r'R_{\mathrm{NH}_4,\min,l}=\sum_j R_{\mathrm{C,diss},j,l}\left[\frac{1}{(\mathrm{C:N})_{j,l}}-\frac{0.50}{9.0}\right]',
r'\Delta V_{p\to p+1,l}=\frac{100d_l\kappa_{\mathrm{lat}}s_p}{N_{\mathrm{sub}}}\min\left(A_p\max(0,\theta_{p,l}-0.90\theta_{\mathrm{FC},p}),A_{p+1}\max(0,1.08\theta_{\mathrm{FC},p+1}-\theta_{p+1,l})\right)',
r'\Delta W_{p,l}=\frac{\Delta V_{p-1\to p,l}-\Delta V_{p\to p+1,l}}{10A_p}',
r'\Delta M_{\mathrm{NO}_3,p\to p+1,l}=\frac{\Delta V_{p\to p+1,l}(1-f_{\mathrm{sorp}})A_p\mathrm{NO}_{3,p,l}}{10A_p\theta_{p,l}d_l}',
r'\lambda_w(t)=\frac{1.8}{[B_w(t)/B_{w,\mathrm{init}}]^{0.75}}',
r'\Delta U_{p,s}(a_k)=J_{p,s}(a_k)-J_{p,s}(a_0)',
r'\mathbf a_t^*=\arg\max_{\mathbf a\in\mathcal F_t}\min_{s\in S}\sum_{p=1}^{4}\Delta U_{p,s}(a_p)',
r'\mathcal F_t=\{\mathbf a\in C_1\times C_2\times C_3\times C_4:W(\mathbf a)\le B_{w,\mathrm{step}}(t),\ M_m(\mathbf a)\le B_m(t)\}',
r'\mathrm{fresh}_t=\bigwedge_{r\in R_t}(r_{\mathrm{obs}}\le r_{\mathrm{avail}}\le t\ \land\ t-r_{\mathrm{obs}}\le\tau_{\max})',
r'K_{\mathrm{base}}=P|S|,\quad K_{\mathrm{act}}=Pm|S|,\quad K_{\mathrm{tot}}=K_{\mathrm{base}}+K_{\mathrm{act}}',
r'N_{\mathrm{surplus}}=\mathrm{NO3LEACHCUM}+\mathrm{NO}_{3,60-120}+\max(0,N_{\min,0-60}(T_{\mathrm{harv}})-28.0)',
r'U_{N,\mathrm{crop}}=\mathrm{RNH4UPTT}+\mathrm{RNO3UPTT}',
r'\mathrm{NUE}_{\mathrm{avail}}=\frac{100U_{N,\mathrm{crop}}}{U_{N,\mathrm{crop}}+N_{\mathrm{surplus}}+N_{\mathrm{denit}}+3.20}',
r'\mathrm{ANRE}=\frac{100(U_{N,\mathrm{ctrl}}-U_{N,0})}{\mathrm{RNORGAMTT}+\mathrm{RNH4AMTT}+\mathrm{RNO3AMTT}}',
r'N_{\mathrm{tuber}}=0.78U_{N,\mathrm{crop}}',
r'N_{\mathrm{balance}}=\mathrm{RNORGAMTT}+\mathrm{RNH4AMTT}+\mathrm{RNO3AMTT}+N_{\mathrm{depos}}-U_{N,\mathrm{crop}}',
r'U_{\mathrm{comp}}=\mathrm{TWSO}-16.0N_{\mathrm{surplus}}-12.0N_{\mathrm{denit}}-3.5I_{\mathrm{mm}}-0.25N_{\mathrm{split}}',
r'\Delta U_{\mathrm{seasonal}}(\pi)=U_{\mathrm{comp}}(\mathrm{Flat\!\!-\!\!MPC\!\!-\!\!Exhaustive})-U_{\mathrm{comp}}(\pi)',
r'R_{\mathrm{step}}(\pi)=\frac1P\sum_{t=1}^T\max\left(0,\min_{s\in S}\sum_{p=1}^P\Delta U_{p,s}(a^*_{t,\mathrm{exh}})-\min_{s\in S}\sum_{p=1}^P\Delta U_{p,s}(a^*_{t,\pi})\right)'
]
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'math.docx'; subprocess.run(['pandoc','-f','markdown','-t','docx','-o',str(p)],input='\n\n'.join('$$'+e+'$$' for e in eqs).encode(),check=True)
    math=E.fromstring(zipfile.ZipFile(p).read('word/document.xml')).findall('.//'+m+'oMath')
assert len(math)==len(eqs),(len(math),len(eqs))
def equation(n):
    p=el('p'); pr=el('pPr'); tabs=el('tabs'); tabs.append(el('tab',val='center',pos='4500')); tabs.append(el('tab',val='right',pos='9000')); pr.append(tabs); pr.append(el('spacing',before='100',after='100')); p.append(pr)
    r=el('r'); r.append(el('tab')); p.append(r); p.append(copy.deepcopy(math[n-1])); r=el('r'); r.append(el('tab')); p.append(r); p.append(run(f'({n})')); return p
def replace(p,t,ns):
    settext(p,t); insert_after(p,[equation(n) for n in ns])
replace(ps[35],'Within each zone, PCSE 6.0.13 governs daily state evolution through Eq. (1). Matric suction is defined in Eq. (2); the van Genuchten–Mualem retention and conductivity relations are given in Eqs. (3) and (4). [2,3,16,20]',[1,2,3,4]); body.remove(ps[36])
replace(ps[37],'SNOMIN tracks the apparent age of organic amendment cohort j in soil layer l. Equations (5) and (6) define the age progression and dissimilation coefficient, respectively [2,4,16].',[5,6]); body.remove(ps[38])
replace(ps[39],'The coefficients are b = 2.82 and m = 1.60. The responses to pH, matric suction, and temperature (°C) are specified in Eqs. (7)–(9). Carbon and nitrogen dissimilation are calculated using Eqs. (10) and (11). Equation (12) gives net ammonium mineralization after microbial assimilation, with assimilation fraction 0.50 and microbial biomass C:N ratio 9.0. [2,4,16]',[7,8,9,10,11,12]); body.remove(ps[40])
settext(ps[41],'Equation (12) implies net microbial nitrogen immobilization when cohort C:N exceeds 18.0, as can occur for composted digestate (Q50 = 18.15; Q85 = 19.90). Poultry litter (Q50 = 10.38) instead initially produces positive net ammonium mineralization. Subsequent nitrogen transformations include nitrification, root uptake, denitrification when WFPS exceeds 0.78, and leaching.')
replace(ps[44],'The simultaneous interface water flux is specified by Eq. (13); Eqs. (14) and (15) give the corresponding water-depth change and advective nitrate mass flux.',[13,14,15]); body.remove(ps[45])
insert_after(ps[57],[para('The adaptive water shadow price is defined in Eq. (16), the counterfactual gain in Eq. (17), and the finite maximin objective and feasible action set in Eqs. (18) and (19). The provenance contract is expressed in Eq. (20).'),*[equation(n) for n in range(16,21)]])
insert_after(ps[62],[para('Equation (21) summarizes the per-epoch simulator call accounting.'),equation(21)])
replace(ps[64],'1. Unassimilated post-harvest nitrogen surplus (kg N ha⁻¹). Equation (22) combines cumulative nitrate leaching below 120 cm, nitrate stored at 60–120 cm, and residual root-zone mineral N above the 28.0 kg N ha⁻¹ retention threshold at harvest.',[22])
replace(ps[65],'2. Nitrogen use and recovery efficiency. Equation (23) defines crop N uptake; Eq. (24) defines apparent available NUE (%). Internal microbial mineralization is a transfer from organic N to ammonium and is excluded from external inputs. Agronomic nitrogen recovery efficiency relative to the unamended control is defined in Eq. (25), with tuber N export and farm-gate N balance in Eqs. (26) and (27).',[23,24,25,26,27])
replace(ps[66],'3. Composite agro-environmental utility and regret. Equation (28) defines utility (kg DM equivalent ha⁻¹), where irrigation is measured in mm and split nitrogen in kg N ha⁻¹. Equation (29) gives realized seasonal utility difference; Eq. (30) measures cumulative weekly surrogate step regret against the exhaustive menu at the same state.',[28,29,30]); body.remove(ps[67])

for p in body.findall(w+'p'):
    t=txt(p)
    if not t: continue
    t2=re.sub(r'To (?:resolve|address) (?:Reviewer|Minor Comment)[^,]*,\s*','',t,flags=re.I)
    if t2!=t: settext(p,t2[0].upper()+t2[1:])

# Retain original algorithm logic; render as a conventional ruled, numbered block.
for tab in list(body):
    if tab.tag!=w+'tbl' or not txt(tab).startswith('01  Input:'): continue
    rows=tab.findall(w+'tr'); lines=[re.sub(r'^\d+\s+','',txt(r)) for r in rows]
    idx=list(body).index(tab); title=body[idx-1]; titletext=txt(title); k=int(re.search(r'Algorithm (\d)',titletext).group(1)); settext(title,titletext.replace(':','. ',1))
    outputs={1:'Scenario-specific counterfactual utility gains.',2:'Feasible joint farm action and updated ledger.',3:'Feasible action plan or no-action fallback.'}
    items=[]
    for label,value in [('Input',lines[0].removeprefix('Input: ')),('Output',outputs[k])]:
        p=el('p'); p.append(run(label+': ',True)); p.append(run(value)); items.append(p)
    code=lines[1:]
    if k==1: code=[*code[:5], 'for each scenario s ∈ S do', '  Restore checkpoint; evaluate the no-action baseline for H days.', 'end for','for each active candidate and scenario do','  Restore checkpoint; apply candidate irrigation and amendment.','  Extend SNOMIN rate arrays by one zero row for a new cohort.','  Simulate H days; calculate gain using Eq. (17).','end for','Restore the original checkpoint.','return scenario-specific gains.']
    if k==2: code=['Compute water shadow price using Eq. (16) and the stage cap.','for each zone p ∈ {1, 2, 3, 4} do','  Construct the agronomic query from zone state and historical weather.','  Retrieve the three highest-ranked BM25 passages; check phenological entailment.','  Score permitted active actions using the context-interaction rule.','  Retain no-action and the two highest-ranked active candidates.','  Evaluate candidate gains using Algorithm 1 and Eq. (17).','  Reject prohibited amendments and stale evidence.','end for','Select the feasible maximin plan using Eqs. (18) and (19).','Optionally rerank the two highest-ranked feasible plans using coupled rollouts.','Execute the selected plan; reconcile water and amendment ledgers.','Record the citation trace and return the plan.']
    if k==3: code=['Evaluate provenance using Eq. (20).','if fresh then','  Save the verified farm checkpoint.','  return the action plan from Algorithm 2.','else','  Record the provenance rejection in the audit ledger.','  if fallback mode is abstain then','    return no action for all zones.','  else if fallback mode is model observer then','    Propagate the last verified checkpoint using historical weather.','    return the feasible plan from Algorithm 2.','  else if fallback mode is blind repeat then','    Repeat the previous action subject to remaining inventories.','  end if','end if']
    for n,line in enumerate(code,1):
        p=el('p'); pr=el('pPr'); pr.append(el('spacing',before='0',after='25')); pr.append(el('ind',left=str(360+len(line)-len(line.lstrip())*180) if False else str(360+(len(line)-len(line.lstrip()))*120),hanging='360')); p.append(pr); p.append(run(f'{n:2d}   ')); p.append(run(line.strip(),line.strip().startswith(('for ','if ','else','end ','return')))); items.append(p)
    body.remove(tab)
    for j,p in enumerate(items): body.insert(idx+j,p)

dot='''digraph G { graph [rankdir=TB,bgcolor=white, pad=0.14,nodesep=0.27,ranksep=0.31]; node [shape=box,style="rounded",fontname="Helvetica",fontsize=11,color="#333333",margin="0.14,0.08"]; edge [color="#555555",arrowsize=0.65,fontname="Helvetica",fontsize=9]; twin [label="Coupled four-zone crop–soil digital twin\\nWOFOST 8.1 / SNOMIN | lateral exchange"]; l1 [label="L1  Sensing and provenance\\nSoil, weather, crop, deficiency, anomaly, yield"]; l2 [label="L2  Field action space\\nIrrigation and nutrient amendment"]; l3 [label="L3  Agronomic reasoning\\nBM25 retrieval and candidate scoring"]; roll [label="Checkpointed seven-day rollouts\\nThree C:N uncertainty scenarios"]; l4 [label="L4  Resource and supply ledger\\nInventory and quality; logistics boundary"]; l5 [label="L5  Target framing\\nDemand translation"]; l6 [label="L6  Meta-policy and audit\\nFinite maximin selection; feasible actions"]; twin -> l1; l1 -> l2; l2 -> l3; l3 -> roll; roll -> l6; l4 -> l6; l5 -> l6; l6 -> twin [label="execute / update",constraint=false]; {rank=same;l4;roll;l5} }'''
png=subprocess.run(['dot','-Tpng','-Gdpi=300'],input=dot.encode(),stdout=subprocess.PIPE,check=True).stdout
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dest:
    for name in z.namelist():
        data=E.tostring(root,encoding='utf-8',xml_declaration=True) if name=='word/document.xml' else png if name=='word/media/image4.png' else z.read(name)
        dest.writestr(name,data)
print(out, 'abstract words:',len(abstract.split()),'numbered equations:',len(eqs))
