# Plastic Waste Recovery in Indonesia under Six Policy Scenarios for PET, HDPE and PP

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-2.3.5-blue.svg)](https://numpy.org/)
[![Monte Carlo](https://img.shields.io/badge/Monte%20Carlo-10000%20draws-teal.svg)](#computation)

## Overview

Replication files for *Polymer-Specific Plastic Waste Recovery in Indonesia: Material Flow Constraints and Policy Implementation Thresholds*.

The model compares post-consumer material accepted by domestic recyclers with total waste generated for PET, HDPE and PP in 2024. The denominator includes post-industrial waste. Receipts precede processing losses. The scenarios describe assumed performance and do not predict actual policy effects.

## Reproduce the study

Download and extract the full repository or clone it with Git. From the repository root, run these commands in a fresh Python 3.12 environment.

```sh
python -m pip install -r requirements.txt
python run_all.py
```

Tested with Python 3.12.16, NumPy 2.3.5 and Matplotlib 3.10.8. Run with assertions enabled. The scripts regenerate the CSVs in [results](results/) and graphics in [figures](figures/). Use a clean copy for comparison. Font substitution and plot metadata may affect figure appearance or file hashes across computers.

After a successful run, the last line reads `All numerical regression checks passed for the supplied inputs.`

## Source data and assumptions

[SWI’s report page](https://sw-indo.com/collection-and-recycling-rate-index-of-plastic-waste-in-indonesia/) links the 2024 national study published in 2025. Page numbers below refer to the printed report.

| File | Provenance and use |
| --- | --- |
| [polymer_baseline.csv](data/polymer_baseline.csv) | Tables 10 and 11, p. 49. Industrial receipts equal combined input less post-consumer input. Order is PET, HDPE, PP. |
| [scenario_parameters.csv](data/scenario_parameters.csv) | Supplementary Table S1. Each of S0 through S5 has three rows in the same polymer order. Bounds and intervention modes are assumptions. S0 modes use rounded source fractions. |
| [format_inputs.csv](data/format_inputs.csv) | Table 10, p. 49. Format-specific waste and input for Figure 1 and the PET bottle supply test. These categories overlap the polymer totals. Do not sum the formats. |
| [S4_source.csv](data/S4_source.csv) | Supplementary Table S4. Rough-sorting prices from Figures 10–13 and 15, pp. 25–28 and 30. The third column gives the authors’ interpretation. No prices enter the simulation. |

National totals in [verify.py](scripts/verify.py) come from SWI Tables 10–11. The separate estimate of 3.12 million tonnes is from pp. 42–43. The model uses the detailed HDPE amount of 929,423 tonnes. The Executive Summary percentages are a separate sensitivity case reconstructed from rounded shares.

## Computation

1. [reproduce_primary_results.py](scripts/reproduce_primary_results.py) samples 10,000 rows per scenario with NumPy’s triangular sampler, PCG64 and seed 42. Its six consecutive matrices have three columns each. The code produces the primary summary and all five figures in PNG and TIFF.
2. [verify.py](scripts/verify.py) restarts that stream, applies the inverse triangular transform, and compares every value in the primary summary with absolute tolerance 1e-7. It checks published results and creates the supporting tables. These checks apply to the supplied data and parameter order.
3. The main comparison uses independent draws. The common-percentile check reuses a percentile across scenarios for the same polymer and iteration. The 5th and 95th percentiles describe uncertainty under the chosen distributions.

## Output guide

| Article item | Files |
| --- | --- |
| Table 1 and Table S1 | [scenario_parameters.csv](data/scenario_parameters.csv) and [S1.csv](results/S1.csv) give the numerical assumptions for the six mechanisms described in Table 1. |
| Table 2 and Table S3 | [Table2.csv](results/Table2.csv) and [S3.csv](results/S3.csv) |
| Table 3, Figures 2–3 | [primary_simulation_summary.csv](results/primary_simulation_summary.csv) gives tonnes/year and percentage changes. [Table3_shares.csv](results/Table3_shares.csv) gives percentages and intervals. Divide tonnes by 1,000 for Table 3. Rows are stored in scenario order. |
| Table 4, Figures 4–5 | [Table4.csv](results/Table4.csv) and [diagnostics.csv](results/diagnostics.csv) |
| Tables S2, S5 and S6 | [S2.csv](results/S2.csv), [S2_bounds.csv](results/S2_bounds.csv), [S5.csv](results/S5.csv) and [S6.csv](results/S6.csv) |
| Mean check | [analytic_checks.csv](results/analytic_checks.csv) compares sampled means with triangular expectations. |
| Graphics | [Five figures](figures/) in PNG and TIFF format |

The sensitivity case labelled “wider bounds” retains the S0 modes. The PET, HDPE and PP lower limits are 0.45, 0.13 and 0.08. Upper limits are 0.62, 0.30 and 0.25. The exact-mode case uses reported post-consumer input divided by waste. The alternative-weight case multiplies 5,543,019 tonnes by 11%, 22% and 41%, then rounds each mass separately.

## Interpretation of checks

The comparison of S5 with S3 uses the simulated S0 mean of 922,688 tonnes/year. The integrated package must realise 54.79% of its assumed incremental receipts to equal the S3 mean. If PET and HDPE each realise half their gains, the remaining requirement is approximately 333,000 tonnes of PP per year.

The restricted S2 calculation uses reported receipts of 924,591 tonnes/year as its reference. It holds HDPE, PP and non-bottle PET receipts at their reported levels and caps PET at 450,888 tonnes/year. The unrestricted S2 simulation exceeded the PET ceiling in 5,099 draws. No HDPE or PP throughput ceiling is imposed. SWI reports PE-family and PP flakes output capacity, which cannot establish an HDPE-specific input limit.

The numerical checks establish consistency with the published inputs. They cannot independently validate SWI estimates, the assumed intervention rates or the causal effects of policies.

## Authors

- Maulida Boru Butar Butar
- Emirul Bahar
- Ayub Prasetyo
- Tatya Atyanti Paramastri

Department of Industrial Engineering,
Faculty of Industrial Technology,
Universitas Gunadarma, Indonesia.
