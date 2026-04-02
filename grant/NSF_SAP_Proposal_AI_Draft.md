# NSF Security and Preparedness (SAP) Program
# Project Description

---

## WHEN STATES FAIL THE STRESS TEST: AN AI-AUGMENTED ARCHAEOLOGICAL FRAMEWORK FOR PREDICTING CLIMATE-DRIVEN POLITICAL VIOLENCE

**PI:** Thomas J. Snyder, Department of Anthropology, University of California, Davis
**Co-PI:** Randall Haas, Department of Anthropology, University of Wyoming
**Co-PI:** [Computer Science / ML collaborator — TBD]
**Co-PI:** [Peruvian institutional co-investigator — TBD]
**Requested Amount:** $499,000 over 36 months
**Program:** Security and Preparedness (PD 19-118Y)

---

## 1. THE PROBLEM

Every major climate-security assessment — from the National Intelligence Council (2021), the DoD Climate Risk Analysis (2021), and the IPCC AR6 Working Group II (2022) — identifies the same gap: **we cannot reliably predict where climate stress will produce political violence.** Current forecasting models are trained on 30–70 years of modern conflict data, confounded by colonial borders, arms markets, and great-power interference, and produce inconsistent results (Burke et al. 2009; Buhaug 2010; Hsiang et al. 2013). They disagree on whether climate causes violence at all, let alone where and when.

This project proposes a fundamentally different approach: **train predictive models on deep archaeological data where the signal-to-noise ratio is dramatically higher.** The pre-contact Andes (ca. AD 200–1530) offer over 1,000 years of precisely measurable climate variation, political regime change, and interpersonal violence — free of modern confounds. We have spent five years building the empirical infrastructure to exploit this record. This project deploys AI methods across the full research pipeline — from data acquisition to causal inference to cross-civilizational prediction — to extract the general principles governing when climate stress does and does not produce violence.

The deliverable is not another archaeological paper. It is a **transferable predictive framework** — trained on ancient data, validated across independent civilizations, and applicable to modern state fragility assessment.

## 2. WHY ANCIENT DATA, AND WHY NOW

### 2.1. The Andean Natural Experiment

The pre-contact Andes provide the cleanest test case in the human record for disentangling climate from institutional drivers of violence:

**Shared climate shock.** The Medieval Climate Anomaly (MCA, ca. AD 950–1300) produced sustained drought across the south-central Andes, documented at annual resolution in ice cores, lake sediments, and speleothems.

**Political cycling.** Three distinct regimes within the study window: (1) Wari and Tiwanaku states (ca. AD 500–1000) — centralized redistribution, administrative hierarchy, military capacity; (2) Late Intermediate Period (ca. AD 1000–1400) — complete political fragmentation, no supra-community governance; (3) Inca Empire (ca. AD 1400–1530) — re-centralized state authority. The same drought spans the transition from (1) to (2).

**Ecological gradient.** Highland rain-fed agriculturalists (>3,500 m) vs. coastal populations with fisheries, irrigation, fog agriculture, and trade — natural variation in economic resilience to drought.

**Directly measurable violence.** Cranial trauma preserved on thousands of skeletal remains, observable, countable, and classifiable.

No modern dataset offers this combination: a shared exogenous shock, regime variation, economic variation, and a direct violence measure, all within a single geographic system, over a millennium.

### 2.2. What We Have Built

The **Cranial Trauma Database of the Andes (CTDA)**: 144 sites, ~8,000 adult crania, spanning ~10,000 years, with trauma prevalence, sex ratios, perimortem/antemortem classification, geographic coordinates, date ranges, and cultural affiliation (Snyder and Arkush, in review).

A published climate-violence correlation: **2.4x increase in violence odds per 10 cm decrease in ice accumulation in highland contexts** (Snyder and Haas 2023, *Quaternary Research*). No effect detected for coastal or mid-elevation populations.

### 2.3. What We Cannot Yet Do

