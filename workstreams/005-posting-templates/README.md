# 005 | Does the 15 February date settle req10804’s deadline?

**No.** The same 15 February 2027 closing line appears in all three public notices examined. Only the infrastructure notice gives 31 January 2027 in its introductory paragraph; the closest peer leaves the date in that sentence as **XXX**. The infrastructure job’s machine-readable expiry is earlier still: **14 January 2027 at 00:00:00, with no timezone**. These are observations about what the site published, not tests of what its application system will accept.

**Decision for the project:** retain **31 January** as the brief’s working deadline, not a verified last possible submission date. Aim to have the dossier ready **before 14 January**, as an internal safeguard, and recheck the public listing. Do not rely on the common February wording for an extension. No application, employer contact, account or test submission was made.

### What the three postings actually say

All dates below are for 2027 unless otherwise noted. Links open the employer’s French-language public pages, not reposts.

| Official requisition | Posted (2026)¹ | Date in opening passage² | Late deadline line | Structured expiry¹ |
|---|---|---|---|---|
| [10804: inequality, infrastructure and international value chains](https://afd.csod.com/ux/ats/careersite/5/home/requisition/10804?c=afd&lang=fr-FR) | 13 Nov | 31 Jan | 15 Feb | 14 Jan 00:00:00 |
| [10806: climate and environmental migration](https://afd.csod.com/ux/ats/careersite/5/home/requisition/10806?c=afd&lang=fr-FR) | 13 Nov | No corresponding passage found | 15 Feb | 14 Jan 00:00:00 |
| [10823: diversification in low-carbon value chains](https://afd.csod.com/ux/ats/careersite/5/home/requisition/10823?c=afd&lang=fr-FR) | 25 Nov | Literal placeholder, `XXX` | 15 Feb | 20 Jan 23:59:59 |

¹ Exact published keys are `DatePosted` and `ValidThrough` in the public HTML’s `JobPosting` JSON-LD; the timestamps have no UTC offset. No access to a live database setting or rule enforcing closure was available. Metadata precedes the February language in each case but might be syndicated, stale, or operational: these possibilities cannot be distinguished here.  
² Target and low-carbon peer use an otherwise matching sentence in the introduction. Migration opens directly with its research problem; missing means missing **in that location**, not absence of an application date elsewhere.

### What looks shared, and what must not be borrowed

- All three repeat the February line and the same stray editing remark after the FAQ link. That is strong evidence of reused **wording**, not proof that the date itself was mistaken, formally extended or superseded. Three postings are not three independent confirmations of a deadline for 10804.
- Target and low-carbon peer repeat the submission-to-start estimate of six months to one year, conditional on ANRT agreement. This is a lag from application to employment, not an application deadline, automatic award or promised start date. The exact passage was not found in the migration notice.
- In those same two notices, the five-item dossier block is identical after markup/whitespace normalization: complete CV, supervisor-developed proposal (10 pages **including** bibliography), commitment letter from a supervisor in a French lab, master’s transcripts, and writing sample. The [machine comparison](observed.json) records the identical digest for that block. Shared template does **not** mean optional.
- Migration is a useful counterexample: its proposal instructions instead specify 12–15 pages, excluding appendices and bibliography, and request a separate account of the fit with the lab and doctoral school. Do not use its length or its annex instructions for 10804.
- The target’s actual research question is how firms and project segments divide infrastructure value and how that affects household incomes and inequality. Its low-carbon peer examines productive diversification, e.g., which emerging economies can enter battery or photovoltaic manufacturing. Their common department and application instructions do not make those interchangeable research briefs.

### Scope, provenance and repeatability

This is a purposive public comparison, not an exhaustive census or an estimate of template use across AFD. Search terms combined AFD, CIFRE, 2027, January/February, and topic terms; sites mirroring the same requisition were not independent observations. Included: the target and both distinct contemporaneous French AFD CIFRE pages located (IDs above; posted in November 2026), using the same French locale for all three. Read the job-description HTML embedded in each original response and compare placement, not just date tokens.

[Observed fields, URLs and SHA-256 checksums](observed.json) refer to captures made on **22 December 2026 at 01:22:36 UTC**. Raw HTML copies are retained outside this public repository; permission to redistribute entire postings was not established. `raw_sha256` pins the response bytes; `text_sha256` pins the normalized job description, so a page-wrapper change need not be mistaken for a change to the vacancy. `dossier_digest` covers the shared five-item block only; null denotes no match to this specific block, not a missing dossier.

The [standard-library reproduction script](verify.py) works offline on three saved HTML files named after their numeric IDs. To fetch fresh public copies, run it against an **empty private directory outside the repository**:

```sh
python3 verify.py --capture-dir /path/to/new-private-folder --fetch
python3 verify.py --capture-dir /path/to/new-private-folder
```

The checks print their extracted fields and flag differences from this dated comparison. For the original captures, all date, lag-language, dossier, formatting-rule and repeated-footer checks passed. A later difference is a reason to inspect a changed source, not automatically a bug or an amended deadline.
