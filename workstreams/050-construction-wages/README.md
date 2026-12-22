# Construction-sector and wage benchmarks (050)

**Use:** calibrate sector context and a sensitivity range, not observed incidence. The preregistered 2023 cases are Brazil and Kenya. Their statistics have different units, populations and denominators; do not pool them or rank their local benefits. Access and verification: 22 December 2026.

## Brazil: activity of registered firms, not a payroll of project workers

[IBGE PAIC original results](https://agenciadenoticias.ibge.gov.br/media/com_mediaibge/arquivos/3cb095e56c1bc8ecc7703ac580aa2eb0.pdf#page=8), slides 7–9 and 16, and [survey concepts, coverage and current release](https://www.ibge.gov.br/estatisticas/economicas/industria/9018-pesquisa-anual-da-industria-da-construcao.html). National results for reference year 2023; original published rounding retained.

| Main activity | Annual construction and development value, R$ bn | Persons engaged, thousands | Annual pay, owners’ withdrawals and other remuneration, R$ bn |
|---|---:|---:|---:|
| Building construction | 192.5 | 927.3 | 29.6 |
| Infrastructure works | 175.7 | 728.7 | 32.4 |
| Specialised construction services | 116.0 | 809.8 | 27.6 |
| All | 484.2 | about 2,500 | 89.6 |

The monetary rows sum to the published totals. For all construction, R$461.6bn in works/services plus R$22.6bn in developments gives R$484.2bn. Production reflects costs and attributed profit for work done during the reference year, not all contract face values, invoices, public payments or GDP. Infrastructure here is the producer's **principal activity**: electrical work purchased from a specialist might be in another row. This is not an AFD project breakdown. IBGE reports a separate pay indicator for infrastructure of 2.6 minimum wages (construction overall 2.1), using an annualised minimum that includes the 13th salary. This is neither a worker-level median nor a real-earnings index.

The frame is domestically based, active, registered businesses in CNAE 2.0 section F with at least one person engaged in the selection frame at year-end. National firm breakdowns and published state/region outputs have different size thresholds; the release's regional production/workforce analysis is for firms with at least five people. Informal unregistered enterprises are outside the frame; no basis for treating these national data as locally resident wages, salaries exclusively of employees, or hours at a specific construction site. The catalogue now includes 2024; retain the reference-year edition in an audit and inspect methodological notices before extending a time series.

## Kenya: industry employment, skill-specific wages and national accounts are different series

In the [KNBS Economic Survey 2024](https://www.knbs.or.ke/wp-content/uploads/2024/05/2024-Economic-Survey.pdf#page=298), Tables 11.1 and 11.3 refer to 2023 (provisional vintage). Public- and private-sector construction employment were **9.7 thousand** and **226.3 thousand** respectively. These are reported wage-employment benchmarks, not a count of everyone working in construction, including unpaid and informal workers. Table 11.3 gives average **monthly basic wage** of **KSh 26,354** for general/ungraded workers, **38,611** for grades II/III, and **44,391** for plant operators/grade I. Source: Ministry of Labour. These aren't minima, net earnings, annual household incomes or a schedule for every county; Table 11.3 does not establish its coverage of informal worksites. Keep the all-employee private-sector **annual** earnings series in Table 3.7 distinct; geography, basic/gross pay, working time, and survey mix make re-scaling it by 12 an invalid cross-check on any skill group.

A separate national accounts series, [KNBS 2026 Facts and Figures, Table 3](https://www.knbs.or.ke/wp-content/uploads/2026/04/2026-Facts-and-Figures.pdf#page=24), reports **KSh 1,008,689 million** in 2023 construction GDP at current prices, revised from KSh 1,003,964 million in the [2024 vintage, Table 3](https://www.knbs.or.ke/wp-content/uploads/2024/05/Facts-Figures-2024.pdf#page=23). This is the sector's value added, **not gross construction turnover**. Do not substitute completed building works for Nairobi City County or the housing department's buildings for a nationwide gross-output measure. [Current survey catalogue](https://www.knbs.or.ke/reports/2026-economic-survey/) extends beyond the fixed 2023 pilot. No comparable national gross-output value for Kenya was extracted here. Don't treat that gap as zero.

## Price basis, linkage and terms

- Store country, sector classification and revision, statistic, reference period, release vintage, nominal currency, price basis, geography and employee population as distinct fields. Purchasing-power comparisons require consistent hours/pay coverage and matched consumer prices/PPP, not a market exchange rate alone. For within-country wage purchasing power use an appropriate consumer price index; for production growth use a consistent national-accounts constant-price/value-added series. A construction **input** index prices inputs, not households' consumption or construction output.
- Context join at most by country × sector × year. No firm, project, residence, occupation-specific employment count or person identifier bridges these published rows to a contract. Do not multiply an award amount by a sector remuneration fraction and label it local wages. A defensible payroll result requires a matched project/contract, hours or wage bill including subcontractor coverage and a documented worker-residence rule. Keep simulated wage ranges and observed payments separate.
- Anonymous public publications; no account, microdata or personal records used. Neither free access nor a catalogue listing establishes a blanket redistribution licence. Only attributed aggregate facts and own checks are included; no report, workbook, or scraped table is redistributed.

## Provenance and scope checks

- IBGE results PDF: 2,113,871 bytes, SHA-256 `f6fbad08133d7b6a9705af5a2a3e4305d050c4c81953fb30b58bd70045d82158`; PAIC catalogue HTML: 121,742 bytes, `bd61e9d3febfa3ddfc875580fa3923d709d777bf2d7fedcf5b437ddc455a103b`. Original PDF read locally, including infrastructure persons/pay/production labels. Recheck the components without rounding changes: 192.5 + 175.7 + 116.0 = 484.2; 29.6 + 32.4 + 27.6 = 89.6; 927.3 + 728.7 + 809.8 = 2,465.8 thousand, consistent with the rounded 2.5 million.
- KNBS original PDF and the linked [2024 catalogue](https://www.knbs.or.ke/reports/2024-economic-survey/) chapter 3 and 11 spreadsheet downloads returned HTTP 503 on direct retrieval. Publicly indexed tables of the official PDF could be inspected; original Kenya file checksums not verified. A dated private text rendition of the selected official table results is preserved: `6ef836c43a6e128361ec4b2485c7fdea5baa614d6f25e48e7accab3a8695e5f4` is the **rendition**, not the publisher's PDF hash. No cross-country wage estimate or project employment estimate produced.
