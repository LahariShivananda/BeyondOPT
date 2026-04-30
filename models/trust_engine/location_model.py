def calculate_location_score(data):
    score = 0
    reasons = []

    # 1. Location check
    if data.get("location") == "usual":
        score += 10
    else:
        score -= 10
        reasons.append("Unusual location detected")

    # 2. VPN check
    if data.get("vpn"):
        if data.get("location") == "unusual":
            score -= 15
            reasons.append("VPN used in unusual location")
        else:
            score -= 5
            reasons.append("VPN detected")

    # 3. Distance check
    if data.get("distance", 0) > 100:
        score -= 5
        reasons.append("Large distance from last login")

    # 4. Known IP
    if data.get("known_ip"):
        score += 10
    else:
        score -= 5
        reasons.append("Unknown IP address")

    return score, reasons