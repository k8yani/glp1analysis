# Science in Service

## Community Health · v0.1.0 · 14 December 2026

Read ramadan.html and south-asian.html. Each includes a pilot report, proposed protocol, printable manuscript, poster and community discussion guide. AI assisted extraction, synthesis and implementation. No independent clinical review, duplicate screening or prospective registration. Do not distribute the guides as approved clinical materials.

Run python3 community_analysis.py to validate inputs and regenerate community.csv, then python3 community.py to refresh the existing static pages. Python 3.9+, standard library. The full build below also runs these stages. Inputs are published summary statistics embedded in community_analysis.py. Risk counts are reconstructed, cohort person-years are transcribed. See each manuscript for provenance, exclusions and uncertainty.

### Review priorities

- Check the diary definitions, attrition and reconstructed counts against full reports. Have a second reviewer independently extract data before expanding the synthesis.
- Check Table 3 against the cohort paper and assess overlap with the earlier CARRS publication. Review applicability with a cardiovascular epidemiologist.
- Ask a diabetes clinician to review fasting language and a community partner to test comprehension. Record names only with consent, version reviewed, requested revisions and date. Do not claim review or reach without documentation.

## GLP-1 medicines

Independent working paper 001, version 1.1.0, 14 December 2026. AI-assisted, no external review. Author: Mohammad Kiyani. No institutional endorsement. See report.txt and sources.txt for context and primary citations.

## Preview and deployment

Extract site.zip together and open index.html. The library, search and article run offline. GitHub Pages serves the repository root. Preserve CNAME.

## Reproduce

Use a fresh environment with Python 3.14 (tested on Windows 3.14.6). From this directory run:

    python -m venv .venv
    .venv/Scripts/python -m pip install -r requirements.txt
    .venv/Scripts/python analysis.py
    .venv/Scripts/python -m unittest -v
    .venv/Scripts/python build.py

On Linux or macOS use .venv/bin/python. analysis.py needs only the standard library. build.py regenerates the website, PDFs, source.zip and results.csv. Packaging timestamps and PDF metadata may differ. Narrative numbers and poster prose were edited manually for this fixed release. Recheck them if input changes. Edit report.txt, sources.txt, template.html and figures.py before rebuilding. The build generates site.zip automatically. Edit library_site.py and site.css for navigation and search.

## Audit trail

Input select.csv transcribes people, not episodes, from Lincoff et al. NEJM (2023) doi:10.1056/NEJMoa2307563 Tables 2 and 4. The drug and placebo columns use fixed randomized denominators 8803 and 8801 in analysis.py. Table 2 rows omit published p because the original Cox tests require event times. Table 4 includes selected overall, GI, gallbladder, kidney, pancreatic and malignancy outcomes. No unpublished patient data. No systematic search or registration. See report.txt for exclusions and limitations.

Output results.csv adds randomized denominators, unadjusted two-sided Fisher p on selected safety rows, arm percentages, difference per 1000 with lower and upper 95% limits, and descriptive crude risk ratios. remaining is the complement of GI within adverse-event stops. Confidence limits combine Wilson bounds by Newcombe method 10. Validate Fisher and Wilson against SciPy, inspect the sign-symmetry and partition tests and compare all counts with the publication. The analysis does not estimate survival models or causal mediation.

## Public repository

https://github.com/k8yani/glp1analysis
