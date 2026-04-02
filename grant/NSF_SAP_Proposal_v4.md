# NSF Security and Preparedness (SAP) Program
# Project Description

---

## THE BREAKING POINT: A GLOBAL AI PLATFORM FOR UNDERSTANDING WHEN CIVILIZATIONS TURN VIOLENT

**PI:** Thomas J. Snyder, Department of Anthropology, New York University
**Co-PI:** Randall Haas, Department of Anthropology, University of Wyoming
**Co-PI:** [ML/Computer Science collaborator — TBD]
**Co-PI:** [Peruvian institutional co-investigator — TBD]
**Requested Amount:** $499,000 over 36 months
**Program:** Security and Preparedness (PD 19-118Y)

---

## 1. THE PROBLEM AND THE OPPORTUNITY

Every year, the National Intelligence Council, the Department of Defense, and the World Bank attempt to forecast where environmental stress, institutional fragility, and political violence will converge. Every year, they get it mostly wrong. The models are trained on 30-70 years of modern data contaminated by colonial legacies, arms markets, and great-power interference. They disagree on whether environmental stress causes violence at all (Burke et al. 2009; Buhaug 2010; Hsiang et al. 2013), let alone where and when.

Meanwhile, the answer is sitting in museum collections around the world.

Human civilizations have been subjected to environmental shocks, institutional crises, and resource depletion for 10,000 years. The outcomes are recorded — directly, physically, unambiguously — in the skulls of the people who lived through them. A depressed fracture on a cranium is not a proxy for violence. It *is* violence. And the skeletal record preserves millions of these observations across every continent, every millennium, and every form of political organization humans have ever attempted.

**This data has never been unified, standardized, or analyzed at scale.** It sits in museum drawers and published tables — fragmented by region, language, institution, and academic discipline. No global database of human violence exists. No common classification standard exists. No computational infrastructure exists to extract, link, and model this data across civilizational traditions.

**This project builds that infrastructure.** We propose the first AI-powered global platform for the systematic study of violence across human history — and we use it to answer the most consequential question in security studies: **what determines whether a civilization's institutions hold or break under pressure?**

The Andes are the proving ground. The platform is the product.

## 2. WHAT WE BUILD

### 2.1. The Global Violence Archive (GVA)

The core deliverable is an open, continuously expanding database of interpersonal violence across human history, built on three AI systems:

**BioArchExtract: Literature Mining at Scale.** A large language model pipeline that reads bioarchaeological publications — in any language, from any region, in any format — and extracts structured violence data: site name, coordinates, sample size, trauma counts by sex and type, date range, political context, analyst, and source. The pipeline processes PDFs through layout-aware extraction, applies schema-enforced prompts for structured output, cross-validates extracted fields for internal consistency, and flags low-confidence records for human review.

We have built and tested a prototype on the Andean literature. The production system will process the global bioarchaeological corpus — estimated at 2,000-5,000 publications containing usable violence data across the Americas, Europe, Asia, Africa, and Oceania. The output is a living database that updates as new work is published.

**Seed data.** The PI and Co-PI Arkush have compiled the **Cranial Trauma Database of the Andes (CTDA)**: 155+ sites, 8,607 adults, 169 publications, spanning 10,000 years (Snyder and Arkush 2024, *PNAS*). This is the largest violence database for any world region. It serves as the training and validation corpus for BioArchExtract — we know the correct answers for the Andean literature, so we can measure extraction accuracy before scaling globally.

**CranialTraumaNet: Computer Vision for Violence Classification.** A geometric deep learning model that detects, locates, and classifies cranial fractures from photographs or 3D scans. The model outputs fracture location (mapped to a standardized cranial coordinate system), morphological type (depressed, linear, radiating), estimated mechanism (weapon vs. fall), and healing stage (perimortem vs. healed).

**The critical design decision: the model works on photographs, not just 3D scans.** Museum collections worldwide already have catalog photographs of their skeletal holdings — taken for inventory, not research. These existing images contain fracture information that has never been extracted. CranialTraumaNet is trained to classify from 2D images as well as 3D meshes, making it usable on the millions of catalog photos that already exist in institutional databases. Any museum with a camera can contribute.

