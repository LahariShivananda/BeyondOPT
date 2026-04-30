def calculate_behavior_score(data):
    score = 0
    reasons = []

    # Typing speed
    if data.get("typing_speed") == "normal":
        score += 10
    else:
        score -= 10
        reasons.append("Unusual typing pattern detected")

    # Swipe behavior
    if data.get("swipe_behavior") == "normal":
        score += 5
    else:
        score -= 5
        reasons.append("Abnormal swipe behavior")

    # Time taken for transaction
    if data.get("time_taken", 0) < 60:
        score += 5
    else:
        score -= 5
        reasons.append("Unusual delay in transaction")

    # Transaction time (day/night)
    if data.get("transaction_time") == "usual":
        score += 5
    else:
        score -= 5
        reasons.append("Transaction at unusual time")

    return score, reasons