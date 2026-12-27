import re
from collections import Counter

# Transparent heuristic baseline. Replace/augment with a multimodal LLM classifier
# after the source adapter provides permitted video/audio access.
REACTION_WORDS = {
    "what", "no", "bro", "oh", "wow", "wait", "crazy", "insane", "damn",
    "help", "why", "how", "seriously", "really", "stop", "run", "lets go",
    "let's go", "bruh", "omg", "screaming", "unbelievable", "impossible"
}
LAUGH_WORDS = {"haha", "hahaha", "lol", "lmao", "laugh", "laughing"}
def score_segment(text: str, duration: float) -> tuple[int, str]:
    low = text.lower()
    words = re.findall(r"[a-z']+", low)
    hits = sum(1 for w in words if w in REACTION_WORDS)
    laughs = sum(1 for w in words if w in LAUGH_WORDS)
    exclaims = low.count("!") + low.count("?")
    short_burst = 1 if 5 <= len(words) <= 45 else 0
    raw = 35 + min(hits * 8, 24) + min(laughs * 10, 20) + min(exclaims * 3, 12) + short_burst * 8
    score = max(25, min(96, raw))
    reasons = []
    if hits: reasons.append("strong reaction language")
    if laughs: reasons.append("laughter cue")
    if exclaims: reasons.append("high-expression punctuation")
    if short_burst: reasons.append("compact, clip-friendly speech")
    return score, ", ".join(reasons) or "speech segment worth reviewing"

def build_candidates(segments: list[dict], min_seconds=15, max_seconds=45, limit=10) -> list[dict]:
    if not segments:
        return []
    # Merge adjacent transcript segments into windows around a high-signal utterance.
    candidates = []
    for i, seg in enumerate(segments):
        start = max(0.0, seg["start"] - min(5.0, max_seconds * .15))
        end = min(segments[-1]["end"], max(seg["end"], start + min_seconds))
        if end - start > max_seconds:
            end = start + max_seconds
        text = " ".join(x["text"] for x in segments
                        if x["start"] < end and x["end"] > start).strip()
        if not text:
            continue
        score, reason = score_segment(text, end - start)
        candidates.append({"start": round(start, 2), "end": round(end, 2),
                           "score": score, "text": text, "reason": reason})
    # Sort by score and suppress overlapping near-duplicates.
    candidates.sort(key=lambda x: x["score"], reverse=True)
    chosen = []
    for c in candidates:
        if all(c["end"] <= x["start"] or c["start"] >= x["end"] for x in chosen):
            chosen.append(c)
        if len(chosen) >= limit:
            break
    return sorted(chosen, key=lambda x: x["start"])
