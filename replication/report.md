# Snyder Replication

This folder contains partial replications of the Snyder papers for which underlying tables were available locally.
The isotope and diet papers were not replicated because no underlying analytical dataset was recovered in this workspace.

## PLOS 2024 Satellite Survey
- Recomputing the published Table 2 rates reproduces the article's mean discovery rate: beta mean 9.3% (alpha=1.77, beta=17.37).
- The same table yields a false positive mean of 20.1%.
- Education tracks the paper's descriptive pattern: undergraduates 4.6%, graduate students 9.3%, PhDs 14.0%.
- The local S3 supplement sheet does not match the paper table: it undercounts published detections by 99 total site hits, so the paper table was treated as authoritative for the replication outputs.

## Quaternary 2023 Climate and Violence
- Using grouped binomial likelihood on the supplemental site-period table, the highland odds ratio is 2.53 per 10 cm decrease in ice accumulation with bootstrap interval 1.51-4.53.
- The midland estimate is weaker and crosses the null in the bootstrap: 1.57 with 0.91-2.58.
- The precipitation-variance model does not show a stable highland effect: odds ratio 0.93 with 0.16-4.55.

## PNAS 2024 Political Organization and Gender
- Reconstructing the site-sex injury counts and fitting a multinomial logit reproduces the paper's qualitative pattern.
- In states, predicted female perimortem trauma is 1.2% with bootstrap interval 0.4-2.2%.
- In states, predicted male perimortem trauma is 4.5% with bootstrap interval 2.2-6.9%.
- Male antemortem probabilities remain higher than female probabilities across autonomous, regional, and state contexts in the fitted model.

## Files
- Figures: `replication/figures`
- Tables: `replication/tables`
- Machine-readable summary: `replication/results.json`
