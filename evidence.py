"""Conservative sentence-level checks for English place and time questions."""
import re
from study import decide

EVENTS = {
    "notification": r"\b(?:acceptance|admission letters?|offer letters?|decisions?|results?|notifi\w*|outcomes?)\b",
    "meeting": r"\b(?:meet|meets|meeting|meetings|met|convene\w*|gather\w*)\b",
    "interview": r"\binterview\w*\b",
    "opening": r"\b(?:open\w*|begin\w*|start\w*)\b",
    "deadline": r"\b(?:deadline|due|until|close\w*)\b",
}

def clause(b):
    text = b["text"]
    i, j = b["start"], b["end"]
    if text[i:j] != b["answer"]:
        raise ValueError("Candidate and document offsets differ")
    boundary = r"[.!?;]\s+|\s+(?:but|while|whereas)\s+"
    left = re.split(boundary, text[:i], flags=re.I)[-1]
    right = re.split(boundary, text[j:], maxsplit=1, flags=re.I)[0]
    return (left + b["answer"] + right).strip()

def evaluate(q, b, threshold, guard, verify):
    answer, reason = decide(q, b, threshold, guard)
    if not verify or not answer:
        return answer, reason
    question = q.strip().lower()
    if not question.startswith(("where ", "when ")):
        return answer, reason
    if question.startswith("where ") and re.fullmatch(
        r"(?:(?:via|by|through)\s+)?(?:e-?mail|phone|telephone|text message|sms|post|mail)",
        answer.strip(" ."), re.I
    ):
        return None, "The candidate describes a contact method. It does not establish a meeting place."
    evidence = clause(b)
    for event, pattern in EVENTS.items():
        if re.search(pattern, question):
            if (event == "notification" and re.search(r"\bresults?\b", question)
                    and re.search(r"\bscores?\b.{0,45}\b(?:publish|releas|announc)\w*", evidence, re.I)):
                break
            if not re.search(pattern, evidence, re.I):
                return None, f"The passage containing this answer lacks a {event} cue. Check whether it describes the requested event."
            break
    return answer, reason