Our prior work established a correlation at century scale using conventional statistical methods. This project addresses three limitations that only AI-augmented methods can overcome:

1. **Scale.** Thousands of crania across dozens of museum collections cannot be examined by a single expert in a career. Computer vision scales fracture analysis to any collection with a camera.
2. **Causal complexity.** The interaction of climate, political regime, economic diversity, and violence involves high-dimensional, non-linear relationships with heterogeneous effects across subpopulations. Causal machine learning methods are designed for exactly this problem.
3. **Cross-civilizational generalization.** Testing whether the Andean pattern transfers to the Maya, the US Southwest, and Medieval Europe requires a modeling framework that learns transferable features, not culture-specific rules. Transfer learning provides this.

## 3. RESEARCH DESIGN: AI ACROSS THE PIPELINE

This project deploys AI at five stages: data acquisition, data expansion, causal inference, cross-civilizational transfer, and modern forecasting. Each stage addresses a specific limitation of prior work and produces a standalone methodological contribution.

### 3.1. Computer Vision for Trauma Classification at Scale

**Problem:** The CTDA codes trauma as binary (present/absent) because that is all that can be reliably compiled from heterogeneous published sources. This discards critical information about violence type (weapon, intent, severity) and conflates interpersonal violence with accidental injury.

**Method:** We will produce 3D photogrammetric models of **500 crania** from 10 target sites using video-based smartphone capture (4K video on turntable, frame extraction at 0.5s intervals, reconstruction in Agisoft Metashape). This non-destructive method achieves sub-millimeter resolution at ~$5/specimen and a throughput of 80–100 specimens per day.

On these 3D meshes, we will:

**(a) Build a cranial trauma detection and classification model.** We will adapt mesh-based geometric deep learning architectures (MeshCNN, DiffusionNet) to detect and classify fracture lesions directly on 3D cranial surfaces. The model will output, for each detected lesion: location (mapped to a standardized cranial coordinate system), morphological type (depressed, linear, radiating, comminuted), estimated weapon class (sling stone, mace, club, fall/impact), and healing stage (perimortem, partially remodeled, fully remodeled). Training data will be generated through expert annotation by the PI and Co-PI (both trained osteologists) on 200 crania, with active learning to prioritize annotation of ambiguous cases.

**(b) Test the violence-vs-accident hypothesis computationally.** If interpersonal violence dominates, the learned fracture location distribution should show statistically significant lateralization (left parietal predominance, consistent with right-handed face-to-face attackers) and anterior bias (frontal/facial targeting). If accidental trauma dominates, the distribution should be posterior-biased or uniform. This test can be run as a simple statistical comparison on the model's output classifications — but the 3D model also enables a more powerful test: **simulation of fracture patterns under different causal scenarios** (ballistic impact modeling for projectile weapons vs. gravitational fall modeling), compared to observed distributions.

**(c) Release a public cranial trauma analysis toolkit.** The trained model, annotation protocol, and scanning workflow will be packaged as an open-source tool that any museum or research group with a smartphone can use. This converts cranial trauma analysis from a specialized skill requiring years of training into a scalable, reproducible, globally accessible method. The goal is to enable researchers worldwide to contribute standardized trauma data to a shared database, fundamentally changing the scale at which bioarchaeological violence research can operate.

### 3.2. LLM-Powered Systematic Data Extraction

**Problem:** The CTDA was compiled manually from ~60 publications over five years. We estimate 100–200 additional publications contain usable but uncompiled trauma data from the Andes and other world regions. Manual extraction is the bottleneck preventing database expansion.

**Method:** We will build a semi-automated extraction pipeline using large language models:

**(a) Document processing.** Published papers (PDF) are converted to structured text using document layout analysis (Nougat or marker). Tables, which contain the critical quantitative data, are extracted with table-specific parsing.

