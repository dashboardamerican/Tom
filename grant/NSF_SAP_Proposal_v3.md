# NSF Security and Preparedness (SAP) Program
# Project Description

---

## THE BREAKING POINT: AI-POWERED BIOARCHAEOLOGY AND THE SCIENCE OF CIVILIZATIONAL RESILIENCE

**PI:** Thomas J. Snyder, Department of Anthropology, University of California, Davis
**Co-PI:** Randall Haas, Department of Anthropology, University of Wyoming
**Co-PI:** [Computer Science / ML collaborator — TBD]
**Co-PI:** [Peruvian institutional co-investigator — TBD]
**Requested Amount:** $499,000 over 36 months
**Program:** Security and Preparedness (PD 19-118Y)

---

## 1. WHAT BREAKS A CIVILIZATION?

Civilizations face exogenous shocks — drought, plague, famine, migration pressure, resource depletion. Some absorb the shock and persist. Others fracture into violence. The difference between these outcomes is the most consequential question in security studies, and we cannot currently answer it.

The modern evidence is contradictory and inconclusive. Decades of quantitative conflict research have failed to establish reliable predictors of when environmental or economic stress translates into political violence (Burke et al. 2009; Buhaug 2010; Hsiang et al. 2013). The data is too short, the confounds too numerous, and the cases too entangled with globalization, colonial legacies, and great-power dynamics to isolate the mechanisms that matter.

**This project takes a different approach.** We use the deep archaeological record — where civilizations rose, endured shocks, and either persisted or broke — as a training ground for understanding institutional resilience and failure. And we deploy AI methods that have never been applied to bioarchaeological data to do it at a scale and precision that was previously impossible.

The result is a new science: **computational bioarchaeology applied to civilizational resilience.** The question is not whether droughts or famines cause violence — they sometimes do and sometimes don't. The question is: **what determines whether a civilization's institutions hold or break under pressure?** The answer has immediate implications for every fragile state facing compound stress today.

## 2. THE OPPORTUNITY: A THOUSAND-YEAR STRESS TEST

### 2.1. Why the Andes?

The pre-contact Andes (ca. AD 200–1530) provide what modern data cannot: a **controlled natural experiment in civilizational stress response** spanning a millennium, free of modern confounds.

Between AD 500 and 1530, Andean civilizations experienced:

**Sustained exogenous pressure.** The Medieval Climate Anomaly (MCA, ca. AD 950–1300) imposed severe, prolonged drought across the south-central Andes — one of the most extreme environmental stressors documented in the Holocene record of the Americas. This was not a single event but a centuries-long pressure campaign against every institution, economy, and community in the region.

**Institutional cycling across the full spectrum.** The same populations lived under three radically different governance regimes within 500 years:
- **Wari and Tiwanaku states (ca. AD 500–1000):** Centralized redistribution, administrative hierarchy, inter-regional coordination, monopoly on organized violence. These were the first states in the Andes — complex institutions managing millions of people across thousands of kilometers.
- **Late Intermediate Period (ca. AD 1000–1400):** Complete institutional collapse. No supra-community governance. Balkanization into hundreds of competing local polities. Hilltop fortifications proliferated across the highlands.
- **Inca Empire (ca. AD 1400–1530):** Institutional reconsolidation. Centralized authority re-established through road networks, state granaries (*qollqa*), population resettlement (*mitmaq*), and administrative hierarchy.

**Variable economic resilience.** The Andean cordillera creates dramatic ecological stratification within short horizontal distances. Highland communities (>3,500 m) depended on rain-fed agriculture with few alternatives — a single-mode economy brittle under stress. Coastal communities accessed marine fisheries, irrigation agriculture, fog-pasture ecosystems, and multi-altitude trade networks — a diversified economy with built-in redundancy.

**Directly measurable violence.** Interpersonal violence is preserved in the skeletal record as cranial trauma — fractures, depressions, and perimortem injuries on human crania. The Andes' exceptional arid preservation has produced thousands of observable remains spanning the full temporal and geographic range of the study.

