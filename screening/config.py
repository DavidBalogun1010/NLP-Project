SCORE_WEIGHTS = {
    "skills": 0.40,
    "qualifications": 0.25,
    "experience": 0.20,
    "similarity": 0.15,
}
SCORE_CONFIGURATION = "illustrative-v1"
WEIGHT_TOLERANCE = 1e-9


def validate_score_weights(weights):
    if set(weights) != set(SCORE_WEIGHTS):
        raise ValueError(f"Weights must contain exactly: {', '.join(SCORE_WEIGHTS)}")
    if any(value < 0 for value in weights.values()):
        raise ValueError("Score weights must be non-negative.")
    if abs(sum(weights.values()) - 1.0) > WEIGHT_TOLERANCE:
        raise ValueError("Score weights must sum to 1.0.")