**(b) Structured extraction.** An LLM (Claude API) receives each paper with a structured extraction prompt specifying the target schema: site name, coordinates, sample size, trauma counts by sex, perimortem/antemortem breakdown, date range, elevation, cultural affiliation, analyst, and bibliographic reference. The model outputs structured JSON records.

**(c) Confidence scoring and human review.** Each extracted field receives a confidence score based on the model's self-assessment and cross-validation against other extracted fields (e.g., do the sex-specific counts sum to the total?). Records above a confidence threshold are flagged for rapid human verification; records below threshold receive full expert review. We estimate this reduces human review time by 70–80% compared to manual extraction.

**(d) Continuous expansion.** The pipeline is designed to run periodically as new publications appear, maintaining the CTDA as a living database rather than a static compilation. We will establish a protocol for annual updates.

**Target:** Expand the CTDA from 144 to 300+ Andean sites and begin compilation of parallel databases for the Maya lowlands, the US Southwest, and Medieval/Early Modern Europe (for use in Stage 3.4).

### 3.3. Causal Machine Learning for Heterogeneous Treatment Effects

**Problem:** Our published GLMM (Snyder and Haas 2023) tests whether drought predicts violence on average across the study population. But the security-relevant question is not "does drought cause violence on average?" — it is **"for which populations does drought cause violence, and what conditions moderate the effect?"** This is a heterogeneous treatment effects (HTE) problem that conventional regression is poorly suited to address.

**Method:** We will apply **causal forest** methods (Athey and Imbens 2016; Wager and Athey 2018) to the refined CTDA. Causal forests are an extension of random forests designed for causal inference: they estimate the conditional average treatment effect (CATE) of a treatment variable (drought intensity) on an outcome (trauma prevalence) as a function of moderating covariates (political regime, economic diversity, elevation, population density proxies).

This approach has three advantages over our published GLMM:

**(a) Non-parametric interaction detection.** The GLMM requires the researcher to pre-specify which interactions to test (e.g., climate × elevation). Causal forests discover interaction structure from the data, potentially revealing moderating variables we have not hypothesized.

**(b) Subpopulation-specific estimates.** Rather than a single population-average effect, causal forests produce an estimated treatment effect for every observation. We can map these estimates geographically and temporally to identify **which specific combinations of conditions** produce climate-driven violence — a direct input to risk assessment.

**(c) Variable importance for policy targeting.** Causal forests provide variable importance measures indicating which moderators most strongly influence the treatment effect. If political regime ranks above economic diversity, the policy implication is clear: shore up governance. If economic diversity ranks higher, the implication is livelihood diversification. The method lets the data answer the policy question directly.

**Prerequisite:** Causal forests require individual-level or fine-grained temporal data to estimate heterogeneous effects reliably. This is why the radiocarbon dating campaign (Section 3.5) is essential — it converts the CTDA from a site-level dataset with century-scale temporal bins into an individual-level dataset with decadal resolution, providing the variation needed for HTE estimation.

**Validation:** We will validate the causal forest estimates against the known historical sequence. The model should recover, without being told, that: (a) the MH→LIP transition is the primary break point; (b) highland populations are most affected; (c) the Inca reconsolidation suppresses the effect. If it does, we have evidence that the model is capturing genuine causal structure rather than statistical artifacts.

### 3.4. Transfer Learning Across Civilizations

**Problem:** A finding that holds only in the Andes could reflect Andean-specific cultural dynamics rather than general properties of human political organization. The security-relevant claim — that institutional fragility moderates climate-driven violence — requires cross-civilizational validation.

**Method:** We will test whether a model trained on Andean data **transfers** to independent civilizational contexts without retraining. This is the strongest possible test of generality: if the same feature relationships (climate × institutions × economic diversity → violence) predict outcomes in societies that had no contact with the Andes, the underlying dynamics are likely universal.

**Three test civilizations:**