This combination — shared exogenous shock, institutional variation, economic variation, and a direct violence measure — does not exist in any modern dataset. It is the closest thing in the human record to a laboratory experiment on civilizational resilience.

### 2.2. What the Preliminary Data Shows

Over the past five years, we have built the **Cranial Trauma Database of the Andes (CTDA)**: 144 sites, ~8,000 adult crania, spanning ~10,000 years (Snyder and Arkush, in review). The patterns are striking:

| Regime | Period | Trauma Rate | Institutional State |
|--------|--------|-------------|-------------------|
| Wari/Tiwanaku | AD 500–1000 | 17.8% | States intact |
| Post-collapse (LIP) | AD 1000–1400 | 28.2% | No governance |
| Inca | AD 1400–1530 | 13.6% | State reconsolidated |

Violence tracks **institutional presence or absence** more closely than it tracks any environmental variable. The drought began before the states collapsed, but violence didn't spike until after. The Inca restored order before the environment fully recovered.

Our published GLMM (Snyder and Haas 2023, *Quaternary Research*) showed that drought predicts violence in highland contexts (2.4x increase in odds per 10 cm decrease in ice accumulation). But this analysis cannot distinguish whether drought drove violence directly (through resource scarcity) or indirectly (by breaking the institutions that managed resource distribution). **That distinction is the central question of this project — and resolving it requires methods that did not exist in bioarchaeology until now.**

## 3. THE AI REVOLUTION IN BIOARCHAEOLOGY

Bioarchaeology has been a slow science — one expert, one skeleton, one paper at a time. The CTDA took five years to compile by hand from 60 publications. Fracture analysis requires years of osteological training. Dating requires expensive, destructive laboratory work. Statistical analysis is limited to methods that tolerate coarse temporal bins and binary outcome variables.

**AI changes every part of this.** This project demonstrates what becomes possible when machine learning, computer vision, large language models, and causal inference methods are applied to the richest bioarchaeological dataset ever compiled for a single world region. The result is not incremental improvement — it is a phase transition in what bioarchaeology can do.

### 3.1. Computer Vision: Seeing What Experts See, at Machine Scale

**The bottleneck:** Classifying cranial trauma requires an expert osteologist to physically examine each skull, identify lesions, assess morphology, and record observations — a process that takes 15–30 minutes per specimen. At this rate, processing the existing museum collections of the Andes would take decades.

**The breakthrough:** We will train a geometric deep learning model (DiffusionNet architecture, operating on 3D mesh surfaces) to detect, locate, and classify cranial fractures directly from photogrammetric 3D scans. The model will output:

- **Fracture location** mapped to a standardized cranial coordinate system — enabling population-level spatial analysis of fracture distributions
- **Morphological classification** (depressed circular, depressed ovoid, linear, radiating, comminuted) — indicative of weapon type and mechanism
- **Healing stage** (perimortem, partially remodeled, fully remodeled) — distinguishing lethal from survivable violence
- **Confidence score** — flagging ambiguous cases for expert review

**Training data:** 200 expert-annotated crania from the 10 target sites (annotated by the PI and Co-PI, both trained osteologists). Active learning will prioritize annotation of cases where the model is least certain, maximizing information gain per annotation hour.

**The violence-vs-accident test:** The model's output enables a statistical test previously impossible at scale. Interpersonal violence produces a characteristic spatial signature: predominance of frontal and left parietal fractures (face-to-face combat, right-handed attackers), depressed circular morphology (sling stones, maces). Accidental falls produce posterior-biased, morphologically distinct fractures. Running this test across 500 crania, stratified by time period and elevation, will determine whether the highland trauma spike represents violence or occupational hazard — resolving the most persistent alternative explanation for the Andean data.

**Scanning method:** Video-based smartphone photogrammetry. 4K video captured on a turntable, frames extracted at 0.5-second intervals, 3D mesh reconstructed in Agisoft Metashape. Cost: ~$5/specimen. Throughput: 80–100 specimens/day. This is not a concession to budget constraints — it is a deliberate design choice. By demonstrating that publication-quality 3D trauma analysis can be done with a phone, we make the method globally accessible.

