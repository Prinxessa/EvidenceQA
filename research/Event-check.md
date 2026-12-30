# Event check experiment

At margin 6 compare the type check alone with both checks enabled. Use ./Start.command in one terminal and python3 verify_live.py in another. The script asks the server for candidates, applies both rules locally, checks the active server policy on the original prompts and refreshes research/verification.csv. Run python3 verify_benchmark.py offline to rescore saved candidates. For repeated answer strings this replay uses the first occurrence because the benchmark lacks offsets.

| Set | Type only | Both | Unsupported before / after | Unnecessary refusals before / after |
|---|---:|---:|---:|---:|
| Previously inspected | 10/12 | 12/12 | 2 / 0 | 0 / 0 |
| Additional hand-written cases | 11/12 | 11/12 | 1 / 0 | 0 / 1 |
| Stored benchmark | 296/400 | 295/400 | 32 / 32 | 44 / 45 |

The new rule looks for matching event words near a candidate and rejects contact methods for location questions. It cannot verify logical entailment. It rejected “Friday” when the question used “results” and the supporting sentence used “scores”. The new examples are diagnostic. The earlier set informed rule design. Benchmark negatives are relative to their labeled source. Keep the rule optional. The original dashboard and report retain their original policies.
