<h1 align="center">ReconDiff</h1>
<p align="center">Compare two Nmap XML reports and see which changes the retest can actually confirm.</p>

<p align="center">
  <a href="#quick-start"><img alt="Quick start" src="https://img.shields.io/badge/Quick%20start-48d9c3?style=for-the-badge"></a>
  <a href="#use-cases"><img alt="Use cases" src="https://img.shields.io/badge/Use%20cases-24364c?style=for-the-badge"></a>
  <a href="docs/demo.html"><img alt="Demo output" src="https://img.shields.io/badge/Demo%20output-24364c?style=for-the-badge"></a>
  <a href="tests"><img alt="Tests" src="https://img.shields.io/badge/Tests-24364c?style=for-the-badge"></a>
</p>

![ReconDiff • report generated from the included samples](docs/demo.png)

## Quick start

Use Python 3.10+ from the repository root. The demo uses the standard library and reads saved XML files offline.

```sh
python recondiff.py compare samples/baseline.xml samples/retest.xml --report report.html
```

Open `report.html` in a browser. Compare it with the [reference output](docs/demo.html). Both [baseline](samples/baseline.xml) and [retest](samples/retest.xml) are synthetic. Remove the report option for terminal output alone.

## Use cases

| Retest question | Evidence in the demo | Decision |
| --- | --- | --- |
| Was SSH closed? | TCP 22 was excluded from the second scan | Not retested |
| Was the old listener removed? | TCP 80 changed from open to closed | Now closed from this vantage point |
| Was software replaced? | TCP 443 gained a product label | Service detail changed, confirm separately |
| What became reachable? | TCP 8443 moved from closed to open | Newly open |
| Did the host move? | Two addresses appear only once each | Review host identity |

## How to read the evidence

Each comparison uses an exact IP address and TCP port. Confirm the same machine and network vantage point before treating a state change as remediation. A missing row outside declared scan coverage counts as a coverage gap. Missing details inside coverage or unknown coverage stay unclear. Aggregated port summaries cannot establish an individual port state here.

For your own review, place the two saved reports under `private/` and replace the sample paths. Use complete Nmap XML files up to 16 MB with one unique IP per host. This version compares explicit TCP entries, omits UDP and leaves hosts with no explicit ports in either file out of the per-port table. It relies on the supplied scan metadata. Check scan completion separately.

## Verification

```sh
python -m unittest discover -s tests
```

[recondiff.py](recondiff.py) reads and compares XML. [report.py](report.py) renders the terminal summary and standalone report. [Tests](tests/test_recondiff.py) exercise the fixture pair, ambiguous states, coverage gaps, invalid roots and HTML escaping.

[Back to quick start ↑](#quick-start)
