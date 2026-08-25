# Fingerprint Matching — Benchmark Results

Mode: **synthetic**  |  Subjects: **60**  |  Images: **180**
Pairs tested: **180 genuine**, **300 impostor**

## Accuracy & error rates (at threshold = 0.12)
| Metric | Value |
|---|---|
| Accuracy | **95.83%** |
| False Accept Rate (FAR) | **0.00%** |
| False Reject Rate (FRR) | **11.11%** |

## Equal Error Rate (EER)
The threshold where FAR and FRR are closest (a standard single-number summary of a biometric system's discriminative power):
- EER ≈ **0.61%** at threshold **0.065**

## Performance
| DB size (enrolled voters) | Avg. comparison latency | Throughput |
|---|---|---|
| 10 | 1.26 ms | 79.34 id/sec |
| 50 | 1.283 ms | 15.59 id/sec |
| 100 | 1.269 ms | 7.88 id/sec |
| 180 | 1.29 ms | 4.31 id/sec |

## Resume-ready lines
- Built a fingerprint-based biometric identity verification pipeline (OpenCV ORB + Hamming matching) achieving **95.8% accuracy** with **0.00% FAR** and **11.11% FRR** on 480 test pairs.
- Achieved an Equal Error Rate of **0.61%**, benchmarked against a generated fingerprint-pattern dataset.
- Averaged **1.29 ms** per 1:N fingerprint comparison at 180 enrolled voters, sustaining ~4.31 identifications/sec.
- Designed and enforced a server-side "one voter, one vote" constraint, blocking 100% of simulated duplicate-vote and duplicate-enrollment attempts in testing.

*(Numbers above are generated directly by this script into `report.json` — re-run with `--data-dir` pointing at the real SOCOFing dataset before using these in your resume/portfolio.)*
