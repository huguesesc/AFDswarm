# Pilot data integrity audit · preliminary, 22 December 2026

**Advice:** use the public datasets for **reported award and supplier allocations**. Their arithmetic is reproducible, but an exact contract match can carry a different price from the buyer's schedule. See [the append-only correction for WS055](USAGE_NOTE.md). This does not change an award count, and none of the amounts measures local income.

### Joining and valuing the rows

The [protocol](PROTOCOL.md) preceded calculations; the Ecuador/Kenya discrepancies were known, not blind discoveries. Freeze: `6704c1f9d5b3aeed6771d67fe42cc174b3143977`. The six archived original World Bank supplier API responses matched their independent hashes; with the original date/category rules, all **134** (project, contract) keys and **149** supplier-country/amount rows matched the frozen outputs as multisets. One [Colombian project](../055-latam-awards-pilot/README.md) returned zero rows, not proof of no contracting. Separate Kenya/Senegal all-category and Latin American goods/works frames; no pooled incidence estimate.

| Integrity measure | [Africa 054](../054-africa-awards-pilot/README.md) | [Latin America 055](../055-latam-awards-pilot/README.md) |
|---|---:|---:|
| Unique awards / allocation rows | 115 / 121 | 19 / 28 |
| Positive award range (USD) | 0.16 – 166,032,965.07 | 409.66 – 251,207,832.33 |
| Register-based sum, not payments | 219,538,165.18 | 289,577,061.02 |
| Withheld supplier names/IDs (rows) | 92 / 121 | 3 / 28 |
| Missing country or dollar fields | 0 | 0 |
| Duplicate visible member ID within award | 0 | 0 |

No duplicate award or (project, contract, ordinal) key, no unpaired member or segment row, every member sum conserved to the cent, metadata count agrees with row counts. All 134 [WS056](../056-contract-segments/README.md) decisions joined once; a decision row does not prove a unique stage. Suppressed names/IDs are unknown, not separate proved companies; duplicate entities hidden by suppression cannot be ruled out. An empty quality-flag string on all 19 WS055 awards is not a guarantee of quality. The [separate Mozambique frame](../065-mozambique-origin/README.md) has 27 contract IDs, 28 distinct contract/supplier rows and USD 53,154,295.33; it must not be appended to the samples for a population share. Only the source's nominal USD amount is used: no foreign-exchange conversion, no inflation adjustment, no substitution from the original tender currency.

### Where a passed arithmetic check masks an economic problem

- **Kenya electricity supervision**, P120014/1659071. Four registered allocations of 689,262.23 total 2,757,048.92; the same borrower reference and signing date in [STEP](https://documents1.worldbank.org/curated/en/099010005092225251/pdf/P12001401cfa5e0eb095970738d79242fab.pdf) have actual amount 2,411,269.36: **345,779.56 lower**. Neither source establishes a 25% commercial stake. For **Kenya water**, P145559/1607183, 247,215.31 + 239,944.27 + 239,944.27 = 727,103.85 against [STEP](https://documents1.worldbank.org/curated/en/099031326043526598/pdf/P145559-00cbaa30-231b-427b-be5e-99a7a4589daa.pdf) 727,103.84, a one-cent total difference. The **7,271.04** member spread is *not* one-cent rounding. The source reports 34%, 33%, 33% to two decimals; no share of work or payment was observed. See [WS059](../059-joint-ventures/README.md) for the separate date disagreement and document details.
- **Dakar printer rental** P156186/1676900, reference `SN-CETUD-183341-NC-RFQ`, was the preregistered range check's minimum; this document lookup was diagnostic, not preselected. A [WB procurement plan](https://documents1.worldbank.org/curated/en/099121525185028002/pdf/P156186-a7463bb2-07a9-4593-bdbd-2cdc378f46d5.pdf#page=14) also lists the signed record at **0.16**, alongside estimated 32,573.00. Independent presentation of the same administrative figure, not independent proof the service cost sixteen cents. Do not replace it with the estimate, impute zero, assume a unit price, or infer a tiny firm's contract.
- **Ecuador Los Merinos**, the largest single registry award in 055: original price is corroborated in STEP and borrower audit, but NOT by the current supplier register. Changing just its measure moves the six-award total by up to **89,243,119.33**, not the conclusion that the sample is dominated by one contract. Exact matched key, dates, sensitivity table and source links are in [USAGE_NOTE.md](USAGE_NOTE.md).

### Reproduce

From repo root: `python3 workstreams/067-pilot-data-integrity/audit.py --check`; `python3 -m unittest discover -s workstreams/067-pilot-data-integrity`. Optional: `--raw /path/to/six-project-files` checks all original project responses by SHA-256, the exact country/amount multisets and keys. The six archived response filenames are <project_id>.json; get exact retrieval URLs from [054](../054-africa-awards-pilot/flow.json) and [055](../055-latam-awards-pilot/receipts.json). A changed live download should fail the pin; do not overwrite the frozen snapshots. All seven needed repository input byte digests and all six original raw digests are embedded in the script. Outputs: [machine-readable results](results.json). Official PDF/municipal pages were checked as indexed documents; our separate direct capture attempts for the audit, Ecuador STEP, municipal corroboration and both Kenya STEP plans returned HTTP 403, so this workstream does not claim to archive original document bytes. No large or restricted originals, people or firm-level confidential records are republished.
