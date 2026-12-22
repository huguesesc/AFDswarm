# 028 | From the contract invoice to the origin of value added

**Preliminary method, 22 December 2026.** A domestic contractor can invoice 100 without creating 100 of domestic income. Start with the work actually delivered, trace inputs through suppliers, and stop wherever the evidence stops. The accounts below measure production attributable to the purchase. They do **not** measure who ultimately receives its benefits, what would have happened without the project, or what AFD itself paid for.

## 1. Fix the observation and its price

Use **one project, segment, lot and accrual period**, one country of reference, one currency and a documented conversion/price basis. “Domestic” here is the producer's national-accounts **economic residence**, not its registration address, parent company, nationality of employees, material's country of dispatch, or construction site alone. A foreign-owned resident establishment can create domestic GVA; a locally registered agent may merely distribute an imported product. Investigate branch/residence treatment of cross-border construction instead of inferring it from the contract name. For a province rather than a country the boundary and all sourcing evidence change.

| Starting record | Treatment before the production calculation |
|---|---|
| Signed award, amendments, cancellations, variation orders | Record baseline and revisions, not production. Report delivery and unexecuted balance separately; never add revised and original totals. A financing commitment or loan drawdown is not an invoice. |
| Certified/invoiced work | Reconcile incremental quantities delivered, for example certified cumulative work this period minus last period; avoid a second count of earlier certificates. Use progress evidence/accrual adjustments for timing, with work in progress and final handover reconciled once. Express both sides in the same currency and period; isolate price/FX revaluation. |
| Gross bill versus purchasers' cost | Remove recoverable VAT, refunds/credit notes as applicable and items outside produced goods/services to derive **P**, the delivered purchase at purchasers’ prices. Include non-recoverable VAT in P. Non-deductible tax, duties, freight and trade margins may be buried in a unit price. Component-specific tax rates need documentary evidence; don't strip tax twice. |
| Cash and non-produced items | Keep advances, advance recovery, unpaid retentions, arrears and final releases in the cash bridge, not as separate output. Financing principal and transfers are not production. Land itself is a non-produced asset acquisition, not a transfer or new construction; acquisition services/improvements may separately count. Interest/property income is distinct from separately identified financial services. Do not count a contractor's entire reusable crane as a current input; its capital consumption can enter gross VA. Material actually used on this project is an input; stockpiling is not use. |

## 2. What adds up?

For a participating resident producer j, allocate only its **project share** of activity:

    VA_j = output_j at basic prices − intermediate use_j at purchasers’ prices
         = wages and salaries_j + employer social contributions_j
           + gross operating surplus_j + gross mixed income_j
           + other taxes on production_j − other subsidies on production_j.

Wages cover cash and in-kind remuneration, not take-home pay. Compensation includes employer contributions. Mixed income combines the labour and capital returns of unincorporated household enterprises; do not insert an imputed wage without a separately documented scenario. Surplus is before property income and includes consumption of fixed capital. It is **not** distributable profit, dividends or income of domestic owners. Report net operating surplus or net mixed income only if consumption of fixed capital can be allocated; it must not be subtracted twice. Corporate income taxes and dividends belong after production; they are not additional uses of the same project euro.

Start at the final purchase and replace each documented purchased input with its producer's project-attributable account. Never add a prime and a subcontract to final demand. If a wholesaler takes title, its output is its trade margin, not its gross invoice; if an agent earns a fee, trace the fee and the underlying supplier separately. Domestic freight, installation and distribution are **industries with inputs**, not pure value added. Freeze a common goods-import valuation (e.g. FOB with separately allocated freight and insurance); reconcile CIF/FOB and services explicitly rather than silently treating CIF values plus the same freight as separate purchases.

Two useful stopping points, **not additive**:

1. **Domestic-chain/border view:** `P = V_home + M + T + U + e`. V_home is VA traced in resident production before stopping at imports. M is gross imported final and intermediate goods **and services** at that frontier, including imports by subcontractors, counted once for the allocated pathway. T is net product taxes (tax minus subsidy) allocated to final **and intermediate** uses on the traced side, including nonrecoverable input taxes and duties when applicable. It excludes other net taxes on production already inside VA. U is the *measured purchase amount* of untraced inputs/final lines that have not already been broken down; a known domestic supplier with an undisclosed cost structure belongs here, not wholly in V_home. e is a separately reported signed reconciliation discrepancy (scope, timing, valuation or missing lines); do not distribute it pro rata. The full theoretical account has U = e = 0; an untraceable observed amount is distinct from an unexplained mismatch.
2. **Global origin view:** when import content can also be traced on compatible valuations, replace M, don't add to it. Write `M = R + F + T_ext + U_ext + e_ext`: returned home-country VA R, foreign VA F (all foreign producing economies), any embedded net product taxes not in T, unallocated imported content and residual. A complete balanced account reads `P = (V_home + R) + F + (T + T_ext)`. Import purchase is the stopping point of the first method, **not a country-of-origin claim**. With no evidence for R or foreign valuation/taxes, stop at M. An intercountry IO estimate can split M using industry-average assumptions; label it modelled, not observed actual content. Do not globally sum customs transactions as though intermediate border crossings were final purchases.

