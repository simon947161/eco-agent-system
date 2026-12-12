# Execution receipt — A/B

- Device HOME-GPU-01; Windows host DESKTOP-4G9A341.
- Workspace is not a git repository; existing files were not modified. New work is isolated under work/env-compute-001-ab, then committed to its dedicated remote branch.
- Base main 9eb7577e145e76161f9f1cd8509348b19c2904cc.
- Branch research/env-compute-001-ab-20261212.
- ACK: https://github.com/simon947161/eco-agent-system/issues/226#issuecomment-7641213743
- Python: 3.14.4.
- Final command: python -m unittest -v test_observation_contract.py
- Final result: 8 tests, all ok, exit 0; 0.000 s reported unittest test time.
- Test iteration: initial ZHD reference assertion failed (test expected 2.3077 m while implemented published expression returned 2.279000998956403 m for the stated synthetic inputs). Checked units/input and corrected the expected reference to 2.2790 m; rerun passed. Formula was not changed to make the test pass.
- Actual final log: all eight cases passed, including metadata rejection, synthetic/live separation, UTC, finite values, positive-input guards, and synthetic ZHD/PWV-factor calculations.
- Read-only host reachability command: PowerShell Resolve-DnsName for data.gnss.ga.gov.au and gws.geodesy.ga.gov.au. Both returned “Access is denied.” No source request or data transfer occurred. An earlier preflight reported name-resolution failure; current evidence only establishes that this host could not verify DNS reachability.
- No external sample successfully acquired, no source/model/training data downloaded, no real observation run, no GPU compute.
- observation_contract.py validates metadata only. It is not a Vernier, GNSS, satellite or weather adapter.