**Open-source deliverable: CranialTraumaNet.** The trained model, scanning protocol, annotation schema, and analysis toolkit will be released as a public resource. Any researcher with a smartphone and a museum collection can contribute standardized trauma data. This converts bioarchaeological violence research from a cottage industry into a scalable, collaborative, global enterprise.

### 3.2. Large Language Models: Unlocking the Literature

**The bottleneck:** The bioarchaeological literature contains thousands of site reports, dissertations, and journal articles with quantitative trauma data buried in tables and text. Manual extraction — reading each paper, locating relevant data, transcribing into a database — is the rate-limiting step in meta-analytic research.

**The breakthrough:** We will build an automated extraction pipeline using large language models to convert unstructured publications into structured database records.

**Pipeline architecture:**
1. **Document ingestion.** PDFs processed through layout-aware extraction (Nougat/marker) with specialized table parsing.
2. **Structured extraction.** LLM receives full paper text with a schema-enforced prompt specifying target fields: site name, coordinates, sample size, trauma counts by sex and type, date range, elevation, cultural affiliation, analyst, bibliographic reference.
3. **Cross-validation and confidence scoring.** Extracted fields are checked for internal consistency (do sex-specific counts sum to total? are coordinates in the correct hemisphere? does the date range match the stated period?). Inconsistencies trigger flagging for human review.
4. **Expert verification.** All records undergo human review before database incorporation — rapid verification for high-confidence extractions, full review for flagged records.

**Impact on scale:** We estimate this pipeline will reduce per-paper extraction time from ~2 hours (manual) to ~15 minutes (review only), enabling expansion of the CTDA from 144 to 300+ Andean sites within the project period. More importantly, it enables parallel compilation of **comparison databases for the Maya, the US Southwest, and Medieval Europe** — the datasets required for cross-civilizational transfer testing (Section 3.4).

**Open-source deliverable: BioArchExtract.** The extraction pipeline, prompt templates, and validation logic will be released for community use, enabling any systematic review in bioarchaeology to leverage the same infrastructure.

### 3.3. Causal Machine Learning: Finding the Breaking Point

**The bottleneck:** Conventional statistical methods (GLMM, logistic regression) test pre-specified hypotheses about average effects. They cannot discover complex, non-linear interaction structures or identify the specific combinations of conditions under which exogenous stress produces violence. They answer "does X predict Y on average?" — not "for whom, when, and under what conditions does X cause Y?"

**The breakthrough:** We will apply **causal forest** methods (Athey and Imbens 2016; Wager and Athey 2018) — a class of machine learning algorithms designed for heterogeneous treatment effect estimation — to the refined CTDA.

**What causal forests do:** They estimate the conditional average treatment effect (CATE) of an exogenous stressor (drought intensity) on an outcome (violence) as a function of moderating variables (institutional regime, economic diversity, elevation, population density). Unlike regression, they:

- **Discover interaction structure** from data rather than requiring pre-specification — potentially revealing moderating variables we have not hypothesized
- **Produce subpopulation-specific effect estimates** — identifying which combinations of conditions make institutions break under stress
- **Rank moderating variables by importance** — directly answering the question "what matters more for resilience: institutional capacity or economic diversity?"

**The central test:** If the causal forest finds that institutional regime is the dominant moderator — that drought produces violence primarily in the absence of state governance and is suppressed in its presence — this supports the institutional resilience model over the resource scarcity model. If economic diversity dominates, the resilience story is economic. If both interact, the story is compound. **The method lets the data answer the policy question without the researcher pre-specifying the answer.**

**Validation:** The model should recover, without being told, the known historical sequence: that the MH→LIP transition is the primary break point, that highland populations with single-mode economies are most affected, and that Inca reconsolidation suppresses the effect. These are known facts that the model must rediscover as a minimum validity check.

**Prerequisite: temporal resolution.** Causal forests require sufficient variation in both treatment and moderators to estimate heterogeneous effects. This is why the radiocarbon dating campaign (Section 3.5) is essential — it converts century-scale temporal bins into decadal-resolution individual-level data, providing the variation the method demands.

