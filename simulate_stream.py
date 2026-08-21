#!/usr/bin/env python3
"""
FraudGuard AI — Real-Time Transaction Stream Generator
Sends realistic UPI payments & coordinated multi-hop fraud swarms to the FastAPI backend.
"""

import time
import random
import sys
import urllib.request
import json

API_URL = "http://localhost:8088/api/v1/transactions/evaluate"

# Safe Legitimate Profiles
SAFE_USERS = [
    {"sender_id": "ananya_r@oksbi", "sender_name": "Ananya R.", "avg": 850.0, "city": "Bangalore"},
    {"sender_id": "rahul_sharma@okaxis", "sender_name": "Rahul Sharma", "avg": 1400.0, "city": "Delhi"},
    {"sender_id": "sneha_patel@okhdfc", "sender_name": "Sneha Patel", "avg": 2200.0, "city": "Mumbai"},
    {"sender_id": "deepak_n@icici", "sender_name": "Deepak N.", "avg": 600.0, "city": "Pune"},
    {"sender_id": "arjun_v@paytm", "sender_name": "Arjun V.", "avg": 1100.0, "city": "Chennai"}
]

SAFE_MERCHANTS = [
    {"receiver_id": "swiggy@hdfcbank", "receiver_name": "Swiggy UPI", "amt_range": (180.0, 950.0)},
    {"receiver_id": "zomato@icicibank", "receiver_name": "Zomato Orders", "amt_range": (250.0, 1200.0)},
    {"receiver_id": "amazon_pay@axisbank", "receiver_name": "Amazon India", "amt_range": (450.0, 4800.0)},
    {"receiver_id": "uber_india@sbi", "receiver_name": "Uber Rides", "amt_range": (120.0, 750.0)},
    {"receiver_id": "bigbasket@hdfcbank", "receiver_name": "BigBasket Grocery", "amt_range": (800.0, 3200.0)}
]

# Attack Chain Profiles (Campaign #024)
FRAUD_VICTIMS = [
    {"sender_id": "VICTIM_RAJESH_01", "sender_name": "Rajesh V. (Target)", "avg": 1500.0, "city": "Mumbai"},
    {"sender_id": "VICTIM_PRIYA_02", "sender_name": "Priya S. (Victim)", "avg": 1200.0, "city": "Bangalore"},
    {"sender_id": "VICTIM_AMIT_03", "sender_name": "Amit K. (Victim)", "avg": 1100.0, "city": "Chennai"}
]

MULE_CHAIN = [
    {"receiver_id": "MULE_LAYER1_001", "receiver_name": "Mule Hub A (Karan M.)"},
    {"receiver_id": "MULE_LAYER2_002", "receiver_name": "Mule Layer B (Vikram T.)"},
    {"receiver_id": "FOREIGN_SINK_99", "receiver_name": "Offshore Terminal Sink"}
]

def send_transaction(payload):
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"error": str(e)}

def main():
    print("=" * 75)
    print("  FRAUDGUARD AI — LIVE STREAM TRANSACTION GENERATOR")
    print("  Streaming continuous live payments to http://localhost:8000")
    print("=" * 75)

    tx_count = 0
    try:
        while True:
            # 80% Safe Traffic, 20% Coordinated Attack Swarms
            is_fraud = (random.random() < 0.25)

            if is_fraud:
                victim = random.choice(FRAUD_VICTIMS)
                mule = random.choice(MULE_CHAIN)
                amount = round(random.uniform(45000.0, 49999.0), 2)
                payload = {
                    "sender_id": victim["sender_id"],
                    "sender_name": victim["sender_name"],
                    "receiver_id": mule["receiver_id"],
                    "receiver_name": mule["receiver_name"],
                    "amount": amount,
                    "historical_avg_amount": victim["avg"],
                    "transactions_last_hour": random.randint(4, 8),
                    "seconds_since_last_txn": random.uniform(15.0, 45.0),
                    "geo_jump_km": random.uniform(350.0, 750.0),
                    "geo_city": victim["city"],
                    "channel": "UPI_APP"
                }
            else:
                user = random.choice(SAFE_USERS)
                merchant = random.choice(SAFE_MERCHANTS)
                amount = round(random.uniform(*merchant["amt_range"]), 2)
                payload = {
                    "sender_id": user["sender_id"],
                    "sender_name": user["sender_name"],
                    "receiver_id": merchant["receiver_id"],
                    "receiver_name": merchant["receiver_name"],
                    "amount": amount,
                    "historical_avg_amount": user["avg"],
                    "transactions_last_hour": random.randint(1, 2),
                    "seconds_since_last_txn": random.uniform(300.0, 18000.0),
                    "geo_jump_km": 0.0,
                    "geo_city": user["city"],
                    "channel": "UPI_APP"
                }

            res = send_transaction(payload)
            tx_count += 1

            if "error" in res:
                print(f"[{tx_count:04d}] ERROR: Could not reach backend ({res['error']}). Is FastAPI running on port 8000?")
                time.sleep(2)
                continue

            dec = res.get("decision", "UNKNOWN")
            risk = res.get("risk_score", 0.0)
            lat = res.get("latency_ms", 0.0)
            c_name = res.get("matched_campaign_name") or "None"

            if dec == "BLOCK":
                tag = "\033[91m[BLOCKED]\033[0m"
            elif dec == "STEP_UP":
                tag = "\033[93m[STEP-UP]\033[0m"
            else:
                tag = "\033[92m[ALLOWED]\033[0m"

            print(f"[{tx_count:04d}] {tag:<18} INR {payload['amount']:>8,.2f} | {payload['sender_name'][:14]:<14} -> {payload['receiver_name'][:16]:<16} | Risk: {risk:.2f} | SLA: {lat:.1f}ms | Match: {c_name[:24]}")

            # Sleep randomly between 1.0 and 2.5 seconds
            time.sleep(random.uniform(1.2, 2.8))

    except KeyboardInterrupt:
        print("\n--> Stream generator stopped.")

if __name__ == "__main__":
    main()
