import pandas as pd
from faker import Faker
import random
from datetime import timedelta

fake = Faker()
data = []

# Pool of 20 users
users = [
    'j_mason', 'a_smith', 'admin_01', 'system', 'guest_99',
    'b_jones', 'c_taylor', 'd_brown', 'e_wilson', 'f_davis',
    'g_miller', 'h_moore', 'i_jackson', 'k_white', 'l_harris',
    'm_martin', 'n_thompson', 'o_garcia', 'p_martinez', 'q_robinson'
]

print("Generating synthetic cyber logs...")

# Generate normal background noise
for _ in range(9800):
    user = random.choice(users)
    status = random.choice(["SUCCESS", "FAILED"])
    data.append({
        "event_id": fake.uuid4(),
        "timestamp": fake.date_time_between(start_date="-30d", end_date="now"),
        "user_account": user,
        "ip_address": fake.ipv4(),
        "action": "LOGIN_ATTEMPT",
        "result_status": status
    })

# Suspicious pattern 1 - BOT SPEED: rapid fire from same IP
bot_ip = fake.ipv4()
bot_time = fake.date_time_between(start_date="-5d", end_date="now")
for i in range(50):
    data.append({
        "event_id": fake.uuid4(),
        "timestamp": bot_time + timedelta(seconds=i * 2),
        "user_account": "admin_01",
        "ip_address": bot_ip,
        "action": "LOGIN_ATTEMPT",
        "result_status": "FAILED"
    })

# Suspicious pattern 2 - SUSPICIOUS VELOCITY: slower but still too fast for human
suspicious_ip = fake.ipv4()
suspicious_time = fake.date_time_between(start_date="-10d", end_date="-5d")
for i in range(20):
    data.append({
        "event_id": fake.uuid4(),
        "timestamp": suspicious_time + timedelta(seconds=i * 30),
        "user_account": "j_mason",
        "ip_address": suspicious_ip,
        "action": "LOGIN_ATTEMPT",
        "result_status": "FAILED"
    })

# Suspicious pattern 3 - second bot targeting a different account
bot_ip_2 = fake.ipv4()
bot_time_2 = fake.date_time_between(start_date="-2d", end_date="now")
for i in range(30):
    data.append({
        "event_id": fake.uuid4(),
        "timestamp": bot_time_2 + timedelta(seconds=i * 3),
        "user_account": "system",
        "ip_address": bot_ip_2,
        "action": "LOGIN_ATTEMPT",
        "result_status": "FAILED"
    })

df = pd.DataFrame(data)
df = df.sample(frac=1).reset_index(drop=True)
df.to_csv("cyber_metrics/seeds/raw_network_logs.csv", index=False)
print(f"Saved {len(df)} rows to seeds/raw_network_logs.csv")
print(f"Bot 1 (admin_01) IP: {bot_ip}")
print(f"Suspicious (j_mason) IP: {suspicious_ip}")
print(f"Bot 2 (system) IP: {bot_ip_2}")