### 3.4. Transfer Learning: Is Civilizational Fragility Universal?

**The question:** Do the conditions that break one civilization predict the breaking of others?

**The test:** Train the causal forest on Andean data only. Then apply it — without retraining — to three independent civilizational traditions:

**(a) The Classic Maya (AD 250–900).** Terminal Classic collapse coincided with severe drought and political fragmentation. Bioarchaeological trauma data and institutional complexity indicators exist for multiple sites spanning the collapse transition.

**(b) The US Southwest (AD 900–1300).** Mid-12th-century drought coincided with Chaco Canyon depopulation and increased skeletal violence. Tree-ring paleoclimate data provides annual-resolution environmental records — higher resolution than any Andean proxy.

**(c) Medieval and Early Modern Europe (AD 1000–1700).** The Great Famine, Black Death, and Little Ice Age created repeated shocks intersecting with variable state capacity across the continent.

**What success looks like:** If a model trained on Andean institutional collapse correctly predicts violence outcomes during Maya, Puebloan, and European institutional crises — without ever seeing those data — then institutional fragility under exogenous stress is not an Andean phenomenon. It is a **general property of human civilization.** The conditions that break a state are the same whether the state is Wari, Classic Maya, Chacoan, or Carolingian.

**What failure reveals:** If the model transfers to some civilizations but not others, the failure pattern identifies which aspects of resilience are universal and which are culturally specific — equally valuable for understanding the limits of generalizable security frameworks.

### 3.5. Empirical Data Collection (Enabling Infrastructure)

The AI methods above require empirical inputs at higher resolution than currently exists. The project includes targeted, cost-efficient data collection:

**AMS radiocarbon dating (150 samples).** Individual crania from 10 highland sites spanning the MH→LIP transition, prescreened with FTIR spectroscopy. Integrated into Bayesian chronological models (OxCal) with stratigraphic priors. Yield: decadal-resolution temporal estimates for ~500–700 individuals at ~$350/direct date.

**Stable isotope analysis (100 samples).** Carbon and nitrogen isotopes from bone collagen prepared in parallel with radiocarbon samples. Tests whether nutritional stress mediates the stress-violence relationship — distinguishing institutional breakdown from resource depletion as the proximate cause.

**Multi-proxy environmental reconstruction.** Integration of ice cores, speleothems, and lake sediment records into a spatially distributed environmental field via Gaussian process regression — replacing single-proxy point estimates with continuous probabilistic surfaces with principled uncertainty quantification.

## 4. DELIVERABLES AND SECURITY RELEVANCE

### 4.1. For Security Analysts

A **historically validated risk framework** identifying the structural conditions under which exogenous stress produces political violence. The framework specifies:
- Which institutional characteristics predict resilience vs. fragility under stress
- Whether economic diversification independently buffers against stress-driven violence
- Whether these relationships are civilizationally universal or culturally specific

This is directly applicable to modern fragile-state assessment. The Fragile States Index, World Governance Indicators, and economic complexity data provide modern analogs to the archaeological variables. A proof-of-concept modern risk surface will be produced as an exploratory deliverable.

### 4.2. For Bioarchaeology

A **phase transition in method.** CranialTraumaNet demonstrates that 3D trauma analysis can be done with a smartphone at 100 specimens/day. BioArchExtract demonstrates that systematic literature review can be accelerated 10x with LLMs. Together, they transform bioarchaeology from a field limited by expert bottlenecks into one capable of operating at the scale of the questions it asks. These tools will be released open-source and are applicable to any region with preserved skeletal remains.

### 4.3. For Civilizational Science

The first empirical test of whether **institutional fragility under exogenous stress follows universal dynamics** across independent civilizations. If the Andean-trained model transfers to the Maya, the Southwest, and Medieval Europe, this establishes a new field: the computational science of civilizational resilience — grounded in data, powered by AI, and spanning the full depth of human history.

### 4.4. Open-Source Tools and Data