**(a) The Classic Maya (AD 250–900).** The Terminal Classic collapse (AD 800–900) coincided with severe drought (Kennett et al. 2012) and political fragmentation. Bioarchaeological trauma data exists for multiple Maya sites spanning the collapse transition (Scherer 2007; Tiesler and Cucina 2012). Archaeological indicators of political complexity (monumental architecture, inscriptions, polity size) provide institutional proxies.

**(b) The US Southwest (AD 900–1300).** The mid-12th century drought (AD 1130–1180) coincided with the depopulation of Chaco Canyon and increased violence documented in skeletal remains (Kohler et al. 2014; Kuckelman et al. 2002). Tree-ring paleoclimate data provides annual-resolution climate records — higher resolution than any Andean proxy. Political complexity varied from aggregated pueblos to dispersed hamlets.

**(c) Medieval and Early Modern Europe (AD 1000–1700).** The Great Famine (1315–1322), the Black Death (1347–1353), and the Little Ice Age created repeated climate and demographic shocks intersecting with variable state capacity — from the centralized English and French monarchies to the fragmented Holy Roman Empire and stateless regions of Scandinavia and Eastern Europe. Campbell (2016) provides a comprehensive framework; bioarchaeological trauma data is available from cemetery populations across the continent.

**Transfer protocol:**

1. Train the causal forest on Andean data only (Stage 3.3).
2. Construct parallel feature sets for Maya, Southwest, and European contexts: climate proxy values, institutional complexity indicators, economic diversity indices, and trauma prevalence.
3. Apply the Andean-trained model to predict violence outcomes in each test civilization **without retraining.**
4. Evaluate predictive accuracy. If the model transfers (predicts above chance in novel civilizations), the underlying climate-institution-violence dynamics are general. If it fails, we characterize *where* it fails to identify civilization-specific factors.

**Even failure is informative.** If the Andean model predicts Maya collapse-era violence but not Medieval European violence, this reveals which aspects of the climate-violence relationship are universal (perhaps the institutional fragility mechanism) and which are culturally contingent (perhaps the specific economic buffering pathways). This is more useful than a binary "does climate cause violence: yes or no."

### 3.5. Empirical Data Collection (Enabling Infrastructure)

The AI methods above require empirical inputs that do not yet exist at sufficient resolution. This project includes targeted data collection to provide them:

**AMS radiocarbon dating (150 samples).** Individual crania from 10 highland sites spanning the MH→LIP transition, prescreened with FTIR spectroscopy. Integrated into Bayesian chronological models (OxCal) with stratigraphic priors to produce decadal-resolution temporal estimates for ~500–700 individuals. This provides the temporal variation required for causal forest estimation.

**Stable isotope analysis (100 samples).** Carbon and nitrogen isotopes from bone collagen, prepared in parallel with radiocarbon samples. Tests whether dietary stress mediates the climate-violence relationship — a key mechanistic link in the neo-Malthusian model.

**Multi-proxy paleoclimate compilation.** Integration of ice cores (Quelccaya, Huascarán, Sajama), speleothems (Pumacocha, Cascayunga), and lake sediment records into a spatially distributed climate field. For each dated individual, climate values assigned from the nearest high-resolution proxy rather than a single glacier average. Neural network interpolation (kriging or Gaussian process regression) used to generate continuous climate surfaces where proxy coverage is sparse.

**Climate field reconstruction via Gaussian process regression.** Paleoclimate proxies are spatially sparse — a handful of ice cores, speleothems, and lake records distributed across a million square kilometers. We will use Gaussian process (GP) regression to interpolate between proxy locations, producing continuous climate surface estimates with principled uncertainty quantification for any point in the study region at any time in the study window. GP regression is the standard method for spatial interpolation with uncertainty in climate science (Rasmussen and Williams 2006) and has been applied to paleoclimate reconstruction (Tierney et al. 2020). This replaces the current approach (assigning each site the value of the nearest proxy) with a probabilistic climate field that propagates spatial uncertainty into downstream analyses.