Training data: 200 expert-annotated crania from Andean collections (annotated by the PI, a trained osteologist), augmented with published photographs from the bioarchaeological literature where fracture location is documented.

**PaleoLink: Cross-Database Record Matching.** The third system solves a problem unique to bioarchaeology: the same individual skeleton may appear in multiple publications (a trauma study, an isotope study, a demographic study) under different catalog numbers, different transliterations of the site name, and different ID schemes. PaleoLink uses a combination of fuzzy string matching, coordinate proximity, and contextual embeddings to identify when records across different databases refer to the same site or individual. This enables, for the first time, linking published isotope data to published trauma data to published radiocarbon dates for the same individuals — without anyone collecting new samples.

### 2.2. Existing Data Mining (Before Any New Collection)

Before visiting a single museum or drilling a single sample, we mine every existing observation:

**Published radiocarbon dates.** Hundreds of dates from Andean archaeological sites exist in published site reports and supplementary materials. BioArchExtract compiles them into a unified chronological database. Fed into Bayesian chronological models (OxCal) with stratigraphic relationships from excavation reports, these existing dates can tighten temporal resolution for many CTDA sites from centuries to decades — without new lab work.

**Published isotope data.** Carbon, nitrogen, oxygen, and strontium isotope values for hundreds of Andean individuals exist in published tables (Tung, Knudson, Turner, Scaffidi, Fehren-Schmitz, and others). PaleoLink matches these to CTDA records where the same individuals or sites appear in both datasets. This creates the first linked violence-diet-mobility dataset for the Andes — testing whether trauma victims show dietary stress or non-local origins — from existing data.

**Existing photographs and 3D scans.** We will contact the 15 institutions holding key CTDA collections and request access to catalog photographs and any existing 3D/CT scans produced for other research purposes (morphometric studies, ancient DNA projects, paleopathology). CranialTraumaNet runs on these existing images to extract fracture location data at scale without museum visits.

**Settlement survey data and fortification records.** Published archaeological survey data (site counts, sizes, fortification presence) is extracted by BioArchExtract and spatially matched to CTDA sites. This links violence data to population density estimates and defensive architecture — testing whether fortified communities have higher trauma rates and whether population pressure predicts violence independent of environmental stress.

**Paleoclimate proxy records.** Published ice core, speleothem, and lake sediment data from NOAA and PANGAEA archives is compiled into a spatially distributed environmental field via Gaussian process regression. Each CTDA site receives a probabilistic environmental estimate with principled uncertainty — replacing the single-glacier point estimate used in prior work.

### 2.3. Targeted New Observation (Gap-Filling Only)

After the AI pipeline reveals what can be learned from existing data, we make targeted new observations to fill specific gaps:

**3D scanning of ambiguous cases.** CranialTraumaNet's confidence scores on catalog photos identify specimens where classification is uncertain. Museum visits target these specimens specifically — high-resolution video-based photogrammetry (smartphone on turntable, ~100 specimens/day) for cases that require it. Estimated scope: 150-200 specimens across 1-2 trips, down from the 500-1,000 that would be needed without prior remote triage.

**Radiocarbon dating of critical individuals.** After compiling existing dates and building Bayesian chronological models, we identify sites where temporal resolution remains insufficient to separate institutional collapse from environmental stress. We date 50-75 individual crania from these sites only — FTIR-prescreened for collagen preservation — at ~$350/sample. This is half the sampling scope of a conventional campaign because existing dates fill many gaps.

**Stable isotope analysis of linked individuals.** After PaleoLink identifies which trauma-coded individuals already have published isotope data, we sample the remainder — estimated 50-75 individuals where the linkage test (are trauma victims nutritionally stressed or non-local?) cannot be answered from existing data. Collagen extraction runs in parallel with radiocarbon sample prep.

