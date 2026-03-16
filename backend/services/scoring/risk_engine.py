from models.conflict import ConflictEvent

# Multi-factor risk score — implement EXACTLY as specified in PRD Section 5.5
WEIGHTS = {
    "event_count":    0.20,   # Normalized count of active events in zone
    "severity":       0.30,   # Max severity / 5.0
    "escalation":     0.25,   # Velocity of escalation (score delta over time)
    "gdelt_tone":     0.10,   # abs(avg GDELT tone score) / 10.0
    "nuclear":        0.10,   # Binary: nuclear signal present in event keywords
    "troop_movement": 0.05,   # Binary: troop/military movement keywords detected
}

def calculate_escalation_velocity(zone_events: list[ConflictEvent]) -> float:
    """Calculates velocity based on average escalation_delta."""
    if not zone_events: return 0.0
    deltas = [e.escalation_delta for e in zone_events]
    avg = sum(deltas) / len(deltas)
    return min(max(avg / 10.0, 0.0), 1.0)

def calculate_avg_gdelt_tone(zone_events: list[ConflictEvent]) -> float:
    """Calculates tone score based on GDELT raw data."""
    tones = []
    for e in zone_events:
        if e.source == "GDELT" and e.raw_data and "tone" in e.raw_data:
            try:
                tones.append(abs(float(e.raw_data["tone"])))
            except (ValueError, TypeError):
                continue
    if not tones: return 0.5 # Neutral
    avg = sum(tones) / len(tones)
    return min(avg / 10.0, 1.0)

def any_nuclear_keywords(zone_events: list[ConflictEvent]) -> bool:
    keywords = ["nuclear", "nuke", "atomic", "radiation", "icbm"]
    for e in zone_events:
        text = (e.title + " " + e.description).lower()
        if any(k in text for k in keywords):
            return True
    return False

def any_troop_movement_keywords(zone_events: list[ConflictEvent]) -> bool:
    keywords = ["troop", "battalion", "deployment", "military movement", "convoy"]
    for e in zone_events:
        text = (e.title + " " + e.description).lower()
        if any(k in text for k in keywords):
            return True
    return False

def calculate_regional_risk_score(zone_events: list[ConflictEvent]) -> float:
    """
    Returns float 0.0–100.0.
    """
    if not zone_events:
        return 0.0

    event_count_score    = min(len(zone_events) / 10.0, 1.0)
    severity_score       = max(e.severity for e in zone_events) / 5.0
    escalation_score     = calculate_escalation_velocity(zone_events)
    gdelt_tone_score     = calculate_avg_gdelt_tone(zone_events)
    nuclear_score        = 1.0 if any_nuclear_keywords(zone_events) else 0.0
    troop_movement_score = 1.0 if any_troop_movement_keywords(zone_events) else 0.0

    raw = (
        WEIGHTS["event_count"]    * event_count_score    +
        WEIGHTS["severity"]       * severity_score        +
        WEIGHTS["escalation"]     * escalation_score      +
        WEIGHTS["gdelt_tone"]     * gdelt_tone_score      +
        WEIGHTS["nuclear"]        * nuclear_score         +
        WEIGHTS["troop_movement"] * troop_movement_score
    )

    return round(min(max(raw * 100, 0.0), 100.0), 2)
