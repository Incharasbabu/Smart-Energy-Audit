from flask import Flask, render_template, request, jsonify
import pandas as pd
import os
import math
from datetime import datetime, timezone
from collections import deque
from threading import Lock

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'dataset', 'energy_2026_cleaned.csv')
FALLBACK_DATA_FILE = os.path.join(BASE_DIR, 'energy_2026_cleaned.csv')
MANUAL_FILE = os.path.join(BASE_DIR, 'manual_energy_entries.csv')
POWER_COLUMNS = ['ActivePower A', 'ActivePower B', 'ActivePower C']

# Recent ESP32 readings (temporary in-memory storage; resets when Flask restarts)
HARDWARE_READINGS = deque(maxlen=300)
HARDWARE_LOCK = Lock()

HOUSE_BILLS = [
    {
        'building': 'House_1_Satish_Kumar',
        'start': '2026-08-13',
        'end': '2026-09-13',
        'kwh': 127.0,
        'md_kw': 2.25,
        'pf': 0.90,
    },
    {
        'building': 'House_2_Annapoorna',
        'start': '2026-09-09',
        'end': '2026-10-09',
        'kwh': 122.0,
        'md_kw': 1.00,
        'pf': 1.00,
    },
    {
        'building': 'House_3_Ramesh_Gowda',
        'start': '2026-05-11',
        'end': '2026-06-11',
        'kwh': 332.31,
        'md_kw': 3.82,
        'pf': 0.99,
    },
]

HOUSE_SENSOR_SPLITS = [
    (1, 0.45),
    (2, 0.35),
    (3, 0.20),
]

BILL_HOURS = [0, 6, 12, 18, 23]


def build_house_bill_records():
    rows = []
    idx = 1
    for bill in HOUSE_BILLS:
        days = pd.date_range(bill['start'], bill['end'], freq='D')
        daily_kwh = bill['kwh'] / len(days)
        avg_watts = (daily_kwh * 1000.0) / 24.0
        peak_watts = bill['md_kw'] * 1000.0
        safe_pf = max(float(bill['pf']), 0.1)

        for dt in days:
            for hr in BILL_HOURS:
                total_w = peak_watts if hr in (12, 18) else avg_watts
                ts = int(dt.replace(hour=hr).timestamp())

                for sensor_num, share in HOUSE_SENSOR_SPLITS:
                    active_w = round(total_w * share, 2)
                    rows.append({
                        'ID': f"bill_{bill['building']}_{idx}",
                        'Timestamp': ts,
                        'Date': dt.strftime('%d/%m/%Y'),
                        'Time': f'{hr:02d}:00:00',
                        'ErrorFlag': 0,
                        'SensorNumber': sensor_num,
                        'Voltage A': 230.0,
                        'Voltage B': 0.0,
                        'Voltage C': 0.0,
                        'Current A': int(round(active_w / (230.0 * safe_pf))),
                        'Current B': 0,
                        'Current C': 0,
                        'Current L': 0,
                        'ActivePower A': active_w,
                        'ActivePower B': 0.0,
                        'ActivePower C': 0.0,
                        'ApparentPower A': round(active_w / safe_pf, 2),
                        'ApparentPower B': 0.0,
                        'ApparentPower C': 0.0,
                        'PowerFactor A': float(bill['pf']),
                        'PowerFactor B': 0.0,
                        'PowerFactor C': 0.0,
                        'Frequency A': 50,
                        'Frequency B': 0,
                        'Frequency C': 0,
                        'Building': bill['building'],
                        'QualityFlag': False,
                    })
                    idx += 1

    return pd.DataFrame(rows)


def _safe_round(val, digits=2):
    if pd.isna(val):
        return None
    return round(float(val), digits)