### 3.6. From Ancient Data to Modern Risk Assessment

**Problem:** The ultimate policy deliverable is not a historical finding but a **forecasting framework** applicable to modern contexts. Can a model trained on ancient civilizations inform predictions about where climate-driven violence will emerge in the 21st century?

**Method:** This stage is explicitly exploratory and positioned as a proof-of-concept for future work. We will:

**(a) Extract the learned feature relationships** from the cross-civilizational causal forest (Stage 3.4). These take the form: "the treatment effect of drought on violence is strongest when [institutional fragility is high] and [economic diversity is low] and [population density is above X threshold]."

**(b) Map these features onto modern analogs.** Institutional fragility → Fragile States Index (Fund for Peace), World Governance Indicators (World Bank). Economic diversity → economic complexity indices, livelihood diversification data. Climate stress → IPCC AR6 drought projections, SPEI (Standardized Precipitation-Evapotranspiration Index).

**(c) Generate a prospective risk surface** identifying modern regions where the historically validated combination of conditions — climate stress + institutional fragility + economic homogeneity — is most acute. We emphasize that this is not a prediction in the operational sense; it is a historically grounded hypothesis about where climate-driven instability is most likely, intended to complement (not replace) existing intelligence assessments.

**We will not overstate the directness of the ancient-to-modern transfer.** Modern societies differ from ancient ones in critical ways (nuclear weapons, global trade, international institutions, mass communication). The value of the archaeological framework is not that it predicts specific modern conflicts but that it identifies the **structural conditions** — the interaction of climate stress, institutional capacity, and economic flexibility — under which violence becomes probable. These structural conditions are observable in the modern world and can inform where preventive investments are most needed.

## 4. BROADER IMPACTS

### 4.1. Security Relevance

This project directly addresses the NSF SAP program's focus on "security implications of natural hazards and stressors" and "political violence and state stability." It provides:

- A causal framework distinguishing climate-driven from institutionally-driven violence — the central unresolved question in climate security research
- A transferable predictive model validated across independent civilizations — not a single-region correlation
- A proof-of-concept for applying archaeological deep-time evidence to modern risk assessment — a novel methodological contribution to security studies

### 4.2. Methodological Contributions

Every AI component of this project will be released as open-source:

- **CranialTraumaNet**: trained 3D fracture detection and classification model, with scanning protocol and annotation toolkit, usable by any researcher with a smartphone
- **BioArchExtract**: LLM-powered structured data extraction pipeline for bioarchaeological literature, adaptable to other systematic review contexts
- **PaleoCATE**: causal forest implementation for archaeological datasets with temporal uncertainty, adaptable to any context with treatment variables, moderators, and outcomes
- **Expanded CTDA**: the cranial trauma database, expanded to 300+ sites, with individual-level dating and fracture classification, publicly deposited

### 4.3. Civilizational Scope

This project establishes, for the first time, whether the relationship between climate, institutions, and violence is a **general property of human civilization** or a contingent outcome of specific cultural histories. By testing transfer across the Andes, the Maya, the US Southwest, and Medieval Europe — four independent civilizational traditions spanning three continents and 10,000 years — we move beyond regional case studies toward a science of civilizational resilience.

### 4.4. Training

The project supports two graduate students and provides cross-disciplinary training at the intersection of archaeology, machine learning, and security studies — a combination that does not currently exist in any graduate program but is increasingly needed.

## 5. TIMELINE

