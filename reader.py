"""Run a frozen extractive Transformer on document-question pairs. No training."""

import os

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
import time

import torch
from transformers import AutoModelForQuestionAnswering, AutoTokenizer

MODEL = "deepset/minilm-uncased-squad2"
REVISION = "934656cdda79824eabf503ed56e15c01ddbdbe3f"


def load():
    torch.set_num_threads(4)
    tok = AutoTokenizer.from_pretrained(
        os.getenv("QA_MODEL", MODEL), revision=REVISION, use_fast=True
    )
    model = AutoModelForQuestionAnswering.from_pretrained(
        os.getenv("QA_MODEL", MODEL), revision=REVISION
    ).eval()
    return tok, model


def predict(question, context, tok, model):
    enc = tok(
        question,
        context,
        truncation="only_second",
        max_length=384,
        stride=128,
        return_overflowing_tokens=True,
        return_offsets_mapping=True,
        padding=True,
        return_tensors="pt",
    )
    inputs = {k: v for k, v in enc.items() if k in tok.model_input_names}
    start = time.perf_counter()
    with torch.inference_mode():
        out = model(**inputs)
    best = (-float("inf"), 0, 0)
    null = []
    for k in range(len(enc["input_ids"])):
        s = out.start_logits[k].numpy()
        e = out.end_logits[k].numpy()
        seq = enc.sequence_ids(k)
        cls = enc["input_ids"][k].tolist().index(tok.cls_token_id)
        null.append(float(s[cls] + e[cls]))
        for i in range(len(seq)):
            if seq[i] != 1:
                continue
            for j in range(i, min(i + 30, len(seq))):
                if seq[j] != 1:
                    break
                score = float(s[i] + e[j])
                if score > best[0]:
                    best = (
                        score,
                        int(enc["offset_mapping"][k, i, 0]),
                        int(enc["offset_mapping"][k, j, 1]),
                    )
    return {
        "answer": context[best[1] : best[2]],
        "start": best[1],
        "end": best[2],
        "span_score": best[0],
        "null_score": min(null),
        "margin": best[0] - min(null),
        "windows": len(null),
        "seconds": time.perf_counter() - start,
    }