**Post-cranial trauma recording.** During the 1-2 targeted museum visits, we record post-cranial fractures (forearm, rib, hand, tibia) on the same individuals being scanned for cranial trauma. This data has never been compiled for the Andes at any scale. It provides the critical control test: if cranial + forearm trauma correlate with environmental stress but tibial fractures don't, the violence interpretation is confirmed. If everything correlates, accidental injury is a confounder.

## 3. WHAT WE ASK

### 3.1. The Central Question

**What determines whether a civilization's institutions hold or break under exogenous pressure — and is the answer universal?**

We operationalize this as four testable hypotheses:

**H1 (Neo-Malthusian):** Violence covaries with environmental stress at decadal resolution regardless of institutional context.

**H2 (Institutional):** Violence increases only after institutional collapse, not during environmental stress under intact governance. If institutional fragility is the proximate cause, stress during the Middle Horizon (with Wari/Tiwanaku states intact) should not produce violence spikes; stress during the LIP (without governance) should.

**H3 (Gendered institutional buffering):** Building on our finding that states dramatically reduce lethal violence for females but not males (Snyder and Arkush 2024), we test whether institutional collapse reverses this protection — whether women become disproportionately more vulnerable when institutions fail.

**H4 (Universality):** The conditions that predict violence in the Andes (environmental stress × institutional fragility × low economic diversity) predict violence in independent civilizational traditions (Maya, US Southwest, Medieval Europe) — tested via transfer learning on a model trained only on Andean data.

### 3.2. Analytical Methods

**Causal forests** (Athey and Imbens 2016; Wager and Athey 2018) estimate heterogeneous treatment effects of environmental stress on violence, conditioned on institutional regime, economic diversity, elevation, sex, and population density. Unlike the PI's published GLMMs (Snyder and Haas 2023) and Bayesian multinomial models (Snyder and Arkush 2024), causal forests discover interaction structure from data rather than requiring pre-specification — potentially revealing moderating variables we have not hypothesized.

**Cross-civilizational transfer.** The causal forest trained on Andean data is applied — without retraining — to parallel datasets compiled for the Classic Maya collapse (AD 800-900), the US Southwest drought sequence (AD 1100-1300), and Medieval European crises (AD 1000-1700). If the model transfers, the underlying dynamics are civilizationally universal. If it fails, the failure pattern identifies what is culturally contingent.

**Gaussian path analysis** extends the PI's work (Snyder, Grote, and Schach, in review at *Science Advances*) connecting environmental variability to metabolic stress. We add violence as a downstream variable and institutional regime as a moderator, testing the full causal chain: environmental stress → metabolic stress → violence, moderated by institutional capacity.

## 4. WHY THIS IS DIFFERENT

Previous approaches study violence one region, one site, one paper at a time. The PI has published four such papers. They are good papers. They are not sufficient.

**The field doesn't need another regional case study. It needs infrastructure.**

The Global Violence Archive and its three AI components (BioArchExtract, CranialTraumaNet, PaleoLink) transform bioarchaeological violence research from a cottage industry into a scalable, collaborative, global enterprise. They do for violence research what:
- GenBank did for genomics — created a shared, open, continuously growing resource
- The Sloan Digital Sky Survey did for astronomy — enabled population-level questions on data no individual researcher could collect
- ImageNet did for computer vision — provided the benchmark dataset that catalyzed a field

The platform outlasts any single grant cycle. Once released, it grows through community contribution. Any researcher with museum access and a camera can add data. Any scholar with a question about violence in human history can query it. The PI becomes the steward of the field's central resource — not just another contributor to it.

## 5. PRIOR WORK

The PI has built the empirical and methodological foundation for this project:

