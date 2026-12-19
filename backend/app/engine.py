"""Transparent demonstration-only contextual speed heuristic; not a certified model."""
from dataclasses import dataclass

CURVE_FACTOR = {"straight": 0, "gentle": 0.12, "moderate": 0.28, "sharp": 0.48}
SURFACE_FACTOR = {"dry": 0, "damp": 0.12, "wet": 0.23, "gravel": 0.3, "icy": 0.48, "damaged": 0.35}
WEATHER_FACTOR = {"clear": 0, "cloudy": 0.02, "light rain": 0.08, "heavy rain": 0.2, "fog": 0.2, "snow": 0.3, "strong wind": 0.1}


def recommend_speed(*, speed_limit: int, curvature: str = "straight", surface: str = "dry",
                    weather: str = "clear", visibility_m: int = 1000, construction: bool = False,
                    severity: int = 1, distance_m: int = 2000, road_type: str = "rural road",
                    current_speed: float = 60) -> dict:
    """Return advisory, categorized risk, factors, preparation buffer, and rationale.

    The adjustment coefficients are transparent configurable prototype heuristics. No braking
    physics, legal speed approval, collision prediction, or real-world safety certification.
    """
    limit = max(10, int(speed_limit))
    adjustments: list[tuple[str, float, str]] = []
    if curvature in CURVE_FACTOR and CURVE_FACTOR[curvature]:
        adjustments.append(("Road curvature", CURVE_FACTOR[curvature], f"{curvature.title()} curve ahead"))
    if surface in SURFACE_FACTOR and SURFACE_FACTOR[surface]:
        adjustments.append(("Road surface", SURFACE_FACTOR[surface], f"{surface.title()} surface"))
    if weather in WEATHER_FACTOR and WEATHER_FACTOR[weather]:
        adjustments.append(("Weather", WEATHER_FACTOR[weather], f"{weather.title()} weather"))
    if visibility_m < 300:
        adjustments.append(("Visibility", .35, f"Very limited visibility ({visibility_m} m)"))
    elif visibility_m < 700:
        adjustments.append(("Visibility", .2, f"Reduced visibility ({visibility_m} m)"))
    elif visibility_m < 1000:
        adjustments.append(("Visibility", .08, f"Visibility is {visibility_m} m"))
    if construction:
        adjustments.append(("Construction", .2, "Active construction zone"))
    severity_factor = max(0, min(5, severity)) * .07
    if severity_factor:
        adjustments.append(("Hazard severity", severity_factor, f"Hazard severity {severity}/5"))
    if distance_m < 200:
        adjustments.append(("Proximity", .14, "Hazard is very close"))
    elif distance_m < 500:
        adjustments.append(("Proximity", .08, "Hazard is approaching"))

    total = min(.82, sum(f for _, f, _ in adjustments))
    advisory = min(limit, max(15, int(round(limit * (1-total) / 5) * 5)))
    score = min(100, round(total * 100))
    risk = "critical" if score >= 65 else "high" if score >= 42 else "moderate" if score >= 20 else "low"
    priority = "critical" if risk == "critical" else "urgent" if risk == "high" else "caution" if risk == "moderate" else "informational"
    action = "Slow down safely and prepare to stop if conditions require." if risk in ("high", "critical") else "Ease off early and keep a generous following distance." if risk == "moderate" else "Maintain a cautious speed and continue monitoring conditions."
    buffer = max(120, int(3 * current_speed / 3.6 + 2.5 * max(1, severity) + 60))
    safe_react = distance_m >= buffer
    reason = "Advisory is below the official limit because " + (", ".join(label.lower() for _, _, label in adjustments) if adjustments else "the current conditions are clear") + "."
    return {
        "advisory_speed": advisory, "official_limit": limit, "risk_level": risk,
        "risk_score": score, "warning_priority": priority, "suggested_action": action,
        "explanation": reason, "factors": [{"name": n, "contribution": round(v*100), "detail": d} for n,v,d in adjustments],
        "preparation_distance_m": buffer, "distance_to_hazard_m": max(0, distance_m),
        "sufficient_reaction_time": safe_react, "urgency": "Prepare now" if distance_m < buffer else "Advance notice",
        "road_type": road_type, "prototype_notice": "Prototype advisory only — not certified, legally approved, or a guarantee of safety."
    }
