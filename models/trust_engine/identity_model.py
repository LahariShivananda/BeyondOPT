def calculate_identity_score(data):
    score = 0
    reasons = []

    # Login success
    if data.get("login_status") == "success":
        score += 15
    else:
        score -= 20
        reasons.append("Failed login attempt")

    # Account age
    age = data.get("account_age", 0)

    if age > 2:
        score += 10
    else:
        score -= 5
        reasons.append("New account with low history")

    return score, reasons