- **The Cranial Trauma Database of the Andes (CTDA):** 155+ sites, 8,607 adults, 169 publications — the largest compiled violence database for any world region (Snyder and Arkush 2024, *PNAS*)
- **Climate-violence correlation:** 2.4x increase in violence odds per 10 cm decrease in ice accumulation in highland contexts, no effect on coast (Snyder and Haas 2023, *Quaternary Research*)
- **Gendered institutional buffering:** States dramatically reduce female perimortem trauma; male violence is constant across political organization types. First large-scale quantitative test of gender × political complexity × violence (Snyder and Arkush 2024, *PNAS*)
- **Metabolic stress pathway:** Gaussian path analysis connecting precipitation variability to fertility and metabolic stress over 5 millennia (Snyder, Grote, and Schach, in review, *Science Advances*)
- **Remote sensing methods:** Correction factors for satellite archaeological survey — experienced surveyors detect up to 20% of known sites (Snyder and Haas 2024, *PLoS ONE*)
- **Isotopic expertise:** Stable isotope analysis of infant/maternal diet at Conchopata, Wari heartland (Tung, Whittemore, and Snyder 2024, *Chungará*)
- **3D modeling experience:** Evaluation of 3D cranial models for osteological assessment (Kuzminsky and Snyder 2020, *Int J Osteoarchaeology*)
- **Statistical methods:** Progression from frequentist GLMM (2023) to Bayesian HMC multinomial logit (2024) to Gaussian path analysis (in review) — demonstrating capacity to adopt advanced quantitative methods
- **New geographic expansion:** Ongoing work on trauma and climate change over 3,000 years in the Lambayeque Valley Complex, north coast Peru (presented PPA 2025)

## 6. DELIVERABLES

### Open-Source Tools
| Tool | Function |
|------|----------|
| **BioArchExtract** | LLM pipeline for extracting structured violence data from bioarchaeological publications in any language |
| **CranialTraumaNet** | CV model for fracture detection/location/classification from photographs or 3D scans |
| **PaleoLink** | Cross-database record matcher linking trauma, isotope, dating, and settlement data for the same individuals/sites |
| **PaleoCATE** | Causal forest implementation for archaeological datasets with temporal uncertainty |

### Data Products
| Dataset | Contents |
|---------|----------|
| **Global Violence Archive v1.0** | Expanded CTDA (300+ Andean sites) + initial compilations for Maya, Southwest, Europe |
| **Andean Radiocarbon Compilation** | All published 14C dates from CTDA sites, integrated into Bayesian chronological models |
| **Andean Isotope Compilation** | All published stable isotope values linked to CTDA records via PaleoLink |
| **Multi-proxy Andean Climate Field** | GP-interpolated continuous environmental surfaces with uncertainty |

### Publications (Target)
1. Platform paper: The Global Violence Archive and AI-powered bioarchaeology (*Journal of Archaeological Method and Theory* or *PNAS*)
2. Drought vs. institutional collapse: causal forest analysis with refined chronology (*Science* or *Nature Human Behaviour*)
3. Gendered violence during institutional transitions (*American Journal of Biological Anthropology*)
4. Cross-civilizational transfer: do the conditions that break one civilization predict the breaking of others? (*PNAS* or *Science Advances*)
5. Methods paper: CranialTraumaNet validation and benchmark (*Journal of Archaeological Science*)

### Policy Products
- Policy brief for the National Intelligence Council / Global Trends series
- Proof-of-concept modern risk surface mapping historically validated fragility conditions onto current state indicators

## 7. TIMELINE

| Period | Activity |
|--------|----------|
| **Months 1-6** | BioArchExtract deployed on Andean literature (validation against known CTDA). Radiocarbon date and isotope compilation from published sources. PaleoLink development and testing. Requests to 15 institutions for catalog photos and existing scans. Paleoclimate proxy compilation. |
| **Months 7-12** | BioArchExtract expanded to Maya, Southwest, and European literature. CranialTraumaNet training on expert-annotated crania + existing photos. Bayesian chronological models from compiled dates. First linked violence-isotope analyses from existing data. Gap analysis identifies targets for museum visits. |
| **Months 13-18** | Museum trip 1: targeted 3D scanning, post-cranial recording, radiocarbon/isotope sampling at highest-priority sites. CranialTraumaNet validation. Causal forest models on refined Andean data. |
| **Months 19-24** | Lab results from Batch 1 samples. Museum trip 2 (if gap analysis warrants). Cross-civilizational transfer experiments begin. Platform paper submitted. |
| **Months 25-30** | Full statistical modeling (H1-H4). Cross-civilizational results. Modern risk surface proof-of-concept. |
| **Months 31-36** | All tools packaged and released open-source. GVA v1.0 deposited. Remaining papers submitted. Policy brief. Conference dissemination. |

