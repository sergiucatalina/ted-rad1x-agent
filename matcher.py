import re

# Rad1x core value propositions and keywords
# These reflect the capabilities described at https://rad1x.com/
RAD1X_CRITERIA = {
    # Very specific to Rad1x — strong signal (15 pts each)
    "high_value": [
        r"\broot cause analysis\b",
        r"\broot-cause analysis\b",
        r"\bobservability\b",
        r"\bpredictive assurance\b",
        r"\bnetwork correlation\b",
        r"\b(mttr|mean time to repair|mean time to restore)\b",
        r"\btelemetry ingestion\b",
        r"\bservice modeling\b",
        r"\bgraph.based topology\b",
        r"\bautomated remediation\b",
        r"\bnetwork assurance\b",
        r"\banomal(y|ies) detection\b",
    ],
    # Broad relevance — good signal (8 pts each)
    "medium_value": [
        r"\bnetwork monitoring\b",
        r"\bit operations\b",
        r"\btelecommunications? operations?\b",
        r"\bfault management\b",
        r"\bperformance monitoring\b",
        r"\bhybrid cloud monitoring\b",
        r"\bsla compliance\b",
        r"\bincident management\b",
        r"\balert.*noise reduction\b",
        r"\bservice assurance\b",
        r"\bnetwork management\b",
        r"\bai.?ops\b",
        r"\boperations? support system\b",
        r"\bbusiness support system\b",
        r"\bnetwork operations cent(er|re)\b",
        r"\bnetwork operations centre\b",
        r"\bevent correlation\b",
        r"\bsynthetic monitoring\b",
        r"\bdeep packet inspection\b",
        r"\btelemetry\b",
        r"\btracing\b",
    ],
    # Sector indicators — mild signal (3 pts each)
    "sectors": [
        r"\btelecom(munications?)?\b",
        r"\btelco\b",
        r"\bdigital infrastructure\b",
        r"\bcloud native\b",
        r"\b5g\b",
        r"\b4g\b",
        r"\bnetwork infrastructure\b",
    ]
}

def get_text(field):
    """Extract English text from a multilingual TED field."""
    if not field:
        return ""
    if isinstance(field, dict):
        # Prefer English
        if 'eng' in field:
            return field['eng']
        # Otherwise join all available text
        return " ".join(str(v) for v in field.values())
    return str(field)


def score_tender(tender):
    """
    Scores a tender based on its title and description suitability for Rad1x.
    Uses whole-word regex matching to avoid false positives.
    """
    title = get_text(tender.get("notice-title")).lower()
    desc_glo = get_text(tender.get("description-glo")).lower()
    desc_proc = get_text(tender.get("description-proc")).lower()

    full_text = f"{title} {desc_glo} {desc_proc}"

    score = 0
    matches = []

    for pattern in RAD1X_CRITERIA["high_value"]:
        if re.search(pattern, full_text):
            score += 15
            # Clean up pattern for display
            keyword = pattern.replace(r"\b", "").replace("(", "").replace(")", "").replace("?", "").replace("\\", "")
            matches.append(keyword.strip())

    for pattern in RAD1X_CRITERIA["medium_value"]:
        if re.search(pattern, full_text):
            score += 8
            keyword = pattern.replace(r"\b", "").replace("(", "").replace(")", "").replace("?", "").replace("\\", "")
            matches.append(keyword.strip())

    for pattern in RAD1X_CRITERIA["sectors"]:
        if re.search(pattern, full_text):
            score += 3
            keyword = pattern.replace(r"\b", "").replace("(", "").replace(")", "").replace("?", "").replace("\\", "")
            matches.append(keyword.strip())

    return score, list(set(matches))


def is_suitable(tender, threshold=8):
    """
    Returns True if the tender scores above the threshold.
    Threshold of 8 = at least one medium-value keyword match (8 pts),
    or any high-value keyword match (15 pts).
    """
    score, matches = score_tender(tender)
    return score >= threshold, score, matches
