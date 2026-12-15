# Statistical analysis status

Implemented: exact paired binary McNemar helper; hand-checked confusion/removal/rate calculations; seeded grouped paired bootstrap confidence intervals and effect estimates. FiQA is clustered by query; RAGTruth by source. Never count nested claims or related responses as independent experimental samples.

The run summary reports E5 minus E1 fixed-denominator residual-rate differences, eligible group count and 95% bootstrap intervals. Missing/invalid claims, failed records and abstentions retain separate coverage. No inference of statistical significance or general research effectiveness is justified by the smoke sample.

Before final testing, approve the primary endpoint(s), formal supported-retention/non-inferiority margins, sample-size assumptions, test direction, handling of missingness and multiplicity correction for confirmatory comparisons. Broader ablations are exploratory unless preregistered. McNemar is appropriate only for matched binary endpoints, not arbitrary per-claim rate differences. Automated reference errors remain a source of uncertainty beyond sampling intervals.

GPU computation is appropriate for sufficiently large batched analyses; the current small scalar bootstrap is justified CPU bookkeeping because transfer/startup overhead would dominate. No artificial GPU utilization claim is made for statistical bookkeeping.
