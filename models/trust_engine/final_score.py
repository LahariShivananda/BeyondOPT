from models.trust_engine.location_model import calculate_location_score
from models.trust_engine.transaction_model import calculate_transaction_score
from models.trust_engine.behavior_model import calculate_behavior_score
from models.trust_engine.identity_model import calculate_identity_score


def normalize_score(raw_score):
    """
    Convert raw score to 0–100 scale
    """
    # assume min = -100, max = +100
    normalized = int((raw_score + 100) / 2)
    
    # clamp values
    if normalized > 100:
        return 100
    if normalized < 0:
        return 0
    
    return normalized


def decision_engine(score):
    if score >= 80:
        return "APPROVED"
    elif score >= 50:
        return "FINGERPRINT REQUIRED"
    else:
        return "HIGH RISK - CAPTURE IMAGE"


def calculate_final_trust(data):
    # Individual scores
    loc_score, loc_reasons = calculate_location_score(data)
    txn_score, txn_reasons = calculate_transaction_score(data)
    beh_score, beh_reasons = calculate_behavior_score(data)
    id_score, id_reasons = calculate_identity_score(data)

    # Combine
    raw_score = loc_score + txn_score + beh_score + id_score

    # Normalize
    trust_score = normalize_score(raw_score)

    # Decision
    decision = decision_engine(trust_score)

    # Combine reasons
    reasons = (
        loc_reasons +
        txn_reasons +
        beh_reasons +
        id_reasons
    )

    return {
        "trust_score": trust_score,
        "decision": decision,
        "reasons": reasons
    }