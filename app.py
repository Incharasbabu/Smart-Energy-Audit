from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import os
import math

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'dataset', 'energy_2026_cleaned.csv')
MANUAL_FILE = os.path.join(BASE_DIR, 'manual_energy_entries.csv')
POWER_COLUMNS = ['ActivePower A', 'ActivePower B', 'ActivePower C']


def load_data():
    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(
            'Missing dataset/energy_2026_cleaned.csv. Copy the cleaned 2026 CSV into the dataset folder.'
        )
    df = pd.read_csv(DATA_FILE)
    required = ['Date', 'Time', 'Building', 'SensorNumber', 'QualityFlag'] + POWER_COLUMNS
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError('The cleaned dataset is missing columns: ' + ', '.join(missing))

    df['DateParsed'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
    df['Hour'] = pd.to_timedelta(df['Time'], errors='coerce').dt.components.hours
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
            'median_a': round(part['ActivePower A'].median(), 2),
            'median_b': round(part['ActivePower B'].median(), 2),
            'median_c': round(part['ActivePower C'].median(), 2),
            'max_a': round(part['ActivePower A'].max(), 2),
            'max_b': round(part['ActivePower B'].max(), 2),
            'max_c': round(part['ActivePower C'].max(), 2),
        })

    peak_summary = []
    for building, part in df.groupby('Building'):
        for col in POWER_COLUMNS:
            peak_summary.append({
                'building': building,
                'channel': col,
                'median': round(part[col].median(), 2),
                'p95': round(part[col].quantile(0.95), 2),
                'maximum': round(part[col].max(), 2)
            })

    return df, daily, hourly, sensor, building_summary, peak_summary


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
            'a': d['ActivePower A'].where(pd.notna(d['ActivePower A']), None).tolist(),
            'b': d['ActivePower B'].where(pd.notna(d['ActivePower B']), None).tolist(),
            'c': d['ActivePower C'].where(pd.notna(d['ActivePower C']), None).tolist()
        }
        h = hourly[hourly['Building'] == b].sort_values('Hour')
        hourly_data[b] = {
            'labels': [int(x) for x in h['Hour'].tolist()],
            'a': h['ActivePower A'].where(pd.notna(h['ActivePower A']), None).tolist(),
            'b': h['ActivePower B'].where(pd.notna(h['ActivePower B']), None).tolist(),
            'c': h['ActivePower C'].where(pd.notna(h['ActivePower C']), None).tolist()
        }
        s = sensor[sensor['Building'] == b].sort_values('SensorNumber')
        sensor_data[b] = {
            'labels': [int(x) for x in s['SensorNumber'].tolist()],
            'a': s['ActivePower A'].where(pd.notna(s['ActivePower A']), None).tolist(),
            'b': s['ActivePower B'].where(pd.notna(s['ActivePower B']), None).tolist(),
            'c': s['ActivePower C'].where(pd.notna(s['ActivePower C']), None).tolist()
        }

    flagged = int(df['QualityFlag'].sum())
    return render_template(
        'index.html', total_records=len(df), building_count=df['Building'].nunique(),
        sensor_count=df.groupby('Building')['SensorNumber'].nunique().sum(),
        date_count=df['DateParsed'].dt.date.nunique(), flagged=flagged,
        flagged_pct=round(flagged / len(df) * 100, 2) if len(df) else 0,
        start_date=df['DateParsed'].min().strftime('%d %b %Y'),
        end_date=df['DateParsed'].max().strftime('%d %b %Y'),
        building_summary=building_summary, peak_summary=peak_summary,
        building_names=building_names, daily_data=daily_data,
        hourly_data=hourly_data, sensor_data=sensor_data,
        default_building=building_names[0] if building_names else ''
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
            baseline = float(values.median())
            result = {
                'building': building, 'channel': channel,
                'baseline': round(baseline, 2),
                'reduction': round(baseline * percent / 100, 2),
                'projected': round(baseline * (1 - percent / 100), 2),
                'percent': percent
            }
        except (ValueError, TypeError):
            error = 'Choose a valid building and channel, and enter a reduction between 1 and 50%.'
    return render_template('savings.html', building_names=building_names,
                           channels=POWER_COLUMNS, result=result, error=error)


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
                'operating_hours': float(request.form['operating_hours'])
            }
            if not row['building'] or row['energy_kwh'] <= 0 or row['floor_area_m2'] <= 0 or row['occupancy'] < 0 or not 0 <= row['operating_hours'] <= 24:
                raise ValueError
            pd.DataFrame([row]).to_csv(MANUAL_FILE, mode='a', header=not os.path.exists(MANUAL_FILE), index=False)
            return render_template('add_data.html', building_names=building_names,
                                   success='Entry saved separately. It has not been mixed with the public 2026 dataset.')
        except (ValueError, KeyError, TypeError):
            return render_template('add_data.html', building_names=building_names,
                                   error='Please check all fields and enter valid values.'), 400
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
                'floor_area_m2', 'occupancy', 'operating_hours'
            ])

        total = len(manual_df)
        manual_df = manual_df.sort_values(
            'date', ascending=False
        ) if total else manual_df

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
            total=total
        )

    # Default view: public 2026 dataset
    df, *_ = load_data()
    df = df.sort_values(['DateParsed', 'Time'], ascending=False)

    total = len(df)
    pages = max(math.ceil(total / page_size), 1)
    page = min(page, pages)
    start = (page - 1) * page_size

    rows = df.iloc[start:start + page_size].copy()
    rows = rows[
        ['Date', 'Time', 'Building', 'SensorNumber']
        + POWER_COLUMNS + ['QualityFlag']
    ]
    rows = rows.where(pd.notna(rows), '')

    return render_template(
        'records.html',
        view='dataset',
        records=rows.to_dict(orient='records'),
        page=page,
        pages=pages,
        total=total
    )


if __name__ == '__main__':
    app.run(debug=True)