Report V_home/P, or (V_home + R)/P only where R is supported; indicate which numerator is used and retain the tax amount alongside the denominator. Do not label these as household income shares. If excluding product taxes in a comparison, change the denominator and label it explicitly. If sources conflict, a negative balance or share above 100% calls for investigation, not capping. Losses and subsidies can be genuine: unallocated expenditure is not automatically a bound on unknown positive VA. Modelled and observed cells stay separate. Do not sum build-phase production with future operating revenue, lifetime service benefits, induced spending or counterfactual effects.

## 3. Reproducible miniature (invented currency units)

A resident prime's delivered work has a basic price of **112**. Add 4 non-deductible final product tax: **P = 116**. A further 9 deductible VAT makes the gross invoice 125. With 5 unpaid retention and no other cash items, cash this period is 120. Neither 125 nor 120 is the chosen denominator.

| Resident producer | Basic output allocated | Resident inputs at basic prices (margin separate) | Gross imports | Net product tax on inputs | GVA | Wages | Employer contributions | Gross surplus | Gross mixed income | Other net production tax |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Prime | 112 | sub 30; distributor margin 8 | 40 | 4 | 30 | 18 | 3 | 8 | 0 | 1 |
| Subcontractor | 30 | none | 20 | 0 | 10 | 4 | 1 | 0 | 5 | 0 |
| Distributor (margin output) | 8 | none | 2 | 0 | 6 | 3 | 1 | 2 | 0 | 0 |

The table allocates 40 of imported goods to the goods component of the prime's purchase and 8 to the resident distributor's service; it does not also book the distributor's turnover. **46 VA + 62 imports + 8 net product taxes = 116.** The income side independently yields **25 wages + 5 contributions + 10 gross surplus + 5 mixed income + 1 other net production tax = 46**. With the extra *synthetic* fact that imports embody 5 of returning home VA and no additional net product tax, origin becomes **51 domestic + 57 foreign + 8 net tax = 116**. Without that fact, 57 is not identified. If the subcontractor's books are missing, publish **36 known VA + 42 traced imports + 8 known net taxes + 30 untraced = 116**, not 66 domestic VA. The total 30 untraced is its purchased output, not its eventual domestic contribution.

Run `python3 accounting_fixture.py` in this folder (Python standard library). Seven tests cover [006's](../006-gvc-foundations/README.md) original tax-free 100 example, the invoice/tax/margin and compensation split, returned content and unknown origin, a missing tier, rejection of double demand, a signed loss, and rejection of inconsistent independent income evidence. The deliberately small integer fixture assumes no inventories, no FX movements and no direct final imports; it is not a general IO engine.

## 4. Minimum evidence to publish a project line

Retain project/lot/segment, parent-child input ID, period, accrual vs cash status, price/currency basis, buyer, producer residence and separate ownership status, stated product taxes and recoverability, measured inputs/output, and source/date/page per field. Mark **observed / modelled / not available / not applicable**; record explicit evidence for a zero. If output and input are observed but payroll is not, GVA may be identified while its income split is not. A residual for unobserved inputs is not “profit”. Reconcile by lot before cross-project aggregation; report untraced amounts and signed discrepancies against P. Use [017's IO method](../017-input-output/README.md) for a labelled sensitivity where appropriate. Affiliation and payments to households need other records; household allocation is a subsequent stage, not a consequence of this identity.

## Dated primary-source record

Consulted **22 December 2026**. Dated paraphrases and section locators are archived here; no external dataset or document binary redistributed or used in the fixture.

- UN et al., [*System of National Accounts 2008*, chapter 6, §§6.49–6.67](https://unstats.un.org/unsd/nationalaccount/docs/SNA2008.pdf#page=159): distinguishes basic, producer and purchaser valuations, recoverable VAT and trade/transport margins. [§§6.74–6.84](https://unstats.un.org/unsd/nationalaccount/docs/SNA2008.pdf#page=162) defines GVA as basic-price output less purchaser-price intermediates and connects resident production and net product taxes to GDP. These statistical identities are applied to allocated contract segments, not treated as project data.
- Eurostat, [*National supply, use and input-output tables*, methodology and concepts](https://ec.europa.eu/eurostat/cache/metadata/en/naio_10_n_esms.htm): generation-of-income rows distinguish compensation, other net production taxes, gross surplus and mixed income; net measures exclude fixed-capital consumption.
- OECD, [*Guide to OECD TiVA Indicators*, 2023 edition, §5.19, IMGR_DVA](https://stats.oecd.org/wbos/fileview2.aspx?IDFile=76b1b8e3-95ca-43af-a3ee-f60e07f18ca0#page=30) and [TiVA overview](https://www.oecd.org/en/topics/sub-issues/trade-in-value-added.html): domestic VA can return in imports; intercountry tables estimate VA origins in final demand. These are country/industry accounts, not data on a project or a beneficial owner.
