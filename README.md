# Smart Energy Audit of Campus Buildings

## Project Overview

The Smart Energy Audit of Campus Buildings is a software-based project designed to analyse electrical power consumption patterns using publicly available building energy data.

The project uses Python, Flask and Pandas to process sensor readings, identify unusual data patterns, compare building-level measurements and visualise energy trends through an interactive web dashboard.

## Objectives

- Analyse electrical power readings from multiple building sensors.
- Study daily and hourly power trends.
- Compare measurements across buildings and sensors.
- Identify and flag potentially anomalous readings.
- Visualise power statistics using an interactive dashboard.
- Demonstrate possible energy reduction scenarios.

## Dataset

The project uses the publicly available **2026 Energy Demand Management Dataset** from Universidad Politécnica de Madrid (UPM), Spain.

- Data period: 20 February – 5 March 2026
- Buildings: E_Building_A and E_Building_C
- Total records: 78,515
- Sensors: 20

The dataset is used as a public-data case study and does not represent actual measurements from BMSIT.

## Technologies Used

- Python
- Flask
- Pandas
- HTML
- CSS
- JavaScript
- Chart.js

## Dashboard Features

- Building-wise analysis
- Sensor-wise median power comparison
- Daily power trend visualisation
- Hourly power trend visualisation
- Building comparison
- Peak and percentile statistics
- Energy reduction scenario calculator
- Dataset records viewer
- Manual data entry interface

## Project Structure

```text
Smart-Energy-Audit/
│
├── app.py
├── requirements.txt
├── dataset/
│   └── energy_2026_cleaned.csv
│
├── templates/
│   ├── index.html
│   ├── records.html
│   ├── savings.html
│   └── add_data.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/Incharasbabu/Smart-Energy-Audit.git
```

2. Navigate into the project folder:

```bash
cd Smart-Energy-Audit
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment.

Windows:

```bash
venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the Flask application:

```bash
python app.py
```

7. Open the dashboard:

```text
http://127.0.0.1:5000
```

## Important Notes

- The project analyses public sensor-based electrical power readings.
- Power values are treated as recorded dataset measurements; they are not assumed to represent verified total building energy consumption.
- The energy reduction calculator demonstrates percentage-based scenarios and does not claim measured kWh, cost or carbon savings.
- The dataset covers a limited 14-day period.

## Deployment

The application is deployed using Vercel and its source code is maintained on GitHub.

## Future Scope

- Integration with a permanent cloud database.
- Improved manual data management.
- Advanced anomaly detection.
- Predictive energy analytics.
- Additional building datasets and longer-term comparisons.

## Academic Project

**Project Title:** Smart Energy Audit of Campus Buildings

**Institution:** BMS Institute of Technology and Management (BMSIT&M)

**Project Type:** Software-Based Energy Monitoring and Analysis Dashboard
