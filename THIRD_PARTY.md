# Third-party sources and attribution

- **SQuAD 2.0 dataset**: Pranav Rajpurkar, Robin Jia and Percy Liang (2018), *Know What You Don't Know: Unanswerable Questions for SQuAD*. https://aclanthology.org/P18-2124/ . Original data: https://rajpurkar.github.io/SQuAD-explorer/ and https://github.com/rajpurkar/SQuAD-explorer . Dataset distributed under **CC BY-SA 4.0**, https://creativecommons.org/licenses/by-sa/4.0/ . The local evaluation.json and displayed examples are selected subsets; article titles and question IDs preserve attribution. The redistributed dataset and subset remain under CC BY-SA 4.0. Wikipedia source article material retains applicable attribution/license requirements.
- **Official evaluator**: copied unchanged from https://raw.githubusercontent.com/rajpurkar/SQuAD-explorer/master/evaluate-v2.0.py . Upstream attribution retained; no ownership of this script is claimed.
- **Reader weights**: deepset/minilm-uncased-squad2, https://huggingface.co/deepset/minilm-uncased-squad2 . Model card specifies CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . Revision 934656cdda79824eabf503ed56e15c01ddbdbe3f. Weights are downloaded by the runtime, not included in this package. No modifications or new model training.
- **MiniLM research**: Wenhui Wang et al. (2020), https://arxiv.org/abs/2002.10957 .
- **Selective QA research**: Amita Kamath, Robin Jia and Percy Liang (2020), https://aclanthology.org/2020.acl-main.503/ . Cited background; its learned calibrator is not reproduced.

The report, generated plots and project scripts document this specific experiment. All measured results come from the preserved prediction records. External papers' results are not presented as project measurements. AI assistance is disclosed in the report and README.

## Additional reader and evaluation
- RoBERTa QA weights from [deepset](https://huggingface.co/deepset/roberta-base-squad2), revision adc3b06f79f797d1c575d5479d6f5efe54a9e3b4, CC BY 4.0. Weights are downloaded separately and used without training.
- The expanded records reference the same SQuAD 2.0 development release by question ID. Dataset-derived examples retain CC BY-SA 4.0. The public release can be obtained via reproduce15.py.