def load_data():
    csv_path = DATA_FILE if os.path.exists(DATA_FILE) else FALLBACK_DATA_FILE
    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            'Missing dataset/energy_2026_cleaned.csv. Copy the cleaned 2026 CSV into the dataset folder.'
        )

    df = pd.read_csv(csv_path)
    required = ['Date', 'Time', 'Building', 'SensorNumber', 'QualityFlag'] + POWER_COLUMNS
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError('The cleaned dataset is missing columns: ' + ', '.join(missing))

    house_df = build_house_bill_records()
    df = pd.concat([df, house_df], ignore_index=True)

    df['DateParsed'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
    df['Hour'] = pd.to_timedelta(df['Time'].astype(str), errors='coerce').dt.components.hours
    for col in POWER_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df['SensorNumber'] = pd.to_numeric(df['SensorNumber'], errors='coerce')
    df['QualityFlag'] = df['QualityFlag'].astype(str).str.lower().isin(['true', '1', 'yes'])
    df['DateDisplay'] = df['DateParsed'].dt.strftime('%Y-%m-%d')
    df = df.dropna(subset=['DateParsed', 'Building', 'SensorNumber'])

    daily = df.groupby(['Building', 'DateDisplay'])[POWER_COLUMNS].median().reset_index()
    hourly = df.groupby(['Building', 'Hour'])[POWER_COLUMNS].median().reset_index()
    sensor = df.groupby(['Building', 'SensorNumber'])[POWER_COLUMNS].median().reset_index()

    building_summary = []
    for building, part in df.groupby('Building'):
        building_summary.append({
            'building': building,
            'records': int(len(part)),
            'sensors': int(part['SensorNumber'].nunique()),
            'flagged': int(part['QualityFlag'].sum()),
            'median_a': _safe_round(part['ActivePower A'].median(), 2),
            'median_b': _safe_round(part['ActivePower B'].median(), 2),
            'median_c': _safe_round(part['ActivePower C'].median(), 2),
            'max_a': _safe_round(part['ActivePower A'].max(), 2),
            'max_b': _safe_round(part['ActivePower B'].max(), 2),
            'max_c': _safe_round(part['ActivePower C'].max(), 2),
        })

    peak_summary = []
    for building, part in df.groupby('Building'):
        for col in POWER_COLUMNS:
            peak_summary.append({
                'building': building,
                'channel': col,
                'median': _safe_round(part[col].median(), 2),
                'p95': _safe_round(part[col].quantile(0.95), 2),
                'maximum': _safe_round(part[col].max(), 2),
            })

    return df, daily, hourly, sensor, building_summary, peak_summary



@app.route('/api/hardware-reading', methods=['POST'])
def receive_hardware_reading():
    """Receive one live current reading from the ESP32."""
    payload = request.get_json(silent=True) or {}

    try:
        current_a = float(payload['current_a'])
        sensor_voltage_v = float(payload.get('sensor_voltage_v', 0.0))
        if not math.isfinite(current_a) or not math.isfinite(sensor_voltage_v):
            raise ValueError
    except (KeyError, TypeError, ValueError):
        return jsonify({'ok': False, 'error': 'Send numeric current_a and optional sensor_voltage_v.'}), 400

    reading = {
        'timestamp': datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds'),
        'current_a': round(current_a, 4),
        'sensor_voltage_v': round(sensor_voltage_v, 4)
    }

    with HARDWARE_LOCK:
        HARDWARE_READINGS.append(reading)

    return jsonify({'ok': True, 'reading': reading}), 201


@app.route('/api/hardware-history', methods=['GET'])
def hardware_history():
    """Return recent ESP32 readings for the live dashboard chart."""
    with HARDWARE_LOCK:
        readings = list(HARDWARE_READINGS)
    return jsonify({'readings': readings, 'count': len(readings)})


@app.route('/')
def home():
    df, daily, hourly, sensor, building_summary, peak_summary = load_data()
    building_names = sorted(df['Building'].dropna().unique().tolist())
    daily_data = {}
    hourly_data = {}
    sensor_data = {}

    for b in building_names:
        d = daily[daily['Building'] == b].sort_values('DateDisplay')
        daily_data[b] = {
            'labels': d['DateDisplay'].tolist(),
            'a': [_safe_round(v, 2) for v in d['ActivePower A'].tolist()],
            'b': [_safe_round(v, 2) for v in d['ActivePower B'].tolist()],
            'c': [_safe_round(v, 2) for v in d['ActivePower C'].tolist()],
        }

        h = hourly[hourly['Building'] == b].dropna(subset=['Hour']).sort_values('Hour')
        hourly_data[b] = {
            'labels': [int(x) for x in h['Hour'].tolist()],
            'a': [_safe_round(v, 2) for v in h['ActivePower A'].tolist()],
            'b': [_safe_round(v, 2) for v in h['ActivePower B'].tolist()],
            'c': [_safe_round(v, 2) for v in h['ActivePower C'].tolist()],
        }

        s = sensor[sensor['Building'] == b].sort_values('SensorNumber')
        sensor_data[b] = {
            'labels': [int(x) for x in s['SensorNumber'].tolist()],
            'a': [_safe_round(v, 2) for v in s['ActivePower A'].tolist()],
            'b': [_safe_round(v, 2) for v in s['ActivePower B'].tolist()],
            'c': [_safe_round(v, 2) for v in s['ActivePower C'].tolist()],
        }

    flagged = int(df['QualityFlag'].sum())
    return render_template(
        'index.html',
        total_records=len(df),
        building_count=df['Building'].nunique(),
        sensor_count=int(df.groupby('Building')['SensorNumber'].nunique().sum()),
        date_count=int(df['DateParsed'].dt.date.nunique()),
        flagged=flagged,
        flagged_pct=round(flagged / len(df) * 100, 2) if len(df) else 0,
        start_date=df['DateParsed'].min().strftime('%d %b %Y'),
        end_date=df['DateParsed'].max().strftime('%d %b %Y'),
        building_summary=building_summary,
        peak_summary=peak_summary,
        building_names=building_names,
        daily_data=daily_data,
        hourly_data=hourly_data,
        sensor_data=sensor_data,
        default_building=building_names[0] if building_names else '',
    )


@app.route('/savings', methods=['GET', 'POST'])
def savings():
    df, *_ = load_data()
    building_names = sorted(df['Building'].dropna().unique().tolist())
    result = None
    error = None
    if request.method == 'POST':
        try:
            building = request.form.get('building', '')
            channel = request.form.get('channel', 'ActivePower A')
            percent = float(request.form.get('reduction_percent', '10'))
            if building not in building_names or channel not in POWER_COLUMNS:
                raise ValueError
            if not 0 < percent <= 50:
                raise ValueError
            values = df.loc[df['Building'] == building, channel].dropna()
            baseline = float(values.median()) if len(values) else 0.0
            result = {
                'building': building,
                'channel': channel,
                'baseline': round(baseline, 2),
                'reduction': round(baseline * percent / 100, 2),
                'projected': round(baseline * (1 - percent / 100), 2),
                'percent': percent,
            }
        except (ValueError, TypeError):
            error = 'Choose a valid building and channel, and enter a reduction between 1 and 50%.'
    return render_template(
        'savings.html',
        building_names=building_names,
        channels=POWER_COLUMNS,
        result=result,
        error=error,
    )


@app.route('/add-data', methods=['GET', 'POST'])
def add_data():
    df, *_ = load_data()
    building_names = sorted(df['Building'].dropna().unique().tolist())
    if request.method == 'POST':
        try:
            row = {
                'date': request.form['date'],
                'building': request.form['building'].strip(),
                'energy_kwh': float(request.form['energy_kwh']),
                'floor_area_m2': float(request.form['floor_area_m2']),
                'occupancy': int(request.form['occupancy']),
                'operating_hours': float(request.form['operating_hours']),
            }
            if (
                not row['building']
                or row['energy_kwh'] <= 0
                or row['floor_area_m2'] <= 0
                or row['occupancy'] < 0
                or not 0 <= row['operating_hours'] <= 24
            ):
                raise ValueError
            pd.DataFrame([row]).to_csv(
                MANUAL_FILE,
                mode='a',
                header=not os.path.exists(MANUAL_FILE),
                index=False,
            )
            return render_template(
                'add_data.html',
                building_names=building_names,
                success='Entry saved separately. It has not been mixed with the public 2026 dataset.',
            )
        except (ValueError, KeyError, TypeError):
            return (
                render_template(
                    'add_data.html',
                    building_names=building_names,
                    error='Please check all fields and enter valid values.',
                ),
                400,
            )
    return render_template('add_data.html', building_names=building_names)


@app.route('/records')
def records():
    view = request.args.get('view', 'dataset')
    page = max(int(request.args.get('page', 1)), 1)
    page_size = 100

    if view == 'manual':
        if os.path.exists(MANUAL_FILE):
            manual_df = pd.read_csv(MANUAL_FILE)
        else:
            manual_df = pd.DataFrame(columns=[
                'date', 'building', 'energy_kwh',
                'floor_area_m2', 'occupancy', 'operating_hours',
            ])

        total = len(manual_df)
        manual_df = manual_df.sort_values('date', ascending=False) if total else manual_df

        pages = max(math.ceil(total / page_size), 1)
        page = min(page, pages)
        start = (page - 1) * page_size
        rows = manual_df.iloc[start:start + page_size]

        return render_template(
            'records.html',
            view='manual',
            records=rows.to_dict(orient='records'),
            page=page,
            pages=pages,
            total=total,
        )

    df, *_ = load_data()
    df = df.sort_values(['DateParsed', 'Time'], ascending=False)

    total = len(df)
    pages = max(math.ceil(total / page_size), 1)
    page = min(page, pages)
    start = (page - 1) * page_size

    rows = df.iloc[start:start + page_size].copy()
    rows = rows[['Date', 'Time', 'Building', 'SensorNumber'] + POWER_COLUMNS + ['QualityFlag']]
    rows = rows.where(pd.notna(rows), '')

    return render_template(
        'records.html',
        view='dataset',
        records=rows.to_dict(orient='records'),
        page=page,
        pages=pages,
        total=total,
    )


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
