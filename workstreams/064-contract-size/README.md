# Does contract size predict the presence of a locally registered supplier?

**Preliminary result: no stable size gradient in these selected records.** A supplier coded to the borrower’s country appeared on 118 of 134 World Bank awards (88.1%): 116 exclusively local-coded, two mixed, and 16 exclusively foreign-coded. Every member had a country code even when its name was withheld. This measures participation **among reported winners**, not the share of applicants winning, ultimate ownership, employment, or locally captured value.

## Size within projects
For each of five projects with recorded awards, rank nominal USD award amounts within the project, put lower and upper halves on either side of the median and exclude middle ranks from this contrast only. Entries are awards with at least one borrower-country-coded member / total awards in that half.

| Project | Lower half | Upper half | Omitted at middle | Upper minus lower (percentage points) |
|---|---:|---:|---:|---:|
| Kenya electricity P120014 | 0/4 | 1/4 | 1 | +25.0 |
| Kenya coastal water P145559 | 6/6 | 4/6 | 0 | −33.3 |
| Senegal Dakar BRT P156186 | 47/47 | 42/47 | 0 | −10.6 |
| Peru subnational transport P132515 | 6/6 | 6/6 | 1 | 0.0 |
| Ecuador wastewater P151439 | 2/3 | 2/3 | 0 | 0.0 |
| Colombia P165300 | — | — | — | No source awards in the fixed query, not zero participation |

Giving every **eligible project equal weight** produces −3.79 pp; pooling award counts gives 55/66 (83.3%) in the upper half vs 61/66 (92.4%) below, −9.09 pp. One project, Dakar, supplies 94 of the 134 awards. These are distinct quantities, not alternative confidence bounds. No missing member countries or nonpositive award amounts required imputation or exclusion. The two mixed awards count once each, whether they had two or four listed members.

| Preregistered sensitivity; ranks recomputed | Awards | Eligible projects | Lower half | Upper half | Equal-project difference |
|---|---:|---:|---:|---:|---:|
| All awards | 134 | 5 | 61/66 | 55/66 | −3.79 pp |
| Goods and works only | 65 | 4 | 28/32 | 28/32 | 0.00 pp |
| Omit each project’s largest award | 129 | 5 | 58/63 | 54/63 | +9.83 pp |
| Omit Ecuador Los Merinos only | 133 | 5 | 60/65 | 55/65 | +6.21 pp |

The apparently opposite pooled and equal-project contrasts after omissions are not errors: Dakar still supplies more than two-thirds of each ranked half. Project-level rates and all denominators, including middle ties and empty cells, are in [results.json](results.json). Kenya water has no goods/works records within the window. The two regional source pilots did **not** use identical category filters. The goods/works restriction aligns the category set, not the project sampling process.

## Absolute USD bins and weighting
| Reported USD size | Awards containing local-coded member / total | % | % of whole register value attached to such awards |
|---|---:|---:|---:|
| Under 100k | 82/83 | 98.8 | 100.0 (99.983 before rounding) |
| 100k to under 1m | 23/31 | 74.2 | 70.2 |
| 1m to under 10m | 11/16 | 68.8 | 55.9 |
| 10m and above | 2/4 | 50.0 | 40.2 |

The pooled absolute-size bins appear monotone, but mix different procurement categories and projects. Four contracts determine the last bin. Among all awards, **42.85%** of register USD value sits on awards with at least one registered-local member; deleting Los Merinos alone raises this to **84.58%**. This indicator includes **all** of a mixed award’s value if **any** member qualifies. It is expressly **not** the amount paid to local firms. Rows with an unknown country would bound rather than impute membership; with complete registration codes the bounds coincide. See [059](../059-joint-ventures/README.md) for joint-venture allocations and [057](../057-affiliation-evidence/README.md) for a local-coded consortium whose underlying shareholders span countries.

Los Merinos (`P151439/1671484`) is USD 251.208m in the award register, versus USD 161.965m as awarded and USD 165.157m with addenda in the borrower’s FY2024 schedule. [060 identifies the matched record and direct sources](../060-subcontracting/README.md). The sample uses the original register observation, not a reconstructed price; the sensitivity **drops** it rather than guessing the source of the discrepancy. Neither figure measures cash received. No deflator or extra currency conversion is applied.

## Reproduction and limits
[Preregistration](PROTOCOL.md) was committed at `48a9c5a` before inspecting these cross-tabs. [054](../054-africa-awards-pilot/README.md) and [055](../055-latam-awards-pilot/README.md) document the six fixed public World Bank project queries, 2020–23 signing dates, source field definitions, receipts, and selection. The analysis pins their four CSVs by SHA-256 against the frozen [059 ledger](../059-joint-ventures/results.json) (Git blob `aa3cedc2ab27e51f5081fc646f327263e7858fe5`) and validates award/member key sets, unique member ordinals, expected counts, exact cents and multi-member award keys. No names are required. From repository root: `python3 workstreams/064-contract-size/analyse.py --check`. Remove `--check` to print the full output. Standard library only. Tests include ties crossing the median, equal/maximal ties, mixed and unknown country cases. Nominal USD, purposive projects, empty project queries, recorded primes only, and absent bidder or contract-performance data rule out a causal interpretation.
