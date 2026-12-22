# Network capacity sensitivity experiment

This is a separate, exploratory extension of the 240-run queueing pilot. The 30 seeds (2001–2030) differ from the pilot seeds. The extension adds 180 FIFO runs in 90 matched pairs. No patients or hardware were involved. The model was chosen to test a specific capacity crossing. The results cannot estimate population prevalence.

## Reproduction
Use a clean extracted copy with Python 3.12.16 (standard library only). Do not use Python -O. Run these commands in the extracted folder.

    python3 verify.py
    python3 run.py
    python3 verify.py

The middle command overwrites the nine generated CSVs. SHA256SUMS.txt covers those outputs. The unmodified original_pilot.py is included for comparison only. The extension imports model.py, which retains the original queue logic, adds the 16 jobs/s option, names event files by capacity, and retains one trace per configuration for seed 2001. run.py controls capacity, repeats and interval calculations.

## Outputs
- runs.csv records full per-run counts and percentages. Emergency is the alarm class. Demand low/mid/high means 8/16/48 jobs/s. Trace hashes identify matched exogenous input tuples.
- pairs.csv contains percentage-point changes at 250 minus 200 messages/s. A reversal requires a strictly positive DDR difference and strictly negative TADR difference for that seed.
- summary.csv gives equal-weight means, paired differences and marginal percentile intervals with linear quantile interpolation. Reversal counts repeat across metrics within each demand group. Do not sum them. The same seeds are reused across demand levels.
- Six trace files contain event-level records for seed 2001, including unfinished jobs. Fixed simulated service times are independent of Python execution times.
- verify.py checks pairing, nested alarm ratios, seed 2001 trace counts and hashes. run.py also checks the difference identity.

