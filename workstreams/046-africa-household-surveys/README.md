# 046 | African household surveys: what can be measured around a project?

**Feasibility review, 22 December 2026.** Three purposive cases, not an Africa-wide ranking. Kenya has an identifiable AFD electricity project; Senegal illustrates region-level welfare incidence; Malawi illustrates both the appeal and the limits of spatial exposure and longitudinal data. Public documentation only: no account, microdata, coordinates, linkage attempt, sample calculation or causal result. Numbers below are publisher descriptions, not estimates from a replay.

### Kenya: the survey measures electricity, not the project’s connection list

AFD’s Last Mile Connectivity Project page [1] gives May 2024–May 2029, planned connections in 32 counties, and a programme targeting premises within 600 metres of existing transformers. These are design statements, not evidence of completed connections. KNBS’s 2015–16 budget survey [2–3] reports at national, county and rural/urban levels; it covers income, consumption, assets, housing and utility access. The household dictionary distinguishes any electricity (`j20`), its primary source (`j21`) and a reason for having none (`j23`); do not interpret any electricity as grid access. Exposures need geography **and** year: `county`, `strat`, `clid`, survey household ID and interview date support survey analysis; none is a transformer/customer or employer identifier.

**Use:** a published county baseline for service access and inequality, eight years before this AFD project, not a beneficiary survey. KNBS announced countrywide 2025–26 collection [4]; fieldwork announcement does not establish released microdata, a matched panel, or completed project roll-out. Detailed validity check before deployment: require comparable waves, design weights, dated commissioned transformers and connection counts, not just programme membership. No attempt to recover household locations; a county overlap is not 600-m eligibility. KNBS lists copyright and access authority; no unconditional raw-data reuse grant verified in [2]. Use the published aggregates unless separately authorized.

### Senegal: separate household resources from sector employment

The 2021–22 EHCVM [5] documents 7,120 households, across urban and rural areas, selected in a two-stage national design. The two seasonal collections split sampled households; they are **not** pre/post observations on the same people. The 2018–19 and 2021–22 designs reuse clusters, not necessarily households. Individual employment, non-work income, enterprises, food/nonfood consumption, transfers, assets and a community services questionnaire provide distinct outcomes. [6] documents `hhid`, `vague`, `grappe`, `region`, `milieu`, `hhweight`, inclusion flag and annual expenditure by product. Item rows are not households: use the producer’s welfare aggregate or reconstruct with its inclusion/price rules before weighting; choose person vs household weighting according to the estimand. Inspect release versions and uniqueness before linking modules.

**Use:** estimate welfare distributions within supported survey domains and contextualize worker groups where sample precision permits. Region of residence, enumeration area or occupation is not the exact employer, worksite, or project-financed payroll. Do not infer fine-geographic incidence. ANSD requires confidentiality, bars attempts to identify individuals, establishments or sampling units and restricts copying [5]; metadata being public does not waive these conditions. No microdata copied.

### Malawi: road proximity is not exposure to a named road

IHS5 (2019–20) has an unusually instructive public dictionary [7]: `dist_road` records distance to the nearest major road; `case_id` and `ea_id` identify the household/area **within the survey**; `ea_lat_mod` and `ea_lon_mod` explicitly mark modified coordinates. Neither a distance to *any* road nor the modified area point identifies a project segment or home. A displacement radius for this release was not validated here; do not import another survey’s GPS rules. Do not publish maps attempting to reverse masking.

The July 2024–July 2025 IHS6 [8] covers private households nationally, with household activities, consumption, cash/noncash income, assets and agricultural labour. The main sample and the refugee sample have different weighting calibration; do not pool with an improvised common weight. It is **not** the same as the separate 2024 IHPS [9], which combines continued panel EAs with a refresh and follows eligible split-offs. Do not concatenate them as repeated observations of the same households. For a longitudinal analysis require validated tracking identifiers, panel weights, attrition and changes of residence; dwellings near a corridor and people originally living there are different populations. The IHS6 terms restrict use to the described purpose and prohibit transfer, identification and commercial use. Its conditions refer back to IHS5 in one citation clause despite the IHS6-specific citation example: retain the discrepancy, do not presume a blanket licence.

### How to use this in the proposal

1. **Feasible now:** published survey-domain welfare profiles with stated survey years; a table of observable outcomes versus the project question. These do not measure actual household gains.
2. **Conditional:** estimate representative sector-worker and service-user profiles with lawful access, time and industry crosswalks, survey design and adequate unweighted cell counts. Disaggregate where supported (e.g., employment status, sex, education, rural/urban). Do not substitute a household asset index for net wealth or household consumption for individual earnings.
3. **Not identified:** which workers a prime or subcontractor actually employed, their net earnings increment, their households’ welfare changes attributable to the investment, or wealth concentration among owners. Requires independently authorized payroll/participation or dated service-commissioning and credible comparison; a public survey alone cannot make this join. If that evidence does not exist, report the two data systems side by side rather than joining people to firms by inference.

### Public documentation and provenance

Original HTML response bytes where available, obtained anonymously on 2026-12-22. Privately retained for audit; only locators and hashes reproduced here. Live HTML can change. [4] was verified via the indexed official notice; direct capture returned HTTP 503. No content hash is asserted for it.

| No. | Source | SHA-256 of retained source |
|---|---|---|
| 1 | [AFD: Kenya LMCP](https://www.afd.fr/en/projects/last-mile-connectivity-project-lmcp-financing-electricity-connections-across-rural-areas) | `028bac0cc758ae700eac0342707776d512b82e3da70c41228334163ffdf7da82` |
| 2 | [KNBS: KIHBS 2015–16](https://statistics.knbs.or.ke/nada/index.php/catalog/13) | `444caa809bb129df94e5d68247af2b33a8330e67835c5e5ca1a79e1a7543e0d4` |
| 3 | [KNBS: household dictionary](https://statistics.knbs.or.ke/nada/index.php/catalog/13/data-dictionary/F19) | `e588465c9264ff71af55d67862b7243e51ae88ab44ce128580c9857e0a701d92` |
| 4 | [KNBS: announcement for 2025–26](https://www.knbs.or.ke/2025-26-kenya-integrated-household-budget-survey-kihbs/) | not captured (503) |
| 5 | [ANSD / World Bank: EHCVM 2021–22](https://microdata.worldbank.org/index.php/catalog/6278/study-description) | `8465ef6e9977f1bc93d26dc46d0bc605c713167e3e6bdf1071c9a7c774a19e3e` |
| 6 | [ANSD / World Bank: consumption-item dictionary](https://microdata.worldbank.org/catalog/6278/data-dictionary/F49?file_name=ehcvm_conso_sen2021) | `6ca9cb2f663d59be2f38fecb06186156bc771448b04b35b8b8f15cc0aee80409` |
| 7 | [Malawi NSO: IHS5 geovariables dictionary](https://microdata.worldbank.org/catalog/3818/data-dictionary/F99) | `920152f0a9601beb4c33cff7a07f105a3620c39227cfbb920deb0fdd2e36a1f9` |
| 8 | [Malawi NSO: IHS6](https://microdata.worldbank.org/catalog/8507/) | `6daf18eebe86e12813b395366ffefc668a9ed2bfb809382cf530ba7959c9d2e2` |
| 9 | [Malawi NSO: IHPS 2024](https://microdata.worldbank.org/catalog/8520/study-description) | `95c655873af48e1cc3aae4665b15390110e1b7cb9f6384d60cb2c22e4dec7086` |
