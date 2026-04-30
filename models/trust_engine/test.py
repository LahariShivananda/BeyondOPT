from final_score import calculate_final_trust

data = {
    "location": "unusual",
    "vpn": True,
    "distance": 200,
    "known_ip": False,
    "amount": 15000,
    "recipient": "new",
    "frequency": "high",
    "typing_speed": "fast",
    "swipe_behavior": "weird",
    "time_taken": 120,
    "transaction_time": "night",
    "login_status": "success",
    "account_age": 1
}

result = calculate_final_trust(data)

print("Trust Score:", result["trust_score"])
print("Decision:", result["decision"])
print("Reasons:")
for r in result["reasons"]:
    print("-", r)