import json
import pandas as pd

BASE_CSV = "energy_2026_cleaned.csv"
OUT_CSV = "energy_2026_with_houses.csv"
OUT_PAYLOAD = "house_chart_payload.json"

base_df = pd.read_csv(BASE_CSV)

BILLS = [
    {
        "building": "House_1_Satish_Kumar",
        "start": "2026-08-13",
        "end": "2026-09-13",
        "kwh": 127.0,
        "md_kw": 2.25,
        "pf": 0.90,
    },
    {
        "building": "House_2_Annapoorna",
        "start": "2026-09-09",
        "end": "2026-10-09",
        "kwh": 122.0,
        "md_kw": 1.00,
        "pf": 1.00,
    },
    {
        "building": "House_3_Ramesh_Gowda",
        "start": "2026-05-11",
        "end": "2026-06-11",
        "kwh": 332.31,
        "md_kw": 3.82,
        "pf": 0.99,
    },
]

HOURS = [0, 6, 12, 18, 23]
new_rows = []
idx = 1

for b in BILLS:
    days = pd.date_range(b["start"], b["end"], freq="D")
    daily_kwh = b["kwh"] / len(days)
    avg_watts = round((daily_kwh * 1000.0) / 24.0, 2)
    peak_watts = round(b["md_kw"] * 1000.0, 2)

    for dt in days:
        for hr in HOURS:
            active_w = peak_watts if hr in (12, 18) else avg_watts
            ts = int(dt.replace(hour=hr).timestamp())
            new_rows.append({
                "ID": f"bill_{b['building']}_{idx}",
                "Timestamp": ts,
                "Date": dt.strftime("%d/%m/%Y"),
                "Time": f"{hr:02d}:00:00",
                "ErrorFlag": 0,
                "SensorNumber": 1,
                "Voltage A": 230.0,
                "Voltage B": 0.0,
                "Voltage C": 0.0,
                "Current A": int(round(active_w / (230.0 * max(b["pf"], 0.1)))),
                "Current B": 0,
                "Current C": 0,
                "Current L": 0,
                "ActivePower A": active_w,
                "ActivePower B": 0.0,
                "ActivePower C": 0.0,
                "ApparentPower A": round(active_w / max(b["pf"], 0.1), 2),
                "ApparentPower B": 0.0,
                "ApparentPower C": 0.0,
                "PowerFactor A": b["pf"],
                "PowerFactor B": 0.0,
                "PowerFactor C": 0.0,
                "Frequency A": 50,
                "Frequency B": 0,
                "Frequency C": 0,
                "Building": b["building"],
                "QualityFlag": False,
            })
            idx += 1

combined_df = pd.concat([base_df, pd.DataFrame(new_rows)], ignore_index=True)
combined_df.to_csv(OUT_CSV, index=False)

# Build ready-to-merge chart payload for the 3 houses
payload = {
    "building_names": [b["building"] for b in BILLS],
    "building_summary": [],
    "sensor_data": {},
    "daily_data": {},
    "hourly_data": {},
}

for b in BILLS:
    sub = combined_df[combined_df["Building"] == b["building"]].copy()
    med_a = float(sub["ActivePower A"].median())
    payload["building_summary"].append({
        "building": b["building"],
        "records": int(len(sub)),
        "sensors": int(sub["SensorNumber"].nunique()),
        "flagged": int(sub["QualityFlag"].sum()),
        "median_a": round(med_a, 2),
        "median_b": 0.0,
        "median_c": 0.0,
    })

    payload["sensor_data"][b["building"]] = {
        "labels": ["Sensor 1"],
        "a": [round(med_a, 2)],
        "b": [0.0],
        "c": [0.0],
    }

    daily_grp = sub.groupby("Date", sort=False)["ActivePower A"].median()
    payload["daily_data"][b["building"]] = {
        "labels": daily_grp.index.tolist(),
        "a": [round(float(v), 2) for v in daily_grp.values],
        "b": [0.0] * len(daily_grp),
        "c": [0.0] * len(daily_grp),
    }

    sub["HourInt"] = sub["Time"].str.slice(0, 2).astype(int)
    hourly_grp = sub.groupby("HourInt", sort=True)["ActivePower A"].median()
    payload["hourly_data"][b["building"]] = {
        "labels": [int(h) for h in hourly_grp.index.tolist()],
        "a": [round(float(v), 2) for v in hourly_grp.values],
        "b": [0.0] * len(hourly_grp),
        "c": [0.0] * len(hourly_grp),
    }

with open(OUT_PAYLOAD, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

print("Created:", OUT_CSV, "and", OUT_PAYLOAD)