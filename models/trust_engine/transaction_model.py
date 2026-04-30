def calculate_transaction_score(data):
    score = 0
    reasons = []

    amount = data.get("amount", 0)

    # 1. Amount logic
    if amount < 2000:
        score += 10
    elif amount > 10000:
        if data.get("recipient") == "new":
            score -= 15
            reasons.append("High amount to new recipient")
        else:
            score -= 5
            reasons.append("High transaction amount")

    # 2. Recipient logic
    if data.get("recipient") == "trusted":
        score += 10
    else:
        score -= 10
        reasons.append("New recipient detected")

    # 3. Frequency logic
    if data.get("frequency") == "normal":
        score += 5
    else:
        score -= 5
        reasons.append("Unusual transaction frequency")

    return score, reasons