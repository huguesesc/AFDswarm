# 056 · What did the signed award actually buy?

**Preliminary descriptive pilot, 22 December 2026.** The record for a Senegalese concession explicitly includes rolling-stock acquisition, operation *and* maintenance. Three other Senegalese titles mention that same proposed acquisition and operation, but buy financial, tax or strategy **advice** about negotiating the concession. Coding the words “acquisition” and “operation” in all four as actual supply/operation would misstate what the buyer purchased. Peru's four periodic road-maintenance awards are likewise maintenance, even though the publisher labels them **Works**.

## Coverage (distinct signed award IDs, not supplier rows or money)

| Mutually exclusive scope from the title | Africa, WS054 | Latin America, WS055 |
|---|---:|---:|
| One equipment/design/construction/operation/maintenance deliverable or works-supervision function | 27 | 15 |
| More than one explicit function, kept unsplit | 6 | 0 |
| Preparatory/analytical study only | 11 | 0 |
| Other / ancillary only | 64 | 4 |
| Insufficient or conflicting detail | 7 | 0 |
| **All sampled awards; exact descriptions recovered** | **115 / 115** | **19 / 19** |

The 27 single-function African records comprise 19 physical equipment packages, 2 construction/installation, 3 maintenance and 3 supervision. The 15 single-function Latin American records comprise 4 physical equipment packages, 7 construction and 4 maintenance. Sparse or absent labels signify nothing about the full life of these projects: these are non-random World Bank comparators, **not evidence of AFD financing**. African sampling included consultants and non-consulting services; Latin American sampling was restricted to goods/works and found no Colombian record meeting its source frame. Do not interpret the percentages as regional differences. For example, 33 of 115 and 15 of 19 awards contain at least one explicit core/oversight function, **not** the proportions of project costs represented by those functions. The computer hardware and office containers purchased under certain awards are physical equipment, not necessarily the core transport/energy asset.

## Decision method and evidence

Unit: `project_id × wb_contract_number`. [Preregistered protocol](PROTOCOL.md), commit `5b2dc14ec051e1e9471063d5f193b955a2ee422a`, before this reader inspected the descriptions; provisional sample sizes had been shared. The full frozen [African award list](https://github.com/huguesesc/AFDswarm/blob/62eda4f7361085bf466d89a4bdee57947357a6d2/workstreams/054-africa-awards-pilot/awards.csv) and [Latin American award list](https://github.com/huguesesc/AFDswarm/blob/9b20fd2b485223a66e03dfd65513b86766013586/workstreams/055-latam-awards-pilot/awards.csv) define the denominators. [WS026](../026-segments-value/README.md) defines the underlying stages. Evidence was the original contract-specific `contract_description` field, never a project name, procurement category or supplier name. Full documents, quantities, invoices and actual delivery are **not** verified by a title. Verification here means finding the exact source words at the stated immutable inputs, not independently confirming that a prime did the work.

[decisions.tsv](decisions.tsv) is a human-readable, manually adjudicated census of the 134 keys with English locator notes and SHA-256 of each original UTF-8 description. No original names or descriptions copied into the ledger. Every available title was read once. Multiple supplier rows for a joint award are reduced to one decision only if they reproduce the same title. The replay rechecks exact title and extract hashes. A deliberately narrow multilingual rule set checks the ledger against selected characteristic phrases (15 African and 17 Latin American awards, no discrepancies); this is a deterministic consistency test developed on these records, **not independent validation, accuracy or inter-rater agreement**. No classifier extrapolates to new awards: changed or absent titles need a fresh review. Check `U` rather than treating a broad category alone as a stage. No cash/price is allocated, including for mixed scopes.

| Code | Decision |
|---|---|
| D | Explicit engineering/asset design, not graphic design or advice about design. |
| E | Physical plant/equipment/durable hardware explicitly described, including office IT when purchased. A purchase title does not establish manufacturing origin or acceptance. Ordinary office supplies, furniture, consumables, subscriptions, software-only and published books are outside this equipment definition. |
| C | Civil construction, capacity addition, fit-out or site installation. Commissioning a new installation is not continued operation. |
| O / M | Operating the service / preventive, periodic or corrective maintenance. Includes IT maintenance, not just the principal asset. |
| S | Field technical oversight of works/installation, a separately visible service. WS026 attributes such oversight to the construction stage at the broader level; do not count it as a second construction execution contract. |
| P | Planning, impact, safety, market or feasibility study; no claim that it delivers engineering designs. |
| A / U | Other specified/ancillary scope (including professional/communications/office services) / unresolved or ambiguous deliverable. Neither means zero spending. |

Scope controls: technical-oversight award 1603977 is S, not an award to construct a bridge or supply its equipment. Assessment 1726196 mentions proposed school construction but procures an impact study (P). FIDIC books in Ecuador award 1697092 include construction and design–build in their titles; the purchase is A. The Senegal concession 1691629 is E+O+M; a Kenyan solar award 1722590 is D+E+C+O+M. Neither gives a stage price. For 1673519 the supplied lot labels conflict; for 1641817 an accessory is unspecified. Both remain U. Generic preconstruction social/environmental studies, supervision and explicit civil works are not interchangeable. The text identifies contracted activities, not who obtained income or whether a service reached a household.

## Replay

From the repository root with Python 3:

```sh
python3 workstreams/056-contract-segments/replay.py
python3 workstreams/056-contract-segments/replay.py --af-raw /path/to/054/raw --la-raw /path/to/055/sources
```

First command checks exact upstream award-list file hashes, one-to-one coverage, non-overlapping labels, 17 synthetic positive/negative checks, and reproduces the table from the public ledger alone. For title-level verification use the second command with the *original* six World Bank JSON extracts, named PROJECTID.json. Source URLs and retrieval metadata are in the frozen [054 receipt](https://github.com/huguesesc/AFDswarm/blob/62eda4f7361085bf466d89a4bdee57947357a6d2/workstreams/054-africa-awards-pilot/flow.json) and [055 receipt](https://github.com/huguesesc/AFDswarm/blob/9b20fd2b485223a66e03dfd65513b86766013586/workstreams/055-latam-awards-pilot/receipts.json). A later API revision can change a file even without changing a relevant award; do not discard a checksum failure. Original raw files are not republished. Flags `--af-awards` and `--la-awards` accept the pinned CSVs elsewhere. After source updates this is explicitly a historical snapshot, not a continuously updated dashboard.