| Period | Activity |
|--------|----------|
| **Year 1** | Museum permits and access agreements. First collection trip: 3D scanning (250 crania) and radiocarbon sampling at 5 sites. FTIR prescreening. LLM extraction pipeline built and deployed on Andean literature. Paleoclimate proxy compilation and GP climate field reconstruction. Initial expert annotation of training set (100 crania). |
| **Year 2** | Radiocarbon dates received (Batch 1). Bayesian chronological models built. Second collection trip: 3D scanning (250 crania) and sampling at 5 remaining sites. Stable isotope analysis. CranialTraumaNet trained and validated. Causal forest models estimated on refined Andean data. LLM pipeline extended to Maya, Southwest, and European literature. |
| **Year 3** | Radiocarbon dates received (Batch 2). Cross-civilizational transfer learning experiments. Modern risk surface proof-of-concept. All tools packaged and released open-source. Results disseminated through publications (target: 4–5 papers), conference presentations, and policy briefs. Data deposited in public repositories. |

## 6. BUDGET OVERVIEW

| Category | Amount |
|----------|--------|
| AMS radiocarbon dating (150 samples × $350, incl. FTIR) | $52,500 |
| Stable isotope analysis (100 × $20) | $2,000 |
| Travel for museum collection access (3 trips, 2 people) | $45,000 |
| Graduate student support (2 students, 2 years each) | $180,000 |
| Cloud computing (GPU time for model training, GP regression) | $8,000 |
| LLM API costs (extraction pipeline) | $3,000 |
| Peruvian co-PI support and institutional costs | $15,000 |
| Software licenses (Agisoft Metashape) | $500 |
| Equipment (photogrammetry supplies, sample prep) | $2,500 |
| Publication costs (open access, 4–5 papers) | $15,000 |
| Indirect costs (UC Davis negotiated rate) | $175,500 |
| **Total** | **$499,000** |

## 7. RESULTS FROM PRIOR NSF SUPPORT

The PI has not previously received NSF support as PI. The Co-PI (Haas) was supported by NSF BCS-1750536, producing 6 peer-reviewed publications and training 3 graduate students in Andean archaeology and bioarchaeology.

---

## REFERENCES CITED

Athey, S., Imbens, G. (2016). Recursive partitioning for heterogeneous causal effects. *PNAS* 113:7353–7360.

Burke, M.B., et al. (2009). Warming increases the risk of civil war in Africa. *PNAS* 106:20670–20674.

Buhaug, H. (2010). Climate not to blame for African civil wars. *PNAS* 107:16477–16482.

Campbell, B.M.S. (2016). *The Great Transition: Climate, Disease, and Society in the Late-Medieval World.* Cambridge University Press.

Hsiang, S.M., et al. (2013). Quantifying the influence of climate on human conflict. *Science* 341:1235367.

Kennett, D.J., et al. (2012). Development and disintegration of Maya political systems in response to climate change. *Science* 338:788–791.

Kohler, T.A., et al. (2014). A new paleoclimate reconstruction shows climate drove mid-twelfth-century conflict. *American Antiquity* 79:427–439.

Kuckelman, K.A., et al. (2002). Bioarchaeological evidence for prehistoric violence in the central Mesa Verde region. In: *Seeking the Center Place.* University of Utah Press, pp. 109–122.

Rasmussen, C.E., Williams, C.K.I. (2006). *Gaussian Processes for Machine Learning.* MIT Press.

Scherer, A.K. (2007). Population structure of the Classic period Maya. *American Journal of Physical Anthropology* 132:367–380.

Snyder, T.J., Haas, R. (2023). Climate change intensified violence in the south-central Andean highlands from 1.5 to 0.5 ka. *Quaternary Research* 115:109–119.

Snyder, T.J., Haas, R. (2024). Unstructured satellite survey detects up to 20% of archaeological sites in coastal valleys of southern Peru. *PLoS ONE* 19(2):e0292272.

Tierney, J.E., et al. (2020). Past climates inform our future. *Science* 370:eaay3701.

Tiesler, V., Cucina, A. (2012). Where are the warriors? Cranial trauma patterns and conflict among the ancient Maya. In: *The Bioarchaeology of Violence.* University Press of Florida, pp. 160–179.

Wager, S., Athey, S. (2018). Estimation and inference of heterogeneous treatment effects using random forests. *Journal of the American Statistical Association* 113:1228–1242.