| Deliverable | Description |
|-------------|-------------|
| **CranialTraumaNet** | Trained 3D fracture detection/classification model + scanning protocol + annotation toolkit |
| **BioArchExtract** | LLM-powered structured data extraction pipeline for bioarchaeological literature |
| **PaleoCATE** | Causal forest implementation for archaeological datasets with temporal uncertainty |
| **Expanded CTDA** | 300+ Andean sites with individual-level dating and fracture classification |
| **Cross-Civilizational Violence Database** | Parallel trauma compilations for Maya, Southwest, and European contexts |

## 5. TIMELINE

| Period | Activity |
|--------|----------|
| **Year 1** | Museum permits and access agreements. First collection trip: 3D scanning (250 crania) and radiocarbon sampling at 5 sites. FTIR prescreening. BioArchExtract pipeline built and deployed. Paleoclimate compilation and GP reconstruction. Initial CranialTraumaNet training set annotated (100 crania). |
| **Year 2** | Radiocarbon dates (Batch 1). Bayesian chronological models. Second collection trip: scanning and sampling at 5 remaining sites. Stable isotope analysis. CranialTraumaNet trained and validated. Causal forest models estimated on refined Andean data. BioArchExtract extended to Maya, Southwest, and European literature. |
| **Year 3** | Radiocarbon dates (Batch 2). Cross-civilizational transfer experiments. Modern risk surface proof-of-concept. All tools packaged and released open-source. Publications (4–5 papers), conference presentations, policy briefs. All data deposited in public repositories. |

## 6. BUDGET OVERVIEW

| Category | Amount |
|----------|--------|
| AMS radiocarbon dating (150 × $350, incl. FTIR) | $52,500 |
| Stable isotope analysis (100 × $20) | $2,000 |
| Travel (3 trips, PI + graduate student) | $45,000 |
| Graduate students (2 students, 2 years each) | $180,000 |
| Cloud computing (GPU for model training, GP regression) | $8,000 |
| LLM API costs | $3,000 |
| Peruvian co-PI support | $15,000 |
| Software and equipment | $3,000 |
| Publication costs (4–5 papers) | $15,000 |
| Indirect costs | $175,500 |
| **Total** | **$499,000** |

## 7. RESULTS FROM PRIOR NSF SUPPORT

The PI has not previously received NSF support as PI. Co-PI Haas was supported by NSF BCS-1750536, producing 6 peer-reviewed publications and training 3 graduate students.

---

## REFERENCES CITED

Athey, S., Imbens, G. (2016). Recursive partitioning for heterogeneous causal effects. *PNAS* 113:7353–7360.

Burke, M.B., et al. (2009). Warming increases the risk of civil war in Africa. *PNAS* 106:20670–20674.

Buhaug, H. (2010). Climate not to blame for African civil wars. *PNAS* 107:16477–16482.

Campbell, B.M.S. (2016). *The Great Transition: Climate, Disease, and Society in the Late-Medieval World.* Cambridge University Press.

Hsiang, S.M., et al. (2013). Quantifying the influence of climate on human conflict. *Science* 341:1235367.

Kennett, D.J., et al. (2012). Development and disintegration of Maya political systems in response to climate change. *Science* 338:788–791.

Kohler, T.A., et al. (2014). A new paleoclimate reconstruction shows climate drove mid-twelfth-century conflict. *American Antiquity* 79:427–439.

Rasmussen, C.E., Williams, C.K.I. (2006). *Gaussian Processes for Machine Learning.* MIT Press.

Snyder, T.J., Haas, R. (2023). Climate change intensified violence in the south-central Andean highlands from 1.5 to 0.5 ka. *Quaternary Research* 115:109–119.

Snyder, T.J., Haas, R. (2024). Unstructured satellite survey detects up to 20% of archaeological sites in coastal valleys of southern Peru. *PLoS ONE* 19(2):e0292272.

Tierney, J.E., et al. (2020). Past climates inform our future. *Science* 370:eaay3701.

Wager, S., Athey, S. (2018). Estimation and inference of heterogeneous treatment effects using random forests. *JASA* 113:1228–1242.
