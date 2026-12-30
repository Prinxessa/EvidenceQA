# EvidenceQA · Live test record

The question “What is the Aurora Fellowship application fee?” used the built-in guides. At threshold 6 the reader proposed “two recommendation letters” with margin 6.94. The type check rejected that phrase because it contained no recognizable price.

| Type check off | Type check on |
|---|---|
| ![Returned candidate](screenshots/image%2820261229-165930%29.webp) | ![Abstained](screenshots/image%2820261229-170213%29.webp) |

Run python3 challenge.py from the project directory while the Study server runs on port 8767. Each run refreshes research/challenge.csv with 24 responses. Questions 1–6 are new negative checks, 7–8 reproduce known failures and 9–12 are answerable controls. Inspect the reason column to distinguish retrieval misses from model refusals and type checks. REVIEW marks a disagreement with the reference. This diagnostic set includes known cases and is separate from the benchmark.

The check changed two known cases and none of the six new ones. “By email” describes a communication method. The date 15 March 2027 describes the closing date for applications. Neither answers the question asked.
