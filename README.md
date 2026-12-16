# Science in Service

[Live website](https://scienceinservice.com/) · Independent student-led health research and education. Research pilots and guides await independent review.

## Repository map

- [docs/](docs/) — published website, article pages, datasets, PDFs and download archives. GitHub Pages serves this folder.
- [research/glp1/](research/glp1/) — SELECT analysis, input data, manuscript source, citations, figure code and tests.
- [research/community/](research/community/) — Ramadan and South Asian pilot research, shared analysis, data and page generator.
- [guides/levothyroxine/](guides/levothyroxine/) — medication guide source.
- [website/](website/) — shared site generator, template and stylesheet.
- [build.py](build.py) — single build entry point.

Edit sources, then rebuild; do not hand-edit generated files in docs/. Local review drafts are excluded from published archives.

## Community Health · v0.1.0 · 14 December 2026

Read [ramadan.html](docs/ramadan.html) and [south-asian.html](docs/south-asian.html). Each includes a pilot report, proposed protocol, printable manuscript, poster and community discussion guide. AI assisted extraction, synthesis and implementation. No independent clinical review, duplicate screening or prospective registration. Do not distribute the guides as approved clinical materials.

Run `python3 research/community/community_analysis.py` to validate inputs and regenerate the pilot CSV, then `python3 build.py --html-only` to refresh published pages. Python 3.9+, standard library. The full build below also runs these stages. Inputs are trials.csv (PMIDs, diary denominators, percentages and reported ratios), cohort.csv (PMCID, table, cases, person-years and adjusted ratios) and screening.csv (PMCID, BMI cutoff and sensitivity). Source locations are transcribed from existing project references, pending independent verification. Risk counts are reconstructed, cohort person-years are transcribed. See each manuscript for provenance, exclusions and uncertainty.

### Review priorities

- Check the diary definitions, attrition and reconstructed counts against full reports. Have a second reviewer independently extract data before expanding the synthesis.
- Check Table 3 against the cohort paper and assess overlap with the earlier CARRS publication. Review applicability with a cardiovascular epidemiologist.
- Ask a diabetes clinician to review fasting language and a community partner to test comprehension. Record names only with consent, version reviewed, requested revisions and date. Do not claim review or reach without documentation.

## GLP-1 medicines

Independent working paper 001, version 1.1.0, 14 December 2026. AI-assisted, no external review. Author: Mohammad Kiyani. No institutional endorsement. See research/glp1/report.txt and research/glp1/sources.txt for context and primary citations.

## Preview and deployment

Open docs/index.html or extract docs/site.zip and open index.html. The library, search and article run offline. GitHub Pages serves main /docs. Preserve docs/CNAME and docs/.nojekyll.

## Reproduce

For pinned scientific dependencies and PDF generation, use a fresh environment with Python 3.14 (tested on Windows 3.14.6). From this directory run:

    python -m venv .venv
    .venv/Scripts/python -m pip install -r requirements.txt
    .venv/Scripts/python research/glp1/analysis.py
    .venv/Scripts/python -m unittest research.glp1.test_analysis -v
    .venv/Scripts/python build.py

On Linux or macOS use .venv/bin/python. analysis.py needs only the standard library. build.py regenerates the website, PDFs, source.zip and results.csv. Packaging timestamps and PDF metadata may differ. The report template and poster use metrics.py. Computed values are formatted at rendering time. Direct quotations of external study estimates, study descriptions and interpretations still require human source checks. A change to the GLP-1 data, calculation, narrative or PDF source requires a full build. The initial pdf-source.txt fingerprint corresponds to the retained December PDFs and unchanged rendered text. Never update the fingerprint by hand to skip the full build. Edit research/glp1/report.txt, research/glp1/sources.txt, website/template.html and research/glp1/figures.py before rebuilding. The build generates site.zip automatically. Edit website/library_site.py and website/site.css for navigation and search.

For a standard-library-only rebuild that retains the existing PDFs, run `python3 build.py --html-only`. Use the full build if the manuscript or poster changes.

## Medication education

[Levothyroxine](docs/levothyroxine.html) is a plain-language guide with references to clinical guidance and prescribing information. AI-assisted, awaiting independent clinical review.

## Audit trail

Input select.csv transcribes people, not episodes, from Lincoff et al. NEJM (2023) doi:10.1056/NEJMoa2307563 Tables 2 and 4. The drug and placebo columns use fixed randomized denominators 8803 and 8801 in analysis.py. Table 2 rows omit published p because the original Cox tests require event times. Table 4 includes selected overall, GI, gallbladder, kidney, pancreatic and malignancy outcomes. No unpublished patient data. No systematic search or registration. See report.txt for exclusions and limitations.

Output results.csv adds randomized denominators, unadjusted two-sided Fisher p on selected safety rows, arm percentages, difference per 1000 with lower and upper 95% limits, and descriptive crude risk ratios. remaining is the complement of GI within adverse-event stops. Confidence limits combine Wilson bounds by Newcombe method 10. Validate Fisher and Wilson against SciPy, inspect the sign-symmetry and partition tests and compare all counts with the publication. The analysis does not estimate survival models or causal mediation.

## Public repository

https://github.com/k8yani/scienceinservice

## Commit style

Use brief, specific messages for each logical change (for example, `Update guides` or `Refine analysis`).

## Community website

The public question box is a preview. It does not submit forms or persist question text.
Edit website/languages.csv (pipe-delimited UTF-8), community_site.py, community.js and community.css.
The public interface and short topic summaries include English, Arabic, Urdu and Bengali.
Long English text can use optional browser translation where available. Check translations with bilingual reviewers before distribution.
Use Python 3.9–3.14 for the standard-library build and run
`python3 -m unittest test_site community_portal.test_portal -v` from the full workspace.
The public source archive intentionally omits the private portal. Run just test_site there.