## 8. BUDGET

| Category | Amount |
|----------|--------|
| Radiocarbon dating (75 samples × $350, incl. FTIR) | $26,250 |
| Stable isotope analysis (75 × $20) | $1,500 |
| Travel (1-2 targeted museum trips) | $25,000 |
| Graduate students (2 students, 2 years each) | $180,000 |
| Cloud computing (GPU, LLM API, GP regression) | $12,000 |
| Co-PI support (Peruvian institution) | $15,000 |
| Software and equipment | $3,000 |
| Publication costs (5 papers, open access) | $18,000 |
| Data sharing and collaboration agreements | $5,000 |
| Indirect costs (NYU negotiated rate) | $213,250 |
| **Total** | **$499,000** |

## 9. BROADER IMPACTS

### Security Relevance
This project directly addresses the SAP program's focus on "security implications of natural hazards and stressors" and "political violence and state stability." It delivers a historically validated framework identifying the structural conditions under which exogenous stress produces violence — applicable to modern fragile-state assessment via mapping onto the Fragile States Index, World Governance Indicators, and economic complexity data.

### Methodological Revolution
The four open-source tools transform bioarchaeology from a field constrained by expert bottlenecks and manual data compilation into one capable of operating at the scale of its questions. BioArchExtract alone could expand the published violence literature from isolated datasets into a unified global resource within 2-3 years of community adoption.

### Civilizational Science
This project establishes, for the first time, whether institutional fragility under exogenous stress follows universal dynamics across independent civilizations — the foundational question for a science of civilizational resilience grounded in data rather than theory.

### Training
Two graduate students receive cross-disciplinary training in bioarchaeology, machine learning, and security studies. The Peruvian co-PI and students are full intellectual partners with co-authorship on all publications.

## 10. RESULTS FROM PRIOR NSF SUPPORT

The PI received NSF Doctoral Dissertation Research Improvement Grant (2024, $25,852) supporting dissertation research on quantitative approaches to bioarchaeology of climate and social change in the Andes, producing the methodological framework and preliminary results that underpin this proposal.

---

## REFERENCES CITED

Athey, S., Imbens, G. (2016). Recursive partitioning for heterogeneous causal effects. *PNAS* 113:7353-7360.

Burke, M.B., et al. (2009). Warming increases the risk of civil war in Africa. *PNAS* 106:20670-20674.

Buhaug, H. (2010). Climate not to blame for African civil wars. *PNAS* 107:16477-16482.

Hsiang, S.M., et al. (2013). Quantifying the influence of climate on human conflict. *Science* 341:1235367.

Kennett, D.J., et al. (2012). Development and disintegration of Maya political systems in response to climate change. *Science* 338:788-791.

Kohler, T.A., et al. (2014). A new paleoclimate reconstruction shows climate drove mid-twelfth-century conflict. *American Antiquity* 79:427-439.

Kuzminsky, S.C., Snyder, T.J., Tung, T.A. (2020). The limited efficacy of 3D models for teaching students sex estimation based on cranial traits. *Int J Osteoarchaeology* 30:275-280.

Snyder, T.J., Arkush, E. (2024). Political organization and gender predict violence in the Andean archaeological record. *PNAS* 121(44):e2410078121.

Snyder, T.J., Haas, R. (2023). Climate change intensified violence in the south-central Andean highlands from 1.5 to 0.5 ka. *Quaternary Research* 115:109-119.

Snyder, T.J., Haas, R. (2024). Unstructured satellite survey detects up to 20% of archaeological sites in coastal valleys of southern Peru. *PLoS ONE* 19(2):e0292272.

Tung, T.A., Whittemore, A.F., Snyder, T.J. (2024). Dietas de los lactantes y las madres en Conchopata. *Chungará* 56(2):273-286.

Wager, S., Athey, S. (2018). Estimation and inference of heterogeneous treatment effects using random forests. *JASA* 113:1228-1242.
