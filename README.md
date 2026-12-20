# IoHT congestion control and authentication | Reproducibility archive v1.0
Companion to “Congestion Control, Security, and Authentication in Resource-Constrained Internet of Healthcare Things Networks: A Critical Review” by Rahul Kumar and Prashant Kumar.

## Reproduce the exploratory model
Extract the entire ZIP and open a terminal in this directory. Use CPython 3.12.16 (tested on Linux). Only the standard library is required. Run the following offline command.

    python reproduce.py

On Windows, use py -3.12 reproduce.py if needed. Do not edit archived CSVs in a spreadsheet before verification. Byte comparisons are sensitive to line endings and Python versions. The script verifies the manifest, copies code/run_pilot.py into a temporary directory, runs 240 simulations, checks the matched design and compares all 11 CSVs with results/. Temporary files are discarded. To retain new outputs, copy run_pilot.py to an empty folder and run it there. The model writes beside its script.

## Results and interpretation
See Model.md for the workload, queues, deadlines and limitations. The eight settings combine two network loads, two background session rates and two scheduling policies. Verification remains enabled. This pilot covers part of the proposed joint evaluation. All input events are synthetic. There are no patient records or device measurements.

Under high network load and FIFO, mean timely alarm reception was 84.06% at both rates. Increasing session jobs from 8 to 48 per second reduced mean timely authenticated delivery from 79.38% to 0.61%. The paired mean change was −78.77 percentage points (95% percentile interval −79.58 to −77.87). This contrast is recomputed in reproduce.py. The scheduler comparisons do not show simultaneous improvement in timely reception and deterioration in timely acceptance.

## Files and definitions
- results/run_metrics.csv contains one row per matched seed and setting. Seeds 1001–1030 each occur eight times. The emergency and routine prefixes distinguish traffic classes. G counts generated messages, R received messages, D timely receptions and T timely acceptances. PDR, DDR, TADR and L equal 100 times R/G, D/G, T/G and (D−T)/G respectively.
- UMAR, VFAR and IFRR measure accepted invalid medical attempts, accepted valid feedback and rejected invalid feedback, respectively, as percentages of each presented cohort N. Each cohort has accepted, rejected and pending counts. UMAR_upper counts all pending invalid attempts as eventual acceptances to bound the unresolved fraction. It is not a confidence limit.
- results/summary.csv gives unweighted means across 30 seeds. review/pilot_table.csv contains the manuscript's seven displayed percentages per setting, transcribed from the supplied PDF. The summary additionally reports routine DDR.
- results/paired_effects.csv reports priority minus FIFO in percentage points. Each interval uses 5,000 resamples of the 30 matched differences with RNG seed 812 and sorted positions 125 and 4875 (one-based).
- results/trace_*.csv contains seed 1001 only. Filename order is network load, session demand, policy. The id encodes seed, event kind and sequence. gen, rx, presented and decision are seconds from start. Blank timestamps indicate an unreached or inapplicable stage. An empty accepted field can also indicate a session job with no security verdict. dropped indicates network admission loss.

## Review evidence
The review folder includes the four original PubMed queries of 7 December 2026 and their PMID occurrences (243 across streams, 229 distinct). stream_reconciliation.csv and audit_summary.json document historical accounting. Source names point to the original local archive. register_identifiers.csv contains 3,933 bibliographic records, with blank identifier fields where unavailable. The review used purposive selection. These rows are not a count of independent eligible studies.

provisional_QA.csv contains aggregate ratings from the manuscript for 89 historical candidates and 11 separate appraisals after the 19 December sensitivity audit. Y means adequate reporting, P partial, N absent, NA inapplicable and U unverified. No new ratings were assigned. The 11 are separate from the historical register counts. The complete later search, source-level appraisals, full texts, abstracts and native commercial exports are outside this package. The original IEEE, ACM and Web of Science queries remain unconfirmed. Screening and study-level judgments cannot be independently reproduced from this subset. Author confirmation remains pending.

SHA256SUMS.txt covers every file except itself. This archive has no assigned repository DOI. Authors should confirm redistribution rights and choose license terms before release.

## Search translation
The initial PubMed requests and recorded translations differ. See review/pubmed_phrase_warnings.csv for the 11 warning instances across four streams. The search response files contain both the translated terms and the identifiers. These historical responses are preserved as recorded. A new search can produce a different result.

## Scope and verification
Use python reproduce.py at the repository root. Disable conversion of line endings when comparing raw bytes. The script also runs verify_review.py. Eligibility and bibliographic linkage are separate questions. Of 41 publication-level proposals for specific claims, 22 directly match a reference in Review-5. Of 48 qualitative proposals, 14 match. Nonmatches do not imply exclusion. The full review register and both reviewer workbooks are outside this public package. The files contain no signed reviewer decisions.
