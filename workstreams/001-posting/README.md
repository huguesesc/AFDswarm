# AFD CIFRE req10804: posting audit

**Checked 22 December 2026 UTC.** The [French AFD vacancy](https://afd.csod.com/ux/ats/careersite/5/home/requisition/10804?c=afd&lang=fr-FR) was retrievable and identified the economics-department call on inequalities, infrastructure and international value chains, published 13 November 2026. Retrieval does not test whether the application form accepts a submission.

## Deadline: three different signals

| Source in the official posting | What it actually says |
|---|---|
| Mission introduction | “jusqu'au 31 janvier 2027” |
| After the person specification | “Date limite de candidature au 15 février 2027” |
| Embedded job-advertisement metadata, `JobPosting.ValidThrough` | `2027-01-14T00:00:00`; no time zone specified |

Both official URL variants returned all three signals. **Use 31 January as the application deadline specified by the project brief, not 15 February.** The earlier **14 January** field adds a practical risk: it may concern listing visibility, but we could not verify which date controls the portal. Aim to have the dossier ready by **13 January** as a precaution, not as an official deadline. The [UNjobs mirror](https://unjobs.org/vacancies/1794632632764) reproduces January in the opening, omits February and has a generic closing-date disclaimer. It does not resolve the discrepancy. No one was contacted.

## Research and role

The question is who captures infrastructure spending across design, equipment, construction and operations, and which workers and households benefit. Build an incidence framework; apply it to AFD projects using project, firm, household/employment and qualitative evidence; identify design choices that affect benefit sharing; support ECO's distributional analyses; and present findings to operational and academic audiences. Technical counterparts include AFD's Energy Division. Africa and Latin America are priorities, not predetermined study sites. Specific cases are to be agreed with AFD.

Three-year CDD, conditional on ANRT approval; AFD estimates 6–12 months between application and starting. The posting specifies first-year doctoral enrolment at an authorised French institution, with international cotutelle possible. Its location field says France. The [AFD CIFRE FAQ](https://www.afd.fr/fr/les-theses-cifre-un-dispositif-specifique-pour-les-doctorants) specifies the **Paris headquarters**, with short missions abroad possible; this is not a promise of work based at a field site.

## Application checklist

1. Full CV.
2. Thesis project developed with the prospective supervisor, **10 pages including bibliography**: context and question, literature, research strands, timetable, methods, candidate field sites, host laboratory and doctoral school.
3. Commitment letter from the prospective supervisor affiliated with a French research laboratory.
4. Master's transcripts.
5. Writing sample: a dissertation extract, working paper or article.

## Verification and limits

Raw response bodies were saved privately; no third-party page or personal material is republished. The table records SHA-256 of the downloaded bytes, not a promise that dynamic HTML yields the same hash on a later visit. Run `python3 verify_posting.py` with the two locally downloaded official HTML files to check the substantive fields instead. No application, upload or login was attempted.

| Source | HTTP | Access UTC | Bytes | SHA-256 |
|---|---:|---|---:|---|
| [official-fr](https://afd.csod.com/ux/ats/careersite/5/home/requisition/10804?c=afd&lang=fr-FR) | 200 | 2026-12-22T01:19:40Z | 16446 | `8991e57298a6e1448cd6cc02d6d8b7d0fc172cedcd69a34837e1805ffe7c9610` |
| [official-default](https://afd.csod.com/ux/ats/careersite/5/home/requisition/10804?c=afd) | 200 | 2026-12-22T01:19:43Z | 16435 | `c028d153aabb47b4a4cbae1a8deb43aeb5f400dd5ee6b038d3c6b75b8753f2dd` |
| [unjobs](https://unjobs.org/vacancies/1794632632764) | 200 | 2026-12-22T01:19:56Z | 58114 | `d7eba9f6fa918da2a2e05e5ddd3c888812531170895ec6268ffcaa36a81e7d18` |
| [afd-faq](https://www.afd.fr/fr/les-theses-cifre-un-dispositif-specifique-pour-les-doctorants) | 200 | 2026-12-22T01:20:06Z | 81523 | `06560398394a8853c97cfa8236ae56ad889bcc7334d89d86c60476e63535412d` |
